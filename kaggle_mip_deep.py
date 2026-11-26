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

