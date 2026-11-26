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
