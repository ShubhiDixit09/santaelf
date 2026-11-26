"""Joint finite-value recipe selection with linear cycle-prevention constraints.

Exact optimality, if proven, is ONLY over this finite recipe pool. Scheduling
may fail; in that case the original program is retained. scipy is required.
"""


def optimize_joint(p,program,seconds=2,new_intermediates=0):
    import numpy as np
    from scipy.optimize import milp,Bounds,LinearConstraint
    from scipy.sparse import coo_matrix
    original,_=graph(p,program)
    vals=list(dict.fromkeys(v for v,r in original)); index={v:i for i,v in enumerate(vals)}
    if new_intermediates:
        from math import gcd
        targets=list(set(p['targets'])); pool=set()
        for a in targets:
            for b in targets:
                pool.update((gcd(a,b),abs(a-b)))
                if b and a%b==0: pool.add(a//b)
        scored=[]
        for x in pool:
            if x in index or not 0<x<=p['value_limit']: continue
            if next(recipes(x,index),None) is None: continue
            # Benefit proxy counts arithmetic connections to multiple targets.
            utility=0
            for t in targets:
                if (t-x in index or t+x in index or x-t in index or
                    (t%x==0 and t//x in index) or t*x in index or
                    (x%t==0 and x//t in index)): utility+=1
            if utility: scored.append((utility,x))
        vals.extend(x for _,x in sorted(scored,reverse=True)[:new_intermediates])
        index={v:i for i,v in enumerate(vals)}
    initial=set(p['starting_values']); n=len(vals); ops=[]; choices=[[] for _ in vals]
    for v in vals:
        if v in initial: continue
        dest=index[v]
        for op,a,b in set(recipes(v,index)):
            # Reject identity cycles immediately. Other cycles are handled by ranks.
            if dest in (a,b): continue
            choices[dest].append(len(ops)); ops.append((op,a,b,dest))
    m=len(ops); size=n+m+n; rank_offset=n+m
    # Variables x(value), y(recipe), rank(value). One producer per selected noninitial.
    cost=np.zeros(size); cost[n:n+m]=1
    lower=np.zeros(size); upper=np.ones(size); upper[rank_offset:]=n
    for v,i in index.items():
        if v in initial or v in p['targets']: lower[i]=1
        if v in initial: upper[rank_offset+i]=0
    integ=np.zeros(size); integ[:n+m]=1
    rr=[]; cc=[]; dd=[]; lbs=[]; ubs=[]
    def add(terms,lo=-np.inf,hi=np.inf):
        r=len(lbs)
        for col,value in terms: rr.append(r);cc.append(col);dd.append(value)
        lbs.append(lo);ubs.append(hi)
    for v,i in index.items():
        if v not in initial: add([(i,-1)]+[(n+k,1) for k in choices[i]],0,0)
    for k,(op,a,b,d) in enumerate(ops):
        for parent in set((a,b)):
            add([(n+k,1),(parent,-1)],hi=0)
            add([(rank_offset+d,1),(rank_offset+parent,-1),(n+k,-(n+1))],lo=-n)
    # Incumbent cardinality is an upper bound on abstract graph operations.
    add([(n+k,1) for k in range(m)],hi=len(program))
    matrix=coo_matrix((dd,(rr,cc)),shape=(len(lbs),size)).tocsc()
    result=milp(cost,integrality=integ,bounds=Bounds(lower,upper),constraints=LinearConstraint(matrix,lbs,ubs),options={'time_limit':seconds,'mip_rel_gap':0.0})
    if result.x is None: return program,{'status':int(result.status),'recipes':m,'improved':False}
    chosen={d:(op,a,b) for k,(op,a,b,d) in enumerate(ops) if result.x[n+k]>.5}
    # Reconstruct a topological SSA order, retaining original starting slots.
    nodes=[(v,None) for v in p['starting_values']]; mapped={index[v]:i for i,v in enumerate(p['starting_values'])}
    pending=dict(chosen)
    while pending:
        ready=[d for d,(op,a,b) in pending.items() if a in mapped and b in mapped]
        if not ready: return program,{'status':'cycle_or_missing','recipes':m,'improved':False}
        for d in ready:
            op,a,b=pending.pop(d); mapped[d]=len(nodes);nodes.append((vals[d],(op,mapped[a],mapped[b])))
    roots=[mapped[index[t]] for t in set(p['targets'])]
    candidate=emit(p,nodes,roots)
    if candidate is None or len(candidate)>=len(program): candidate=program
    verify(p,candidate)
    return candidate,{'status':int(result.status),'recipes':m,'improved':len(candidate)<len(program),'mip_gap':getattr(result,'mip_gap',None)}

shared_before=sum(map(len,bank.values()))
shared_changes=[]
for si,pid in enumerate(joint_ids[:20]):
 old=len(bank[pid])
 candidate,detail=optimize_joint(puzzle_map[pid],bank[pid],seconds=2,new_intermediates=24)
 verify(puzzle_map[pid],candidate)
 bank[pid]=candidate
 if len(candidate)<old: shared_changes.append(dict(id=pid,saved=old-len(candidate)))
 print('S003_PROGRESS',si+1,'saved',sum(r['saved'] for r in shared_changes),flush=True)
shared_report=dict(experiment='S003',puzzles_tested=20,before=shared_before,score=sum(map(len,bank.values())),changes=shared_changes,kaggle_submitted=False)
Path('/kaggle/working/s003_receipt.json').write_text(json.dumps(shared_report,indent=2))
with open('/kaggle/working/mistletoe_submission.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['id','program']);w.writerows((pid,json.dumps(bank[pid],separators=(',',':'))) for pid in sorted(bank))
print('S003_FINAL',json.dumps(shared_report),flush=True)

