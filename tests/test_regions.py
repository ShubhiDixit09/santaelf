import unittest
from sleigh.regions import bounded_multi_output_search,optimize_regions
from sleigh.core import verify
class MultiOutputTests(unittest.TestCase):
 def test_joint_outputs(self):
  solution=bounded_multi_output_search([7,9],{63,126,189},1000,3,beam=128,seconds=2)
  self.assertIsNotNone(solution); self.assertEqual(len(solution),3)
 def test_target_occurrence_and_boundary(self):
  p=dict(starting_values=[7,9],targets=[63,126,189],value_limit=1000,registers=48)
  q=[['*',0,1,2],['+',2,2,3],['+',0,0,4],['+',4,0,4],['*',4,1,5]]
  r,detail=optimize_regions(p,q,seconds=3,beam=128)
  self.assertEqual(verify(p,r),3)
 def test_output_lower_bound(self):
  self.assertIsNone(bounded_multi_output_search([2],{3,4,5},100,2))
