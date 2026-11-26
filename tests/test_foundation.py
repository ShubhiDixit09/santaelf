import unittest,shutil,subprocess,tempfile
from pathlib import Path
from sleigh.foundation import profile,pilot40,search_connected
from sleigh.independent import verify_cpp
class FoundationTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  if not shutil.which('g++'):raise unittest.SkipTest('g++ required')
  cls.tmp=tempfile.TemporaryDirectory();cls.binary=str(Path(cls.tmp.name)/'search');cls.verifier=str(Path(cls.tmp.name)/'verify')
  for source,out in [('src/engines/exact_rewrite.cpp',cls.binary),('src/verify.cpp',cls.verifier)]:subprocess.run(['g++','-std=c++20','-O2',source,'-o',out],check=True)
 @classmethod
 def tearDownClass(cls):cls.tmp.cleanup()
 def fixture(self):
  return dict(id='toy',registers=48,value_limit=1000,starting_values=[7,9],targets=[63,126,189]),[['*',0,1,2],['+',2,2,3],['+',0,0,4],['+',4,0,4],['*',4,1,5]]
 def test_cpp_multioutput_and_trace(self):
  p,q=self.fixture();r,receipt=search_connected(p,q,self.binary,beam=128,milliseconds=2000,max_regions=50);self.assertEqual(len(r),3);self.assertEqual(verify_cpp(p,r,self.verifier,trace=True),3)
 def test_stratification(self):
  p,q=self.fixture();rows=[]
  for i in range(100):
   p=dict(p,id=f'p{i}');row=profile(p,q);row['baseline_steps']=i;rows.append(row)
  pilot=pilot40(rows);self.assertEqual(len(pilot),40);self.assertEqual(len(set(p for p,g in pilot)),40)
 def test_cpp_rejects_overflow_and_undefined(self):
  for packet in ('48 1000000000000000000 1\n1000000000000000000\n0\n1\n* 0 0 0\n','48 100 1\n3\n0\n1\n+ 0 47 0\n'):
   r=subprocess.run([self.verifier],input=packet,text=True,capture_output=True);self.assertNotEqual(r.returncode,0)
