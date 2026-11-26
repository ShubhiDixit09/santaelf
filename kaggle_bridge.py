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
