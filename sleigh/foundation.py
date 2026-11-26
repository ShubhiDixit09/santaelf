"""Foundation stage profiler, connected-region boundary extraction and C++ transport."""
import csv,json,random,subprocess,time
from collections import Counter
from math import gcd
from .core import graph,closure,emit,verify

def profile(p,program):
    nodes,roots=graph(p,program);vals=[v for v,r in nodes];target=set(p['targets']);initial=set(p['starting_values']);uses=Counter()
    for v,r in nodes:
        if r:uses.update(set(r[1:]))
    live=set(i for i in range(len(p['starting_values'])) if uses[i]);peak=len(live)
    for n,(v,r) in enumerate(nodes):
        if r:
            for a in set(r[1:]):
                uses[a]-=1
                if not uses[a]:live.discard(a)
            if uses[n]:live.add(n)
            peak=max(peak,len(live))
    ts=sorted(target);g=sum(gcd(a,b)>1 for i,a in enumerate(ts) for b in ts[i+1:]);f=sum(b%a==0 for i,a in enumerate(ts) for b in ts[i+1:]);lb=len(target-initial)
    row=dict(id=p['id'],baseline_steps=len(program),target_count=len(target),missing_target_count=lb,starting_value_count=len(p['starting_values']),lower_bound=lb,gcd_relationships=g,factor_relationships=f,redundant_values=len(vals)-len(set(vals)),register_pressure=peak)
    # Heuristic priority, not a mathematical lower bound on attainable savings.
    row['optimization_priority']=(len(program)-lb)*(1+g+2*f)/(1+len(target))
    return row

def pilot40(profiles,seed=17):
    """Exactly 10 disjoint high-cost/shared/medium/random puzzles."""
    used=set();result=[]
    def take(rows,label):
        chosen=[r['id'] for r in rows if r['id'] not in used][:10]
        assert len(chosen)==10
        result.extend((pid,label) for pid in chosen);used.update(chosen)
    ordered=sorted(profiles,key=lambda r:r['baseline_steps'],reverse=True)
    take(ordered,'high_cost')
    take(sorted(profiles,key=lambda r:(r['gcd_relationships']+2*r['factor_relationships'],r['optimization_priority']),reverse=True),'shared')
    take(sorted(profiles,key=lambda r:abs(r['baseline_steps']-ordered[len(ordered)//2]['baseline_steps'])),'medium')
    rest=[r for r in profiles if r['id'] not in used];random.Random(seed).shuffle(rest);take(rest,'random')
    return result

def connected_regions(nodes,sizes=(3,5,8),seed=17):
    rng=random.Random(seed);operations=[i for i,(v,r) in enumerate(nodes) if r];adj={i:set() for i in operations}
    for n in operations:
        for a in nodes[n][1][1:]:
            if a in adj:adj[n].add(a);adj[a].add(n)
    starts=sorted(operations,key=lambda n:len(closure(nodes,[n])),reverse=True)
    seen=set()
    for start in starts:
        for size in sizes:
            selected={start};front=set(adj[start])
            while front and len(selected)<size:
                candidates=sorted(front);n=candidates[rng.randrange(len(candidates))];front.remove(n);selected.add(n);front.update(adj[n]-selected)
            if len(selected)==size:
                key=tuple(sorted(selected))
                if key not in seen:seen.add(key);yield selected

def boundary(nodes,roots,region):
    inputs=set();required=set(roots)&region
    for n,(v,r) in enumerate(nodes):
        if not r:continue
        if n in region:inputs.update(a for a in r[1:] if a not in region)
        else:required.update(a for a in r[1:] if a in region)
    # Nonconvex regions can create dependency cycles across the cut. Reject them.
    if any(closure(nodes,[a])&region for a in inputs):return None
    return inputs,required

def synthesize_cpp(values,goals,limit,max_steps,binary,beam,seed,milliseconds=100):
    if len(set(goals)-set(values))>max_steps:return None
    packet=f'{len(values)} {len(goals)} {max_steps} {limit} {beam} {milliseconds} {seed}\n'+' '.join(map(str,values))+'\n'+' '.join(map(str,goals))+'\n'
    out=subprocess.run([binary],input=packet,text=True,capture_output=True,check=True,timeout=max(5,milliseconds/1000+2)).stdout.splitlines()
    count=int(out[0])
    if count<0:return None
    if len(out)!=count+1:raise ValueError('truncated solver output')
    return [(int(v),(op,int(a),int(b))) for v,op,a,b in (line.split() for line in out[1:])]

def repair(p,nodes,roots,region,solution,inputs,required):
    # Build a provisional graph, rewire all boundary outputs, then topologically
    # materialize only required target cones. DFS detects any accidental cycle.
    provisional=list(nodes);values={nodes[n][0]:n for n in inputs};aliases={}
    for v,(op,a,b) in solution:
        ia,ib=values[a],values[b];values[v]=len(provisional);provisional.append((v,(op,ia,ib)))
    for n in required:aliases[n]=values[nodes[n][0]]
    mapped={i:i for i in range(len(p['starting_values']))};new=list(nodes[:len(p['starting_values'])]);visiting=set()
    def visit(n):
        n=aliases.get(n,n)
        if n in mapped:return mapped[n]
        if n in visiting:raise ValueError('repair cycle')
        visiting.add(n);v,r=provisional[n]
        if r is None:raise ValueError('missing input')
        op,a,b=r;aa,bb=visit(a),visit(b);mapped[n]=len(new);new.append((v,(op,aa,bb)));visiting.remove(n);return mapped[n]
    try:rr=[visit(r) for r in roots]
    except (ValueError,KeyError,RecursionError):return None
    return emit(p,new,rr)

def search_connected(p,program,binary,beam=32,seed=17,milliseconds=100,max_regions=12,sizes=(3,5,8),max_radius=4):
    start=time.process_time();wall=time.monotonic();best=program;tested=0;searched=0
    nodes,roots=graph(p,best)
    for region in connected_regions(nodes,sizes=sizes,seed=seed):
        if tested>=max_regions:break
        cut=boundary(nodes,roots,region)
        if cut is None:continue
        inputs,required=cut
        # Earlier values may be reused; final graph cost includes their producers.
        extras=[n for n in range(min(region)) if n not in inputs]
        inputs.update(extras[-max(0,24-len(inputs)): ] if len(inputs)<24 else [])
        if not required or len(inputs)>24:continue
        tested+=1;values={nodes[n][0]:n for n in inputs};goals={nodes[n][0] for n in required}
        searched+=1
        solution=synthesize_cpp(list(values),list(goals),p['value_limit'],min(max_radius,len(region)-1),binary,beam,seed,milliseconds)
        if solution is None:continue
        candidate=repair(p,nodes,roots,region,solution,inputs,required)
        if candidate is not None and len(candidate)<len(best):
            verify(p,candidate);best=candidate
            break # Caller can rebuild graph before another accepted rewrite.
    return best,dict(regions_tested=tested,searched=searched,saved=len(program)-len(best),wall_seconds=time.monotonic()-wall,parent_cpu_seconds=time.process_time()-start)
