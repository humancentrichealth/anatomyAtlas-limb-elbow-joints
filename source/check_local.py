from itertools import product
from package import *
for kind,side in product(KINDS,a.SIDES):
    area=folder(kind,side)
    key,plane,target=a.definition(kind,side)
    leaf=area/(key+".10d")
    field=leaf.with_suffix(".sdfb")
    [d]=examine(area.parent/"source-leaf.hmc")
    topology=h.topology(leaf)
    print(kind,side,d["wallTriangles"],d["lumenTriangles"],topology["passClosed"],flush=True)
    r=registration(Surface(ROOT/REVISION/side/"export"/(side+".10d")),Surface(leaf),kind,side)
    print("tracks",r["polylineCollisionTests"],r["freeSeedM"],r["nativeWholeWallGapMm"][:5],flush=True)
    occupied=field_check(field,r["freeSeedM"])
    print("sign",occupied["positiveAtAnchor"],occupied["exteriorReach"],flush=True)
    print("cap",cap_centroid_filter(field,leaf,plane),flush=True)
