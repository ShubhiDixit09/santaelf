"""Bounded multi-output region synthesis. Beam pruning is heuristic, never proof."""
from time import monotonic


def bounded_multi_output_search(inputs,goals,limit,max_steps,beam=32,seconds=.2):
    """Inputs: numeric values. Returns legal value-level operations or None.

    All region boundary outputs and covered target values are goals. We preserve
    all produced values in abstract search; register feasibility is checked later.
    """
    initial=frozenset(inputs); goals=frozenset(goals); deadline=monotonic()+seconds
    if goals<=initial: return []
    if len(goals-initial)>max_steps:return None
    frontier=[(initial,[])]; visited={initial}
    for depth in range(max_steps):
        next_states=[]
        for available,path in frontier:
            if monotonic()>deadline:return None
            vals=sorted(available); options={}
            # Enumerate legal additions, products, positive differences, exact quotients.
            for i,a in enumerate(vals):
                for b in vals[i:]:
                    for op,x,y in (('+',a,b),('*',a,b),('-',b,a),('/',b,a)):
                        try:v=arithmetic(op,x,y,limit)
                        except ValueError:continue
                        if v not in available:options.setdefault(v,(op,x,y))
            missing=goals-available
            scored=[]
            for v,recipe in options.items():
                new=available|{v};remaining=goals-new
                if len(remaining)>max_steps-depth-1:continue
                # Prefer direct output coverage, then intermediate sharing potential.
                links=0
                for t in remaining:
                    if t-v in new or t+v in new or v-t in new or (t%v==0 and t//v in new) or t*v in new or (v%t==0 and v//t in new):links+=1
                score=(len(remaining),-links,abs(v).bit_length(),v)
                scored.append((score,v,recipe,new))
            for score,v,recipe,new in sorted(scored)[:beam]:
                if new in visited:continue
                visited.add(new); newpath=path+[(v,recipe)]
                if goals<=new:return newpath
                next_states.append((score,new,newpath))
        frontier=[(s,p) for _,s,p in sorted(next_states,key=lambda x:x[0])[:beam]]
        if not frontier:break
    return None

def replace_region(p,nodes,roots,start,end,beam=32,seconds=.2):
    inside=set(range(start,end)); required=set(roots)&inside; inputs=set()
    for n,(v,r) in enumerate(nodes):
        if r:
            if n in inside:inputs.update(k for k in r[1:] if k not in inside)
            else:required.update(k for k in r[1:] if k in inside)
    if not required:return None
    # Earlier live values offer reusable inputs beyond the minimal cut.
    inputs.update(range(min(start,len(p['starting_values']))))
    if len(inputs)>24:return None
    goals={nodes[n][0] for n in required}
    # Add useful earlier intermediates. Including their dependency costs is deferred
    # to full-graph pruning and the final emitted-length acceptance check.
    if len(inputs)<24:
        base_values={nodes[n][0] for n in inputs}
        def usefulness(n):
            v=nodes[n][0]; links=0
            for t in goals:
                if t-v in base_values or t+v in base_values or v-t in base_values or (t%v==0 and t//v in base_values) or t*v in base_values or (v%t==0 and v//t in base_values):links+=1
            return (links,n)
        extra=sorted((n for n in range(start) if n not in inputs),key=usefulness,reverse=True)
        inputs.update(extra[:24-len(inputs)])
    input_values={nodes[n][0]:n for n in sorted(inputs)}
    replacement=bounded_multi_output_search(input_values,goals,p['value_limit'],end-start-1,beam,seconds)
    if replacement is None:return None
    new=list(nodes[:start]); by_value=dict(input_values); mapping={i:i for i in range(start)}
    for v,(op,a,b) in replacement:
        by_value[v]=len(new);new.append((v,(op,by_value[a],by_value[b])))
    for old in required:mapping[old]=by_value[nodes[old][0]]
    for old in range(end,len(nodes)):
        v,r=nodes[old]
        if r:
            op,a,b=r
            if a not in mapping or b not in mapping:return None
            r=(op,mapping[a],mapping[b])
        mapping[old]=len(new);new.append((v,r))
    if any(r not in mapping for r in roots):return None
    out=emit(p,new,[mapping[r] for r in roots])
    return out

def optimize_regions(p,program,seconds=3,beam=32,max_regions=30):
    deadline=monotonic()+seconds;best=program;tested=0
    # Rebuild after each accepted replacement: all node indices can change.
    while tested<max_regions and monotonic()<deadline:
        nodes,roots=graph(p,best);ns=len(p['starting_values']); changed=False
        windows=[(s,min(s+k,len(nodes))) for k in (4,6,8) for s in range(ns,len(nodes)-2,3)]
        # Favor regions that actually share dependencies and have slack to save.
        windows.sort(key=lambda ab:(len({x for _,r in nodes[ab[0]:ab[1]] if r for x in r[1:] if ab[0]<=x<ab[1]}),ab[1]-ab[0]),reverse=True)
        for a,b in windows:
            if monotonic()>=deadline or tested>=max_regions:break
            tested+=1
            out=replace_region(p,nodes,roots,a,b,beam,min(.2,max(.001,deadline-monotonic())))
            if out is not None and len(out)<len(best):
                verify(p,out);best=out;changed=True;break
        if not changed:break
    return best,dict(regions_tested=tested,saved=len(program)-len(best))

full_region_before=sum(map(len,bank.values()))
full_region_changes=[]
full_regions=0
with open('/kaggle/working/s004_full_checkpoints.jsonl','a') as checkpoint:
 for fi,pid in enumerate(sorted(bank)):
  old=len(bank[pid])
  candidate,detail=optimize_regions(puzzle_map[pid],bank[pid],seconds=.3,beam=32,max_regions=12)
  verify(puzzle_map[pid],candidate);bank[pid]=candidate;full_regions+=detail['regions_tested']
  if len(candidate)<old: full_region_changes.append(dict(id=pid,saved=old-len(candidate)))
  checkpoint.write(json.dumps(dict(id=pid,program=candidate,saved=old-len(candidate)))+'\n');checkpoint.flush()
  if fi%50==0: print('S004_FULL_PROGRESS',fi+1,'saved',sum(r['saved'] for r in full_region_changes),flush=True)
full_region_report=dict(experiment='S004_full_multi_output',puzzles_tested=1000,regions_tested=full_regions,before=full_region_before,score=sum(map(len,bank.values())),changes=full_region_changes,kaggle_submitted=False)
Path('/kaggle/working/s004_full_receipt.json').write_text(json.dumps(full_region_report,indent=2))
with open('/kaggle/working/snowdrop_submission.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['id','program']);w.writerows((pid,json.dumps(bank[pid],separators=(',',':'))) for pid in sorted(bank))
print('S004_FULL_FINAL',json.dumps(full_region_report),flush=True)

