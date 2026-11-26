"""Exact arithmetic replay, SSA construction, bounded recipe rewriting and allocation."""
import json
from math import isqrt
from collections import Counter

def arithmetic(op,a,b,limit):
    if op == '+': v=a+b
    elif op == '-': v=a-b
    elif op == '*': v=a*b
    elif op == '/' and b and a%b==0: v=a//b
    else: raise ValueError('operator or inexact division')
    if not 0<v<=limit: raise ValueError('value out of range')
    return v

def verify(p,program):
    if len(program)>4096 or len(json.dumps(program,separators=(',',':')).encode())>131072: raise ValueError('program limits')
    r=[None]*p['registers']; r[:len(p['starting_values'])]=p['starting_values']
    seen=set(p['starting_values'])
    for inst in program:
        if not isinstance(inst,list) or len(inst)!=4: raise ValueError('instruction shape')
        op,i,j,d=inst
        if any(type(x)!=int or not 0<=x<len(r) for x in (i,j,d)): raise ValueError('register index')
        if r[i] is None or r[j] is None: raise ValueError('undefined register')
        r[d]=arithmetic(op,r[i],r[j],p['value_limit']); seen.add(r[d])
    if not set(p['targets'])<=seen: raise ValueError('missing targets')
    return len(program)

def graph(p,program):
    verify(p,program)
    nodes=[(v,None) for v in p['starting_values']]; r=list(range(len(nodes)))+[None]*(p['registers']-len(nodes))
    roots={}; targets=set(p['targets'])
    for i,(v,_) in enumerate(nodes):
        if v in targets: roots.setdefault(v,i)
    for op,i,j,d in program:
        a,b=r[i],r[j]; v=arithmetic(op,nodes[a][0],nodes[b][0],p['value_limit'])
        r[d]=len(nodes); nodes.append((v,(op,a,b)))
        if v in targets: roots.setdefault(v,r[d])
    return nodes,list(roots.values())

def closure(nodes,roots):
    live=set(); todo=list(roots)
    while todo:
        n=todo.pop()
        if n in live: continue
        live.add(n)
        if nodes[n][1]: todo.extend(nodes[n][1][1:])
    return live

def emit(p,nodes,roots):
    live=closure(nodes,roots); uses=Counter()
    for n in live:
        if nodes[n][1]: uses.update(set(nodes[n][1][1:]))
    nr=p['registers']; slots=list(range(len(p['starting_values'])))+[None]*(nr-len(p['starting_values']))
    loc={n:n for n in range(len(p['starting_values']))}; out=[]
    for n in sorted(live):
        rec=nodes[n][1]
        if rec is None: continue
        op,a,b=rec
        if a not in loc or b not in loc: return None
        ia,ib=loc[a],loc[b]
        for x in set((a,b)): uses[x]-=1
        free=[i for i,x in enumerate(slots) if x is None or uses[x]==0]
        if not free: return None
        d=free[0]; old=slots[d]
        if old is not None: loc.pop(old,None)
        slots[d]=n; loc[n]=d; out.append([op,ia,ib,d])
    try: verify(p,out)
    except ValueError: return None
    return out

def recipes(t,values):
    """All single-instruction producers of t from the indexed earlier values."""
    for a,ia in values.items():
        for op,b in (('+',t-a),('-',a-t),('*',t//a if t%a==0 else 0),('/',a//t if a%t==0 else 0)):
            if b in values: yield (op,ia,values[b])

def optimize(p,program,passes=2):
    best=program; nodes,roots=graph(p,best)
    for _ in range(passes):
        changed=False
        for n,(t,rec) in enumerate(nodes):
            if rec is None: continue
            values={v:i for i,(v,_) in enumerate(nodes[:n])}
            alternatives=list(recipes(t,values))
            if t in values:
                # Rewire users and roots to a prior producer, preserving acyclicity.
                prior=values[t]; candidate=list(nodes)
                candidate=[(v,(rr[0],prior if rr[1]==n else rr[1],prior if rr[2]==n else rr[2])) if rr else (v,rr) for v,rr in candidate]
                rr=[prior if x==n else x for x in roots]
                result=emit(p,candidate,rr)
                if result is not None and len(result)<len(best): nodes,roots,best=candidate,rr,result; changed=True
            for alt in alternatives:
                if alt==nodes[n][1]: continue
                candidate=list(nodes); candidate[n]=(t,alt); result=emit(p,candidate,roots)
                if result is not None and len(result)<len(best): nodes,best=candidate,result; changed=True
        result=emit(p,nodes,roots)
        if result is not None and len(result)<len(best): best=result; changed=True
        if not changed: break
        nodes,roots=graph(p,best)
    return best

def optimize_depth2(p,program,node_budget=16,input_budget=40):
    """Bounded two-operation bridge search; exact replay gates heuristic candidates.

    This is single-output cone repair, not complete multi-output synthesis.
    The full graph retains other target roots and external consumers.
    """
    best=program; nodes,roots=graph(p,best); live=closure(nodes,roots)
    ranked=sorted((n for n in live if nodes[n][1]),key=lambda n:len(closure(nodes,[n])),reverse=True)[:node_budget]
    for n in ranked:
        t=nodes[n][0]; values={v:i for i,(v,_) in enumerate(nodes[:n]) if i in live}
        # Favor recent existing results, while retaining starting values.
        selected=list(values.items())[-input_budget:]+[(v,i) for i,(v,r) in enumerate(nodes[:n]) if r is None]
        values=dict(selected); tried=set(); incumbent_nodes=len(closure(nodes,roots))
        for a,ia in list(values.items()):
            inverses=[('+',t-a,False),('-',t+a,False),('-',a-t,True),('*',t//a if t%a==0 else 0,False),('/',t*a,False),('/',a//t if a%t==0 else 0,True)]
            if ia==next(iter(values.values())) and isqrt(t)**2==t:
                inverses.append(('*',isqrt(t),2))
            for op,x,reverse in inverses:
                if not 0<x<=p['value_limit']: continue
                for inner in recipes(x,values):
                    key=(inner,op,ia,reverse)
                    if key in tried: continue
                    tried.add(key)
                    # Insert bridge before n; shift every old dependency at/after n.
                    shift=lambda k:k+1 if k>=n else k
                    cand=[(v,(r[0],shift(r[1]),shift(r[2]))) if r else (v,None) for v,r in nodes]
                    cand.insert(n,(x,inner)); cand[n+1]=(t,(op,n,n) if reverse==2 else ((op,ia,n) if reverse else (op,n,ia)))
                    rr=[shift(r) for r in roots]
                    if len(closure(cand,rr))>=incumbent_nodes: continue
                    out=emit(p,cand,rr)
                    if out is not None and len(out)<len(best):
                        return optimize(p,out)  # Rebuild SSA indices before another repair.
    return best

"""Run after defining sleigh/core.py in the same notebook cell, or from repository."""
from pathlib import Path
import csv,json,time,hashlib
try:
    from sleigh.core import verify,optimize
except ImportError:
    pass  # standalone notebook includes core above this script
csv.field_size_limit(1<<24)
root=Path('/kaggle/input'); candidates=list(root.rglob('*.csv'))
puzzle_paths=[p for p in candidates if p.name=='puzzles.csv']
assert puzzle_paths,'Competition puzzles.csv not attached'
with puzzle_paths[0].open() as f: raw=list(csv.DictReader(f))
puzzle_map={}
for row in raw:
    row['starting_values']=json.loads(row['starting_values']); row['targets']=json.loads(row['targets'])
    row['registers']=int(row['registers']); row['value_limit']=int(row['value_limit']); puzzle_map[row['id']]=row
assert len(puzzle_map)==1000
bank={}; provenance={}; rejected=0
paths=candidates+([Path('/kaggle/working/submission.csv')] if Path('/kaggle/working/submission.csv').exists() else [])
for path in paths:
    with path.open() as f:
        reader=csv.DictReader(f)
        if not {'id','program'}<=set(reader.fieldnames or []): continue
        for row in reader:
            pid=row['id']
            if pid not in puzzle_map: continue
            try:
                program=json.loads(row['program']); verify(puzzle_map[pid],program)
            except (ValueError,TypeError,KeyError): rejected+=1; continue
            if pid not in bank or len(program)<len(bank[pid]): bank[pid]=program; provenance[pid]=str(path)
assert len(bank)==1000, f'Only {len(bank)} valid baseline puzzles'
before=sum(map(len,bank.values())); print('S001_BASELINE',before,flush=True)
assert before<=127662, 'Baseline worse than known incumbent; stop to recover correct input'
start=time.time(); receipts=[]
with open('/kaggle/working/s001_checkpoints.jsonl','a') as cp:
    for index,pid in enumerate(sorted(bank)):
        old=len(bank[pid]); program=optimize(puzzle_map[pid],bank[pid]); verify(puzzle_map[pid],program); bank[pid]=program
        record=dict(id=pid,before=old,after=len(program),saved=old-len(program),source=provenance[pid]); receipts.append(record)
        cp.write(json.dumps(dict(receipt=record,program=program))+'\n'); cp.flush()
        if index%25==0: print('S001_PROGRESS',index+1,'saved',sum(r['saved'] for r in receipts),flush=True)
score=sum(map(len,bank.values()))
output=Path('/kaggle/working/mistletoe_submission.csv')
with output.open('w',newline='') as f:
    writer=csv.writer(f); writer.writerow(['id','program']); writer.writerows((pid,json.dumps(bank[pid],separators=(',',':'))) for pid in sorted(bank))
with output.open() as f:
    result=list(csv.DictReader(f)); assert len(result)==1000 and len({r['id'] for r in result})==1000
    assert sum(verify(puzzle_map[r['id']],json.loads(r['program'])) for r in result)==score
report=dict(experiment='S001',notebook='Mistletoe & Moonlight',baseline=before,score=score,saved=before-score,changed_puzzles=sum(r['saved']>0 for r in receipts),seconds=time.time()-start,rejected_input_programs=rejected,output_sha256=hashlib.sha256(output.read_bytes()).hexdigest(),kaggle_submitted=False)
Path('/kaggle/working/s001_receipt.json').write_text(json.dumps(report,indent=2))
print('S001_FINAL',json.dumps(report),flush=True)

# Bounded S001B pilot; run after kaggle_run.py in the same Python session.
from time import monotonic
pilot_ids=sorted(bank,key=lambda pid:len(bank[pid]),reverse=True)[:40]
bridge_start=monotonic(); bridge_before=sum(map(len,bank.values())); bridge_changes=[]
for k,pid in enumerate(pilot_ids):
    old=len(bank[pid]); candidate=optimize_depth2(puzzle_map[pid],bank[pid],node_budget=8,input_budget=32)
    verify(puzzle_map[pid],candidate)
    if len(candidate)<old: bank[pid]=candidate; bridge_changes.append(dict(id=pid,saved=old-len(candidate)))
    print('S001B_PROGRESS',k+1,'saved',sum(r['saved'] for r in bridge_changes),flush=True)
    if monotonic()-bridge_start>600: break
bridge_report=dict(experiment='S001B',puzzles_tested=k+1,before=bridge_before,score=sum(map(len,bank.values())),changes=bridge_changes,seconds=monotonic()-bridge_start,kaggle_submitted=False)
Path('/kaggle/working/s001b_receipt.json').write_text(json.dumps(bridge_report,indent=2))
with open('/kaggle/working/mistletoe_submission.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['id','program']); w.writerows((pid,json.dumps(bank[pid],separators=(',',':'))) for pid in sorted(bank))
print('S001B_FINAL',json.dumps(bridge_report),flush=True)
