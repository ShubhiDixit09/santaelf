import argparse,csv,json,hashlib,os,time
from pathlib import Path
from .core import verify,optimize

def rows(path):
    with open(path,newline='') as f: return list(csv.DictReader(f))

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--puzzles',required=True); ap.add_argument('--baseline',nargs='+',required=True); ap.add_argument('--out',default='artifacts/S001'); args=ap.parse_args()
    out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    puzzles={}
    for row in rows(args.puzzles):
        for k in ('starting_values','targets'): row[k]=json.loads(row[k])
        for k in ('registers','value_limit'): row[k]=int(row[k])
        puzzles[row['id']]=row
    best={}; sources={}; hashes={}; failures=[]
    for path in args.baseline:
        hashes[path]=hashlib.sha256(Path(path).read_bytes()).hexdigest()
        rs=rows(path)
        if len(rs)!=len(puzzles) or {r['id'] for r in rs}!=set(puzzles): raise ValueError('baseline ID coverage')
        for row in rs:
            id=row['id']; program=json.loads(row['program'])
            try: verify(puzzles[id],program)
            except ValueError as e: failures.append({'file':path,'id':id,'error':str(e)}); continue
            if id not in best or len(program)<len(best[id]): best[id]=program; sources[id]=path
    if set(best)!=set(puzzles): raise ValueError('no valid baseline for some puzzles')
    before=sum(map(len,best.values())); receipts=[]; start=time.time()
    # Append-only per-puzzle checkpoints survive interruption.
    with open(out/'checkpoints.jsonl','a') as cp:
        for id,p in puzzles.items():
            old=len(best[id]); best[id]=optimize(p,best[id]); verify(p,best[id])
            receipt={'id':id,'before':old,'after':len(best[id]),'saved':old-len(best[id]),'source':sources[id]}; receipts.append(receipt)
            cp.write(json.dumps({'receipt':receipt,'program':best[id]})+'\n'); cp.flush()
    tmp=out/'submission.tmp'
    with open(tmp,'w',newline='') as f:
        w=csv.writer(f); w.writerow(['id','program']); w.writerows((id,json.dumps(best[id],separators=(',',':'))) for id in sorted(best))
    # Round trip through serialized CSV before promotion.
    score=sum(verify(puzzles[r['id']],json.loads(r['program'])) for r in rows(tmp))
    os.replace(tmp,out/'submission.csv')
    report={'experiment':'S001','puzzles':len(puzzles),'baseline_score':before,'score':score,'saved':before-score,'changed_puzzles':sum(r['saved']>0 for r in receipts),'seconds':time.time()-start,'baseline_sha256':hashes,'invalid_candidates':failures,'kaggle_submitted':False}
    (out/'receipt.json').write_text(json.dumps(report,indent=2))
    with open(out/'per_puzzle.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=receipts[0].keys()); w.writeheader(); w.writerows(receipts)
    print(json.dumps(report,indent=2))
if __name__=='__main__': main()
