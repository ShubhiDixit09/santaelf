# Deterministic real improvement fixture for the two-step bridge search.
from sleigh.core import verify,optimize_depth2
p=dict(starting_values=[3,7],targets=[100],value_limit=1000,registers=48)
# Original deliberately roundabout 3->6->9->10->100.
q=[['+',0,0,2],['+',2,0,3],['/',0,0,4],['+',3,4,5],['*',5,5,6]]
r=optimize_depth2(p,q)
assert verify(p,r)<len(q)
print('bridge fixture:',len(q),'->',len(r))
