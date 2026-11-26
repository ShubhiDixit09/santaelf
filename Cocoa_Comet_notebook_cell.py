Path("/kaggle/working/sleigh_search.cpp").write_text("// Bounded multi-output arithmetic synthesis. Beam pruning is heuristic.\n// stdin: nInputs nGoals maxSteps valueLimit beam milliseconds seed; inputs; goals\n// stdout: operation_count or -1, then: value op operand1 operand2\n#include <algorithm>\n#include <chrono>\n#include <cstdint>\n#include <iostream>\n#include <map>\n#include <random>\n#include <set>\n#include <string>\n#include <unordered_set>\n#include <vector>\nusing U=uint64_t;using W=unsigned __int128;\nstruct Op{U v,a,b;char op;};\nstruct State{std::vector<U> values;std::vector<Op> path;int missing,links;uint64_t tie;};\nbool has(const std::vector<U>&v,U x){return std::binary_search(v.begin(),v.end(),x);}\nstd::string key(const std::vector<U>&v){return std::string(reinterpret_cast<const char*>(v.data()),v.size()*sizeof(U));}\nint main(){int ni,ng,depth,width,ms;U limit,seed;if(!(std::cin>>ni>>ng>>depth>>limit>>width>>ms>>seed))return 2;\n std::vector<U> input(ni),goals(ng);for(auto&v:input)std::cin>>v;for(auto&v:goals)std::cin>>v;\n std::sort(input.begin(),input.end());input.erase(std::unique(input.begin(),input.end()),input.end());\n std::sort(goals.begin(),goals.end());goals.erase(std::unique(goals.begin(),goals.end()),goals.end());\n auto missing=[&](const std::vector<U>&v){int n=0;for(U t:goals)n+=!has(v,t);return n;};\n auto output=[](const std::vector<Op>&p){std::cout<<p.size()<<'\\n';for(auto&o:p)std::cout<<o.v<<' '<<o.op<<' '<<o.a<<' '<<o.b<<'\\n';};\n if(!missing(input)){output({});return 0;}\n std::mt19937_64 rng(seed);std::vector<State> frontier={{input,{},missing(input),0,0}};std::unordered_set<std::string> visited;visited.insert(key(input));\n auto start=std::chrono::steady_clock::now();auto expired=[&](){return std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now()-start).count()>=ms;};\n for(int step=0;step<depth&&!expired();step++){\n  std::vector<State> next;\n  for(auto&s:frontier){if(expired())break;std::map<U,Op> operations;\n   auto add=[&](W v,char op,U a,U b){if(v&&v<=limit&&!has(s.values,(U)v))operations.emplace((U)v,Op{(U)v,a,b,op});};\n   for(size_t i=0;i<s.values.size();i++)for(size_t j=i;j<s.values.size();j++){\n    U a=s.values[i],b=s.values[j];add((W)a+b,'+',a,b);add((W)a*b,'*',a,b);if(b>a)add(b-a,'-',b,a);if(b%a==0)add(b/a,'/',b,a);\n   }\n   for(auto&entry:operations){auto&o=entry.second;State q=s;q.values.insert(std::lower_bound(q.values.begin(),q.values.end(),o.v),o.v);q.path.push_back(o);q.missing=missing(q.values);if(q.missing>depth-step-1)continue;\n    if(!q.missing){output(q.path);return 0;}if(!visited.insert(key(q.values)).second)continue;\n    q.links=0;for(U t:goals)if(!has(q.values,t))for(U a:q.values){\n     if((t>a&&has(q.values,t-a))||((W)t+a<=limit&&has(q.values,t+a))||(a>t&&has(q.values,a-t))||(t%a==0&&has(q.values,t/a))||((W)t*a<=limit&&has(q.values,t*a))||(a%t==0&&has(q.values,a/t))){q.links++;break;}\n    }\n    q.tie=rng();next.push_back(std::move(q));\n   }\n  }\n  auto cmp=[](const State&a,const State&b){if(a.missing!=b.missing)return a.missing<b.missing;if(a.links!=b.links)return a.links>b.links;return a.tie<b.tie;};\n  if(next.size()>(size_t)width){std::nth_element(next.begin(),next.begin()+width,next.end(),cmp);next.resize(width);}std::sort(next.begin(),next.end(),cmp);frontier=std::move(next);if(frontier.empty())break;\n }\n std::cout<<-1<<'\\n';return 0;\n}\n")
import subprocess
subprocess.run(["g++","-std=c++20","-O3","/kaggle/working/sleigh_search.cpp","-o","/kaggle/working/sleigh_search"],check=True)
"""Foundation stage profiler, connected-region boundary extraction and C++ transport."""
import csv,json,random,subprocess,time
from collections import Counter
from math import gcd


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

def search_connected(p,program,binary,beam=32,seed=17,milliseconds=100,max_regions=12):
    start=time.process_time();wall=time.monotonic();best=program;tested=0;searched=0
    nodes,roots=graph(p,best)
    for region in connected_regions(nodes,seed=seed):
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
        solution=synthesize_cpp(list(values),list(goals),p['value_limit'],min(4,len(region)-1),binary,beam,seed,milliseconds)
        if solution is None:continue
        candidate=repair(p,nodes,roots,region,solution,inputs,required)
        if candidate is not None and len(candidate)<len(best):
            verify(p,candidate);best=candidate
            break # Caller can rebuild graph before another accepted rewrite.
    return best,dict(regions_tested=tested,searched=searched,saved=len(program)-len(best),wall_seconds=time.monotonic()-wall,parent_cpu_seconds=time.process_time()-start)

# Execute after core/foundation definitions and attached input discovery.
import hashlib,itertools,shutil
foundation_dir=Path('/kaggle/working/cocoa_foundation');foundation_dir.mkdir(exist_ok=True)
# Freeze the actual incoming portfolio; no drift within ablations.
control={pid:list(program) for pid,program in bank.items()}
control_score=sum(map(len,control.values()))
with (foundation_dir/'control.json').open('w') as f:json.dump(control,f)
manifest=[]
for name in ('puzzles.csv','practice_puzzles.csv','sample_submission.csv'):
 for path in Path('/kaggle/input').rglob(name):
  manifest.append(dict(name=name,path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
(foundation_dir/'inputs.json').write_text(json.dumps(dict(control_score=control_score,files=manifest,provenance=provenance),indent=2))
profiles=[profile(puzzle_map[pid],control[pid]) for pid in sorted(control)]
with (foundation_dir/'puzzle_profile.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=profiles[0].keys());w.writeheader();w.writerows(profiles)
selection=pilot40(profiles)
(foundation_dir/'pilot40.json').write_text(json.dumps(selection))
assert len(selection)==40 and len({p for p,g in selection})==40
assert Counter(g for p,g in selection)==dict(high_cost=10,shared=10,medium=10,random=10)
foundation_results=[]
# Independent ablations: every configuration starts from the same control.
for beam,seed in itertools.product((32,128,512),(17,43,101)):
 configuration_start=time.monotonic();saved=0;changes=[];regions_count=0
 for pi,(pid,group) in enumerate(selection):
  candidate,detail=search_connected(puzzle_map[pid],control[pid],'/kaggle/working/sleigh_search',beam=beam,seed=seed,milliseconds=100,max_regions=3)
  verify(puzzle_map[pid],candidate);gain=len(control[pid])-len(candidate);saved+=gain;regions_count+=detail['regions_tested']
  if len(candidate)<len(bank[pid]):bank[pid]=candidate;changes.append(dict(id=pid,saved=gain,group=group))
 elapsed=time.monotonic()-configuration_start
 record=dict(experiment='S005_foundation',beam=beam,seed=seed,puzzles=40,regions=regions_count,saved=saved,seconds=elapsed,saved_per_wall_minute=saved*60/max(elapsed,.001),changes=changes)
 foundation_results.append(record)
 with (foundation_dir/'ablations.jsonl').open('a') as f:f.write(json.dumps(record)+'\n')
 print('FOUNDATION_CONFIG',json.dumps(record),flush=True)
foundation_report=dict(experiment='S005_foundation',control_score=control_score,score=sum(map(len,bank.values())),puzzles_profiled=len(profiles),pilot_puzzles=40,configs=foundation_results,kaggle_submitted=False)
(foundation_dir/'receipt.json').write_text(json.dumps(foundation_report,indent=2))
with (foundation_dir/'submission.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['id','program']);w.writerows((pid,json.dumps(bank[pid],separators=(',',':'))) for pid in sorted(bank))
print('FOUNDATION_FINAL',json.dumps({k:v for k,v in foundation_report.items() if k!='configs'}),flush=True)



"""Foundation stage profiler, connected-region boundary extraction and C++ transport."""
import csv,json,random,subprocess,time
from collections import Counter
from math import gcd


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

from concurrent.futures import ThreadPoolExecutor,as_completed
import os,resource
# Larger cuts and longer replacements; start every trial from same control.
deep_start=time.monotonic();deep_changes=[];deep_receipts=[]
def deep_job(pid,seed):
 return pid,seed,search_connected(puzzle_map[pid],control[pid],'/kaggle/working/sleigh_search',beam=512,seed=seed,milliseconds=500,max_regions=12,sizes=(8,12,16),max_radius=15)
with ThreadPoolExecutor(max_workers=min(4,os.cpu_count() or 1)) as pool:
 jobs=[pool.submit(deep_job,pid,seed) for pid,group in selection for seed in (43,101)]
 for done,future in enumerate(as_completed(jobs),1):
  pid,seed,(candidate,detail)=future.result();verify(puzzle_map[pid],candidate)
  detail.update(id=pid,seed=seed,before=len(control[pid]),after=len(candidate));deep_receipts.append(detail)
  if len(candidate)<len(bank[pid]):bank[pid]=candidate;deep_changes.append(dict(id=pid,saved=len(control[pid])-len(candidate)))
  with (foundation_dir/'deep_checkpoints.jsonl').open('a') as f:f.write(json.dumps(dict(id=pid,seed=seed,detail=detail,program=candidate))+'\n')
  if done%5==0:print('DEEP_PROGRESS',done,'of',len(jobs),'score',sum(map(len,bank.values())),flush=True)
deep_report=dict(experiment='S006_connected_deep',puzzles=40,trials=len(deep_receipts),regions=sum(r['regions_tested'] for r in deep_receipts),score=sum(map(len,bank.values())),changes=deep_changes,seconds=time.monotonic()-deep_start,kaggle_submitted=False)
(foundation_dir/'deep_receipt.json').write_text(json.dumps(deep_report,indent=2))
with (foundation_dir/'deep_submission.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['id','program']);w.writerows((pid,json.dumps(bank[pid],separators=(',',':'))) for pid in sorted(bank))
print('DEEP_FINAL',json.dumps(deep_report),flush=True)

from concurrent.futures import ThreadPoolExecutor,as_completed
mip_ids=[p for p,g in selection if g=='high_cost'][:2]+[p for p,g in selection if g=='medium'][:2]+[p for p,g in selection if g=='random'][:4]
mip_start=time.monotonic();mip_receipts=[]
def mip_job(pid):
 return pid,optimize_joint(puzzle_map[pid],bank[pid],seconds=25,new_intermediates=0)
with ThreadPoolExecutor(max_workers=2) as workers:
 jobs=[workers.submit(mip_job,pid) for pid in mip_ids]
 for mi,future in enumerate(as_completed(jobs),1):
  pid,(candidate,detail)=future.result();verify(puzzle_map[pid],candidate)
  detail.update(id=pid,before=len(bank[pid]),after=len(candidate));mip_receipts.append(detail)
  if len(candidate)<len(bank[pid]):bank[pid]=candidate
  print('MIP_DEEP_PROGRESS',mi,'score',sum(map(len,bank.values())),json.dumps(detail),flush=True)
mip_report=dict(experiment='S007_joint_longer_budget',puzzles=8,score=sum(map(len,bank.values())),seconds=time.monotonic()-mip_start,details=mip_receipts,kaggle_submitted=False)
(foundation_dir/'mip_deep_receipt.json').write_text(json.dumps(mip_report,indent=2))
with (foundation_dir/'latest_submission.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['id','program']);w.writerows((pid,json.dumps(bank[pid],separators=(',',':'))) for pid in sorted(bank))
print('MIP_DEEP_FINAL',json.dumps(mip_report),flush=True)

