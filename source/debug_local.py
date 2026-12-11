from itertools import product
from package import *
from physical import ray
for kind,side in product(KINDS,a.SIDES):
  loc=folder(kind,side)
  key,plane,target=a.definition(kind,side)
  leaf=loc/(key+".10d")
  field=leaf.with_suffix(".sdfb")
  [d]=examine(loc.parent/"source-leaf.hmc")
  t=h.topology(leaf)
  u=Surface(ROOT/REVISION/side/"export"/(side+".10d"))
  l=Surface(leaf)
  print(kind,side,d["wallTriangles"],d["lumenTriangles"],t["degenerate"], [(c["boundaryEdges"],c["inconsistentWindingEdges"],c["signedVolumeMm3"]) for c in t["components"]],flush=True)
  for x in ([2.17,2.7,3.2,3.8,4.32] if kind=="hinge" else [-.76,-.4,.1,.4,.76]):
    p,q=ray(kind,side,x)
    print(x,u.hits(p,q),l.hits(p,q),flush=True)
  try:
    print("cap",cap_centroid_filter(field,leaf,plane),flush=True)
  except Exception as e: print("cap fail",type(e).__name__,str(e)[:230],flush=True)
