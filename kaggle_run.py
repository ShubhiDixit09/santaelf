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
