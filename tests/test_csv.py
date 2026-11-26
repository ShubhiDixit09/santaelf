import tempfile,csv,unittest
from pathlib import Path
from sleigh.validation import validate_csv
class CSVTests(unittest.TestCase):
 def test_ids_and_schema(self):
  p={f'scored_{i:04d}':dict(starting_values=[1],targets=[1],registers=48,value_limit=10) for i in range(1,1001)}
  with tempfile.TemporaryDirectory() as tmp:
   path=Path(tmp)/'s.csv'
   with path.open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','program']);w.writerows((pid,'[]') for pid in p)
   self.assertEqual(validate_csv(path,p)['score'],0)
   with path.open('a') as f:f.write('scored_0001,[]\n')
   with self.assertRaises(ValueError):validate_csv(path,p)
   with path.open('w') as f:f.write('program,id\n[],scored_0001\n')
   with self.assertRaises(ValueError):validate_csv(path,p)
