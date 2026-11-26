# Joint recipe pilot, after baseline and core definitions.
joint_start=monotonic(); joint_before=sum(map(len,bank.values())); joint_changes=[]; joint_details=[]
# Stratified deterministic selection: high-cost, middle, and regular samples.
ordered=sorted(bank,key=lambda pid:len(bank[pid]),reverse=True)
joint_ids=list(dict.fromkeys(ordered[:15]+ordered[450:460]+ordered[::67]))[:40]
for jj,pid in enumerate(joint_ids):
    old=len(bank[pid]); candidate,detail=optimize_joint(puzzle_map[pid],bank[pid],seconds=2)
    verify(puzzle_map[pid],candidate); bank[pid]=candidate; detail.update(id=pid,before=old,after=len(candidate));joint_details.append(detail)
    if len(candidate)<old: joint_changes.append(dict(id=pid,saved=old-len(candidate)))
    print('S002_PROGRESS',jj+1,'saved',sum(r['saved'] for r in joint_changes),flush=True)
joint_report=dict(experiment='S002',puzzles_tested=len(joint_ids),before=joint_before,score=sum(map(len,bank.values())),changes=joint_changes,details=joint_details,seconds=monotonic()-joint_start,kaggle_submitted=False)
Path('/kaggle/working/s002_receipt.json').write_text(json.dumps(joint_report,indent=2))
with open('/kaggle/working/mistletoe_submission.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','program']);w.writerows((pid,json.dumps(bank[pid],separators=(',',':'))) for pid in sorted(bank))
print('S002_FINAL',json.dumps({k:v for k,v in joint_report.items() if k!='details'}),flush=True)
