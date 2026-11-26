"""Submission schema, ID coverage, serialization and dual replay gate."""
import csv,json
from .core import verify
from .independent import verify_cpp

def validate_csv(path,puzzles,cpp_binary=None,trace=False):
    expected={f'scored_{i:04d}' for i in range(1,1001)}
    if set(puzzles)!=expected:raise ValueError('incorrect puzzle IDs')
    with open(path,newline='',encoding='utf-8') as f:
        reader=csv.DictReader(f)
        if reader.fieldnames!=['id','program']:raise ValueError('CSV columns/order')
        rows=list(reader)
    if len(rows)!=1000 or {r['id'] for r in rows}!=expected:raise ValueError('incorrect submission IDs or duplicates')
    score=0
    for row in rows:
        cell=row['program']
        if not isinstance(cell,str) or len(cell.encode('utf-8'))>131072:raise ValueError('cell byte limit')
        program=json.loads(cell);p=puzzles[row['id']]
        score+=verify(p,program)
        if cpp_binary:verify_cpp(p,program,cpp_binary,trace=trace)
    return dict(puzzles=1000,score=score,dual_verified=bool(cpp_binary),register_traces_compared=bool(cpp_binary and trace))
