from pathlib import Path
p=Path("author.py")
s=p.read_text()
start=s.index('def hinge_profile():')
stop=s.index('def ring_centerline',start)
s=s[:start]+'''def hinge_profile(side):
    # The acquisition surface is the checked native side used for exact
    # sectional registration. Radial hits capture final triangulated geometry.
    from physical import Surface
    record=ROOT/"native-f"/side/"export"/(side+".10d")
    native=Surface(record)
    stations=(-11.25,-10,-9,-8,-7,-6,-5,-4,-2.75)
    ts=tuple(2.27+(4.09-2.27)*i/44 for i in range(45))
    result=[]
    for x in stations:
        inside=[]
        outside=[]
        for t in ts:
            start=wheel(x,t,4.3)
            finish=wheel(x,t,14.3)
            boundaries=native.hits(mm(start,side),mm(finish,side))
            if len(boundaries)!=2:
                raise RuntimeError((side,x,t,boundaries))
            inside.append(lerp(start,finish,boundaries[0]+.0008))
            outside.append(lerp(start,finish,boundaries[1]-.0008))
        result.append(inside+outside[::-1])
    return result

''' +s[stop:]
s=s.replace('negative=hinge_profile()','negative=hinge_profile(side)').replace('if e==1:quad=quad[::-1]','if e==0:quad=quad[::-1]')
start=s.index('def local_distal(')
s=s[:start]+s[start:].replace('negative,side,caps=False,flip=True','negative,side,caps=False,flip=False').replace('fan(rows,key,cap,side,True)','fan(rows,key,cap,side,False)')
p.write_text(s)
p=Path("physical.py")
s=p.read_text().replace('hinge=(2.15,4.35)','hinge=(2.29,4.07)')
p.write_text(s)
p=Path("package.py")
s=p.read_text().replace('root=ROOT/("native-e" if kind=="proximal" else REVISION)','root=ROOT/("native-e" if kind=="proximal" else "native-g")')
p.write_text(s)
