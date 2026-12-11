# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Unpack signed native ear fields and test reach on their physical lattice."""
from collections import deque
from itertools import product
from math import dist
from struct import unpack_from
import author as a
import native_helpers as h

def native_lattice(path):
    raw=h.fs(path).read_bytes()
    version,mode,count=unpack_from("<HBxI",raw,4)
    assert raw[:4]==b"SDFB" and version in (2,3) and mode==1
    origin=unpack_from("<3f",raw,12);pitch=unpack_from("<3f",raw,24);scale=unpack_from("<f",raw,36)[0]
    grid=tuple(8*i for i in unpack_from("<3I",raw,40))
    stride,remainder=divmod(len(raw)-64,count)
    assert not remainder
    values={}
    for k in range(count):
        off=64+k*stride
        bx,by,bz,level=unpack_from("<IIIB",raw,off)
        assert level==0
        mask=unpack_from("<8Q",raw,off+1088)
        for j,v in enumerate(unpack_from("<512h",raw,off+64)):
            values[(bx*8+j%8,by*8+j//8%8,bz*8+j//64)]=v*scale if v else (-scale/4 if mask[j//64]&(1<<(j%64)) else scale/4)
    return origin,pitch,grid,scale,values


def field_check(path,seed):
    start,pitch,grid,scale,values=native_lattice(path)
    node=tuple(round((x-y)/d) for x,y,d in zip(seed,start,pitch))
    def xyz(cell):
        return [x+d*i for x,d,i in zip(start,pitch,cell)]
    def get(cell):
        return values.get(cell,32767*scale)
    base=get(node)
    result={"requestedAnchorM":seed,"nearestGridNode":node,"nodeM":xyz(node),"signedDistanceM":base,"pitchM":pitch,
            "positiveAtAnchor":base>0,"fieldSource":h.pin(path)}
    if base<=0:
        return result
    edges=[tuple(sign*x for x in t) for sign in (1,-1) for t in
           ((1,0,0),(0,1,0),(0,0,1),(1,1,0),(1,0,1),(0,1,1),(1,1,1))]
    queue=deque([node])
    parent={node:None}
    border=None
    while queue:
        q=queue.popleft()
        if any(i in (0,l-1) for i,l in zip(q,grid)):
            border=q
            break
        for step in edges:
            t=tuple(i+j for i,j in zip(q,step))
            if t not in parent and all(0<=v<l for v,l in zip(t,grid)) and get(t)>0:
                parent[t]=q
                queue.append(t)
    path_points=[]
    while border is not None:
        path_points.append({"pointM":xyz(border),"directNativeSignedDistanceM":get(border)})
        border=parent[border]
    return {**result,"sampledPositiveNodes":len(parent),"exteriorReach":bool(path_points),"exteriorTrace":path_points[::-1]}


def metres_xyz(point,side):
    return tuple(v*.001 for v in a.transform(point,side))


def connected_route(path,kind,side):
    origin,spacing,grid,scale,values=native_lattice(path)
    def xyz(cell):
        return tuple(x+d*j for x,d,j in zip(origin,spacing,cell))
    def cell(world):
        return tuple(round((x-y)/d) for x,y,d in zip(world,origin,spacing))
    def phi(q):
        return values.get(q,32767*scale)
    def inside(q):
        return all(0<=i<n for i,n in zip(q,grid))
    adjacent=[tuple(s*i for i in p) for s in (1,-1) for p in
              ((1,0,0),(0,1,0),(0,0,1),(1,1,0),(1,0,1),(0,1,1),(1,1,1))]
    exits=[]
    anchors={}
    if kind=="labyrinth":
        _,paths=a.labyrinth()
        anchors={"vestibule":(-43,.45,-2.3),**{k:xyz[len(xyz)//2] for k,xyz in paths.items()},
                 "cochlear-apical-turn":paths["cochlea"][-8]}
        center=metres_xyz(anchors["vestibule"],side)
        permit=lambda q: True
        at_exit=lambda q: any(i in (0,n-1) for i,n in zip(q,grid))
    else:
        data=a.MEATAL if kind=="meatus" else a.MID
        route=[metres_xyz(p[:3],side) for p in data]
        initial=route[-5] if kind=="meatus" else route[3]
        center=initial
        terminal=route[0] if kind=="meatus" else route[-1]
        nearest=route[1] if kind=="meatus" else route[-2]
        delta=a.unit(a.sub(terminal,nearest))
        extension=a.add(terminal,delta,.028 if kind=="meatus" else .013)
        if kind=="meatus":
            route.insert(0,extension)
        else:
            route.append(extension)
        pairs=list(zip(route,route[1:]))
        def corridor(q):
            w=xyz(q)
            for u,v in pairs:
                d=a.sub(v,u)
                f=max(0.,min(1.,a.dot(a.sub(w,u),d)/a.dot(d,d)))
                if dist(w,a.add(u,d,f))<= (.00225 if kind=="meatus" else .00155):
                    return True
            return False
        permit=corridor
        xsign=1 if delta[0]>0 else -1
        at_exit=lambda q:q[0]==(grid[0]-1 if xsign>0 else 0) and (xyz(q)[0]-terminal[0])*xsign>.001
        anchors={"anatomical-opening":data[0][:3] if kind=="meatus" else data[-1][:3]}
    base=cell(center)
    def candidates(w,radius=2):
        b=cell(w)
        return sorted((tuple(x+d for x,d in zip(b,di)) for di in product(range(-radius,radius+1),repeat=3)),
                      key=lambda n:dist(w,xyz(n)))
    start=next((n for n in candidates(center) if inside(n) and phi(n)>0 and permit(n)),None)
    assert start is not None,(side,kind,center)
    queue=deque([start])
    seen={start:None}
    exterior=None
    while queue:
        q=queue.popleft()
        if at_exit(q):
            exterior=q
            if kind!="labyrinth":
                break
        for d in adjacent:
            n=tuple(x+y for x,y in zip(q,d))
            if n not in seen and inside(n) and phi(n)>0 and permit(n):
                seen[n]=q
                queue.append(n)
    def path_to(n):
        out=[]
        while n is not None:
            out.append({"pointM":xyz(n),"nativeSignedDistanceM":phi(n),"sampleStored":n in values})
            n=seen[n]
        return out[::-1]
    traced={}
    for name,an in anchors.items():
        requested=metres_xyz(an,side)
        nearby=next((n for n in candidates(requested) if n in seen and dist(xyz(n),requested)<.00125),None)
        traced[name]={"requestedAnchorM":requested,"atReachedNativeNode":xyz(nearby) if nearby else None,
                      "trace":path_to(nearby) if nearby else []}
    result={"sourceField":h.pin(path),"pitchM":spacing,"sampledPositiveNodes":len(seen),
            "seedM":xyz(start),"seedSignedDistanceM":phi(start),
            "reachedExterior":exterior is not None,"exteriorTrace":path_to(exterior),"branches":traced}
    if kind=="labyrinth":
        assert not result["reachedExterior"] and all(x["trace"] for x in traced.values()),(kind,side,result)
    else:
        assert result["reachedExterior"] and traced["anatomical-opening"]["trace"],(kind,side,result)
    return result
