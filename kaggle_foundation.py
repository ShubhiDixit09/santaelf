# Execute after core/foundation definitions and attached input discovery.
import hashlib,itertools,shutil,resource
foundation_dir=Path('/kaggle/working/cocoa_foundation');foundation_dir.mkdir(exist_ok=True)
# Freeze the actual incoming portfolio; no drift within ablations.
control={pid:list(program) for pid,program in bank.items()}
control_score=sum(map(len,control.values()))
with (foundation_dir/'control.json').open('w') as f:json.dump(control,f)
manifest=[]
for name in ('puzzles.csv','practice_puzzles.csv','sample_submission.csv'):
 for path in Path('/kaggle/input').rglob(name):
  manifest.append(dict(name=name,path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
(foundation_dir/'inputs.json').write_text(json.dumps(dict(control_score=control_score,files=manifest,provenance=provenance),indent=2))
profiles=[profile(puzzle_map[pid],control[pid]) for pid in sorted(control)]
with (foundation_dir/'puzzle_profile.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=profiles[0].keys());w.writeheader();w.writerows(profiles)
selection=pilot40(profiles)
(foundation_dir/'pilot40.json').write_text(json.dumps(selection))
assert len(selection)==40 and len({p for p,g in selection})==40
assert Counter(g for p,g in selection)==dict(high_cost=10,shared=10,medium=10,random=10)
foundation_results=[]
# Independent ablations: every configuration starts from the same control.
for beam,seed in itertools.product((32,128,512),(17,43,101)):
 configuration_start=time.monotonic();cpu_start=time.process_time()+resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime+resource.getrusage(resource.RUSAGE_CHILDREN).ru_stime;saved=0;changes=[];regions_count=0
 for pi,(pid,group) in enumerate(selection):
  candidate,detail=search_connected(puzzle_map[pid],control[pid],'/kaggle/working/sleigh_search',beam=beam,seed=seed,milliseconds=100,max_regions=3)
  verify(puzzle_map[pid],candidate);gain=len(control[pid])-len(candidate);saved+=gain;regions_count+=detail['regions_tested']
  if len(candidate)<len(bank[pid]):bank[pid]=candidate;changes.append(dict(id=pid,saved=gain,group=group))
 elapsed=time.monotonic()-configuration_start
 cpu_seconds=time.process_time()+resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime+resource.getrusage(resource.RUSAGE_CHILDREN).ru_stime-cpu_start
 record=dict(experiment='S005_foundation',beam=beam,seed=seed,puzzles=40,regions=regions_count,saved=saved,seconds=elapsed,saved_per_wall_minute=saved*60/max(elapsed,.001),cpu_seconds=cpu_seconds,saved_per_cpu_minute=saved*60/max(cpu_seconds,.001),changes=changes)
 foundation_results.append(record)
 with (foundation_dir/'ablations.jsonl').open('a') as f:f.write(json.dumps(record)+'\n')
 print('FOUNDATION_CONFIG',json.dumps(record),flush=True)
foundation_report=dict(experiment='S005_foundation',control_score=control_score,score=sum(map(len,bank.values())),puzzles_profiled=len(profiles),pilot_puzzles=40,configs=foundation_results,kaggle_submitted=False)
(foundation_dir/'receipt.json').write_text(json.dumps(foundation_report,indent=2))
with (foundation_dir/'submission.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['id','program']);w.writerows((pid,json.dumps(bank[pid],separators=(',',':'))) for pid in sorted(bank))
print('FOUNDATION_FINAL',json.dumps({k:v for k,v in foundation_report.items() if k!='configs'}),flush=True)
