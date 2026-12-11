from package import *
from math import dist
for side in a.SIDES:
    p=ROOT/"native-i"/f"attachment-{side}"/"export"/f"{side}-annular-ulnar-attachments.10d"
    tp=h.topology(p)
    print(side,tp["passClosed"],[c["signedVolumeMm3"] for c in tp["components"]],flush=True)
    surface=Surface(ROOT/"native-f"/side/"export"/(side+".10d"))
    insert=Surface(p)
    for z in (-5,5):
        p0,p1=a.mm((-7,-14,z),side),a.mm((9,-14,z),side)
        b=surface.hits(p0,p1)
        j=insert.hits(p0,p1)
        print(z,b,j,[(r*dist(p0,p1)*1000) for r in (j[0]-b[0],b[1]-j[1])],flush=True)
