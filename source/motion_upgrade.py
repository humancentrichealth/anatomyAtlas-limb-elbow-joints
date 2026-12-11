from pathlib import Path
p=Path("physical.py")
s=p.read_text()
s=s.replace("references.append((float(angle),point,[(x-y)*gap for x,y in zip(wet,observed)],(observed[1]-observed[0])*gap))","references.append((float(angle),point,[(x-y)*gap for x,y in zip(wet,observed)],\n                           (observed[1]-observed[0])*gap,[a.lerp(p,q,x) for x in observed]))")
s=s.replace("nativeWholeWallGapMm=[r[3] for r in track],","nativeWholeWallGapMm=[r[3] for r in track], pairedNativeInterfaceM=[r[4] for r in track],")
start=s.index('\ndef motion(')
s=s[:start]+'''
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
                           humeroradialOpposingFinitePatch=humeroradial(surface,side))
    return dict(source=h.pin(leaf),nativeParentedRig=native_rig,sides=samples,
                scope="Exact native opposing wall witnesses are measured in the fixed shell. Their small rigid teaching perturbations reconstruct elbow and forearm kinematics around the chart axes. Reported distances are between sampled opposing surface points. The full SKL2 range, cartilage pressure and muscle forces have no verified dynamics model.")
'''
p.write_text(s)
