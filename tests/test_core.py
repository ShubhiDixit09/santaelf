import unittest,random
from sleigh.core import verify,optimize,graph,emit,arithmetic
class CoreTests(unittest.TestCase):
 def p(self,start,targets,limit=1000): return dict(starting_values=start,targets=targets,value_limit=limit,registers=48)
 def test_shared_targets(self):
  p=self.p([7,9],[63,126,189]); program=[['*',0,1,2],['+',2,2,3],['+',0,0,4],['+',4,0,4],['*',4,1,5]]
  q=optimize(p,program); self.assertEqual(verify(p,q),3)
 def test_overwrite(self):
  p=self.p([3],[1,2,5,8],9); q=[['/',0,0,1],['-',0,1,2],['+',0,2,3],['+',0,3,0]]
  self.assertEqual(verify(p,q),4); self.assertEqual(verify(p,emit(p,*graph(p,q))),4)
 def test_invalid(self):
  for q in ([['/',0,1,2]],[['-',0,0,0]],[['+',0,47,1]],[['*',0,0,0]],[['+',0,1,48]]):
   with self.assertRaises(ValueError): verify(self.p([3,2],[],8),q)
 def test_initial_targets_and_dead(self): self.assertEqual(optimize(self.p([3],[3]),[['+',0,0,1]]),[])
 def test_fuzz(self):
  rng=random.Random(43)
  for _ in range(100):
   p=self.p([1,3],[]); regs=[1,3]+[None]*46; q=[]; seen=[]
   for k in range(40):
    available=[i for i,v in enumerate(regs) if v is not None]; i,j=rng.choices(available,k=2); op=rng.choice('+-*/'); d=rng.randrange(48)
    try: v=arithmetic(op,regs[i],regs[j],1000)
    except ValueError: continue
    q.append([op,i,j,d]); regs[d]=v; seen.append(v)
   p['targets']=rng.sample(seen,min(4,len(seen))); new=optimize(p,q); verify(p,new); self.assertLessEqual(len(new),len(q))
if __name__=='__main__': unittest.main()

class BridgeTests(unittest.TestCase):
 def test_two_operation_bridge(self):
  from sleigh.core import optimize_depth2
  p=dict(starting_values=[3,7],targets=[100],value_limit=1000,registers=48)
  # Build 10 in two operations then 100; bridge can use (3*3)+7 only if legal target, this fixture verifies preservation.
  q=[['+',0,1,2],['*',2,2,3]]
  result=optimize_depth2(p,q); self.assertEqual(verify(p,result),2)
 def test_random_bridges(self):
  from sleigh.core import optimize_depth2
  rng=random.Random(17)
  for _ in range(30):
   p=dict(starting_values=[2,3,7],targets=[],value_limit=10000,registers=48); r=[2,3,7]+[None]*45; q=[]; seen=[]
   for k in range(30):
    available=[i for i,v in enumerate(r) if v is not None]; i,j=rng.choices(available,k=2); d=rng.randrange(48); op=rng.choice('+-*/')
    try: v=arithmetic(op,r[i],r[j],10000)
    except ValueError: continue
    q.append([op,i,j,d]);r[d]=v;seen.append(v)
   p['targets']=rng.sample(seen,min(3,len(seen))); result=optimize_depth2(p,q,node_budget=4,input_budget=12); verify(p,result); self.assertLessEqual(len(result),len(q))
