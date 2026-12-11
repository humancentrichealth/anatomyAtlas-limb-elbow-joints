from pathlib import Path
p=Path("physical.py")
s=p.read_text().replace("import numpy as np\n","")
s=s.replace("from math import cos, pi, sin","from math import cos, pi, sin, dist")
start=s.index('        self.points')
end=s.index('\n\ndef ray',start)
s=s[:start]+'''        self.triangles = [[p[i] for i in tri] for tri in f]
        self.records = []
        for u,v,w in self.triangles:
            mn=tuple(min(x) for x in zip(u,v,w))
            mx=tuple(max(x) for x in zip(u,v,w))
            self.records.append((mn,mx,u,a.sub(v,u),a.sub(w,u)))

    def hits(self, begin, end):
        mins=tuple(min(x,y)-1e-11 for x,y in zip(begin,end))
        maxs=tuple(max(x,y)+1e-11 for x,y in zip(begin,end))
        dx0,dy0,dz0=mins
        dx1,dy1,dz1=maxs
        d=a.sub(end,begin)
        hits=[]
        for mn,mx,origin,e1,e2 in self.records:
            if mn[0]>dx1 or mx[0]<dx0 or mn[1]>dy1 or mx[1]<dy0 or mn[2]>dz1 or mx[2]<dz0:
                continue
            normal=a.cross(d,e2)
            det=a.dot(e1,normal)
            if abs(det)<=1e-18:
                continue
            off=a.sub(begin,origin)
            u=a.dot(off,normal)/det
            if u < -1e-8 or u > 1+1e-8:
                continue
            q=a.cross(off,e1)
            v=a.dot(q,d)/det
            if v < -1e-8 or u+v > 1+1e-8:
                continue
            t=a.dot(e2,q)/det
            if 1e-8<t<1-1e-8:
                hits.append(t)
        hits.sort()
        return [s for i,s in enumerate(hits) if i==0 or s-hits[i-1]>1e-7]
''' +s[end:]
s=s.replace("angles=np.linspace(*span,41)", "angles=[span[0]+(span[1]-span[0])*i/40 for i in range(41)]")
s=s.replace("float(np.linalg.norm(np.array(q)-p)*1000)","dist(p,q)*1000")
start=s.index('    relative=points-pivot')
end=s.index('\n\ndef motion',start)
s=s[:start]+'''    out=[]
    for point in points:
        relative=a.sub(point,pivot)
        rotated=a.add(a.add(a.add(pivot,relative,cos(radians)),a.cross(axis,relative),sin(radians)),
                      axis,a.dot(relative,axis)*(1-cos(radians)))
        out.append(rotated)
    return out
''' +s[end:]
s=s.replace('np.asarray(a.mm((17.43,-17,.10),side))','a.mm((17.43,-17,.10),side)').replace('np.asarray(a.mm((-8.06,-240,1.18),side))','a.mm((-8.06,-240,1.18),side)').replace('(q-p)/np.linalg.norm(q-p)','a.unit(a.sub(q,p))').replace('np.asarray(a.mm((0,0,0),side))','a.mm((0,0,0),side)').replace('np.asarray(a.mm((1,0,0),side))-hinge','a.sub(a.mm((1,0,0),side),hinge)').replace('hx=hx/np.linalg.norm(hx)','hx=a.unit(hx)').replace('np.array(tracked[("hinge",side)]["clearPathM"])','tracked[("hinge",side)]["clearPathM"]').replace('np.array(tracked[("proximal",side)]["clearPathM"])','tracked[("proximal",side)]["clearPathM"]').replace('np.array(tracked[("distal",side)]["clearPathM"])','tracked[("distal",side)]["clearPathM"]').replace('for f in np.linspace(0,1,25):','for f in (i/24 for i in range(25)):')
s=s.replace('radii=lambda A: np.linalg.norm(np.cross(A-center,axis),axis=1)\n                residual=max(abs(radii(P)-radii(moved)))','radius=lambda x: dist((0,0,0),a.cross(a.sub(x,center),axis))\n                residual=max(abs(radius(x)-radius(y)) for x,y in zip(P,moved))')
s=s.replace('np.linalg.norm(x-y)>1e-9','dist(x,y)>1e-9').replace('float(np.linalg.norm(P-moved,axis=1).max()*1000)','1000*max(dist(x,y) for x,y in zip(P,moved))')
p.write_text(s)
p=Path("package.py")
s=p.read_text().replace('Surface(leaf).triangles.tolist()','Surface(leaf).triangles')
p.write_text(s)
