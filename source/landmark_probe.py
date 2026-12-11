from package import *
from math import dist
whole=Surface(PRIMARY/(SLUG+".10d"))
for sym,pts in {
    "annular": [(y,z,(-7,y,z),(9,y,z)) for y in (-12,-13,-14,-15,-16,-17) for z in (-7,-6,-5,5,6,7)],
    "tfcc": [(x,z,(x,-241,z),(x,-252,z)) for x in (-11,-10,-9,-8,-7,-6) for z in (-4,-3,-2,0,1,2)],
}.items():
    print(sym)
    ff=[]
    for y,z,p,q in pts:
        p,q=a.mm(p,"right"),a.mm(q,"right")
        hits=whole.hits(p,q)
        if len(hits)>1:
            ff.append(((hits[1]-hits[0])*dist(p,q)*1000,y,z,hits))
    print(sorted(ff)[:9],flush=True)
