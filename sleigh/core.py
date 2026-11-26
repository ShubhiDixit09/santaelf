"""Exact arithmetic replay, SSA construction, bounded recipe rewriting and allocation."""
import json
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
