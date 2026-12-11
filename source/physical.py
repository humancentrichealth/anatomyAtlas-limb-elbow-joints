# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0
"""Native finite-surface contact and physically cleared registered routes."""
from math import cos, pi, sin, dist
from struct import unpack_from
from pathlib import Path

import author as a
import native_helpers as h


class Surface:
    def __init__(self, path):
        _, p, f, _ = h.mesh_data(Path(path))
        self.triangles = [[p[i] for i in tri] for tri in f]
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


def ray(kind,side,t):
    if kind == "hinge":
        x = -7.0
        begin, end = a.wheel(x,t,4.3), a.wheel(x,t,14.3)
    elif kind == "proximal":
        y = -17.
        x = 13.50 + 3.95*a.gauss(y,-16,22)
        begin, end = (x,y,.10), (x+15*cos(t),y,.10+15*sin(t))
    else:
        y = -235.8
        x,z=-8.066,1.175
        begin, end = (x,y,z), (x+10*cos(t),y,z+10*sin(t))
    return a.mm(begin,side),a.mm(end,side)


def registration(whole, local, kind, side):
    span = dict(hinge=(2.29,4.07), proximal=(-.78,5.50),distal=(-.78,.78))[kind]
    angles=[span[0]+(span[1]-span[0])*i/40 for i in range(41)]
    references = []
    for angle in angles:
        p,q=ray(kind,side,angle)
        local_hits=local.hits(p,q)
        primary_hits=whole.hits(p,q)
        if kind=="hinge":
            if len(local_hits)<2:
                continue
            wet=local_hits[:2]
        elif kind=="proximal":
            if len(local_hits)<2:
                continue
            wet=local_hits[:2]
        else:
            if len(local_hits)<2:
                continue
            wet=local_hits[:2]
        if len(primary_hits)<2:
            continue
        observed=[min(primary_hits,key=lambda h:abs(h-x)) for x in wet]
        gap=dist(p,q)*1000
        if observed[0]>=observed[1] or max(abs(x-y) for x,y in zip(wet,observed))*gap>.32:
            continue
        point=a.lerp(p,q,sum(observed)/2)
        references.append((float(angle),point,[(x-y)*gap for x,y in zip(wet,observed)],
                           (observed[1]-observed[0])*gap,[a.lerp(p,q,x) for x in observed]))
    if not references:
        raise RuntimeError((kind,side,span))
    stretches=[[]]
    step=(span[1]-span[0])/40
    for record in references:
        if stretches[-1]:
            before=stretches[-1][-1]
            if record[0]-before[0]>1.01*step or local.hits(before[1],record[1]) or whole.hits(before[1],record[1]):
                stretches.append([])
        stretches[-1].append(record)
    track=max(stretches,key=len)
    seed=track[len(track)//2][1]
    return dict(freeSeedM=seed, angleRad=[r[0] for r in track],clearPathM=[r[1] for r in track],
                nativeWholeWallGapMm=[r[3] for r in track], pairedNativeInterfaceM=[r[4] for r in track],
                signedCarrierMinusWholeBoundaryMm=[r[2] for r in track],
                polylineCollisionTests=len(track)-1,
                scope="Every segment was tested against the acquired primary and regional triangle boundaries. Opposing-wall separation is the distance along each measured native ray.")


def rig(leaf):
    r=h.section_bytes(leaf,16)
    lex=h.section_bytes(leaf,8)
    assert r[:4]==b"SKL2" and unpack_from("<H",r,8)[0]==len(a.rig_defs())
    result={}
    for i,(iri,parent,limits) in enumerate(a.rig_defs()):
        begin=32+i*64
        observed,ancestry=unpack_from("<QH",r,begin)
        key=0xcbf29ce484222325
        for c in iri.encode("utf-8"):
            key=((key^c)*0x100000001b3)&0xffffffffffffffff
        assert observed==key&0x0fffffffffffffff and iri.encode("utf-8") in lex
        assert parent is None or ancestry==parent
        actual=unpack_from("<4f",r,begin+16)
        assert max(abs(x-y) for x,y in zip(actual,limits))<1e-6
        result[iri]=dict(index=i,parent=parent,semanticHash=f"{observed:016x}",limitsRad=actual)
    return result


def rotate(points, pivot, axis, radians):
    out=[]
    for point in points:
        relative=a.sub(point,pivot)
        rotated=a.add(a.add(a.add(pivot,relative,cos(radians)),a.cross(axis,relative),sin(radians)),
                      axis,a.dot(relative,axis)*(1-cos(radians)))
        out.append(rotated)
    return out


def humeroradial(surface,side):
    evidence=[]
    for dx in (-2,-1,0,1,2):
        for z in (-2,-1,0,1,2):
            p=a.mm((17.45+dx,-16,z),side)
            q=a.mm((17.45+dx,-5,z),side)
            hits=surface.hits(p,q)
            if len(hits)==2:
                witnesses=[a.lerp(p,q,t) for t in hits]
                evidence.append(dict(rayModelM=[p,q],opposingNativeWallM=witnesses,
                                     radiocapitellarGapMm=dist(*witnesses)*1000))
    assert len(evidence)>=9,(side,evidence)
    return evidence


def tfcc_interface(surface,side):
    candidates=[]
    for x,z in ((-9.4,-3),(-9,-3),(-8.8,-2.9),(-9.1,-2.8),(-8.9,-2.7),
                (-9.7,-2.5),(-9.1,-3.35),(-8.8,-3.5)):
        p=a.mm((x,-247,z),side)
        q=a.mm((x,-252,z),side)
        hits=surface.hits(p,q)
        if len(hits)==3:
            witnesses=[a.lerp(p,q,t) for t in hits]
            candidates.append(dict(rayModelM=[p,q],distalUlnaExitM=witnesses[0],tfccEntryM=witnesses[1],
                                   tfccExitM=witnesses[2],ulnaDiscAxialGapMm=dist(*witnesses[:2])*1000,
                                   discAxialSpanMm=dist(*witnesses[1:])*1000))
    assert len(candidates)>=4,(side,candidates)
    return candidates


def motion(leaf, tracked):
    native_rig=rig(leaf)
    surface=Surface(leaf)
    samples={}
    for side in a.SIDES:
        p=a.mm((17.43,-17,.10),side)
        q=a.mm((-8.06,-240,1.18),side)
        direction=a.unit(a.sub(q,p))
        hinge=a.mm((0,0,0),side)
        hx=a.unit(a.sub(a.mm((1,0,0),side),hinge))
        motion_parameters=(
            ("hinge",hinge,hx,1),
            ("proximal",p,direction,0),
            ("distal",p,direction,1))
        interfaces={}
        for kind,_,_,moving in motion_parameters:
            native=tracked[kind,side]["pairedNativeInterfaceM"]
            interfaces[kind]=([pair[moving] for pair in native],[pair[1-moving] for pair in native])
        phase=[]
        for f in (i/24 for i in range(25)):
            ang=.03*sin(f*pi)
            spin=.026*sin(f*2*pi)
            reps={}
            for kind,center,axis,_ in motion_parameters:
                moving,stationary=interfaces[kind]
                theta=ang if kind=="hinge" else spin
                moved=rotate(moving,center,axis,theta)
                radius=lambda x: dist((0,0,0),a.cross(a.sub(x,center),axis))
                residual=max(abs(radius(x)-radius(y)) for x,y in zip(moving,moved))
                offsets=[1000*dist(x,y) for x,y in zip(moving,moved)]
                separations=[1000*min(dist(x,y) for y in stationary) for x in moved]
                reps[kind]=dict(rotationRad=theta,maximumNativeWallExcursionMm=max(offsets),
                                rigidAxisRadiusResidualMm=residual,
                                minDistanceToSampledOpposingNativeWallMm=min(separations),
                                maxDistanceToSampledOpposingNativeWallMm=max(separations),
                                posedNativeWallWitnessM=moved)
            phase.append(dict(phase=f,nativeWitnessReplay=reps))
        samples[side]=dict(proximalAnatomicPivotM=list(p),distalUlnarAxisAnchorM=list(q),
                           forearmAxisDirection=list(direction),hingeOriginM=list(hinge),
                           hingeDirection=list(hx),sampledPhases=phase,
                           humeroradialOpposingFinitePatch=humeroradial(surface,side),
                           ulnarStyloidToTfccFinitePatch=tfcc_interface(surface,side))
    return dict(source=h.pin(leaf),nativeParentedRig=native_rig,sides=samples,
                scope="Exact native opposing wall witnesses are measured in the fixed shell. Their small rigid teaching perturbations reconstruct elbow and forearm kinematics around the chart axes. Reported distances are between sampled opposing surface points. The full SKL2 range, cartilage pressure and muscle forces have no verified dynamics model.")
