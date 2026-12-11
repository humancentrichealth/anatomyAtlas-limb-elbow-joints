# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Wave 59 Template A adapted to quantitative bilateral elbow and radioulnar charts."""
from math import sin, cos, pi, sqrt, atan2, exp
from pathlib import Path
from collections import defaultdict
import os
import json
import sys
import native_helpers as h
ROOT=Path(__file__).resolve().parent
SLUG="female-bilateral-humeroulnar-humeroradial-proximal-distal-radioulnar-annular-and-collateral-ligament-complexes-skl2"
IRI="urn:qualia:anatomy:medical-atlas:limb:adult-reference:"+SLUG+":r4"
JOB="LIMB-ELBOW-JOINTS"
PRODUCER="w79-p2-limb-elbow-joints-bilateral"
h.SLUG=SLUG; h.ASSET_IRI=IRI
SIDES=("left","right")
WALL=IRI+"#elbow-and-radioulnar-tissue"
NEUTRAL=IRI+"#unassigned-exact-contours"
HINGE=IRI+"#bilateral-humeroulnar-trochlear-synovial-cavity"
RADIO=IRI+"#bilateral-proximal-distal-radioulnar-annular-cavity"
EXACT={"coronal-bilateral-elbow-collateral-capsules":[0,0,1,0],
       "axial-bilateral-annular-radioulnar-rings":[0,1,0,.017],
       "sagittal-trochlear-olecranon-hinge":[1,0,0,0]}

def add(a,b,k=1): return tuple(x+k*y for x,y in zip(a,b))
def sub(a,b): return add(a,b,-1)
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def unit(a): return tuple(v/sqrt(dot(a,a)) for v in a)
def center(loop): return tuple(sum(p[k] for p in loop)/len(loop) for k in range(3))
def lerp(a,b,t): return add(a,sub(b,a),t)
def gauss(x,c,w):return exp(-((x-c)/w)**2)
def transform(p,side):
    x,y,z=p
    if side=="left":
        return -91.0-1.012*x,1.1+.994*y,.42+1.025*z
    return 92.4+x,y,z
def mm(p,side): return tuple(x*.001 for x in transform(p,side))

def fmt(x): return format(x*.001,".10g")
def invoke(name,op,args): return f'let {name}=capability.invoke("hypermedia.{op}",{args});'
def rows_start(): return [h.HEADER.replace("# ","// "),'requires [capability("capability.invoke")];']
def loft(name,rings,side,caps=True,flip=False,weld=False):
    r=[[transform(p,side) for p in loop] for loop in rings]
    if flip!=(side=="left"):
        r=[loop[::-1] for loop in r]
    data="["+",\n".join("["+",".join("["+",".join(fmt(x) for x in p)+"]" for p in loop)+"]" for loop in r)+"]"
    symbol=name+"_raw" if weld else name
    result=invoke(symbol,"manifold.loft",f'{{sections:{data},interpolation:"linear",caps:{str(caps).lower()}}}')
    if weld:
        result+="\n"+invoke(name,"manifold.realize_instances","{instances:{prototype:"+symbol+",points:[[0,0,0]]}}")
    return result

def assembly(rows,name,parts):
    args=',\n'.join(f'{{key:"{k}",mesh:{k},semantic_id:"{IRI}#{k.replace("_","-")}",color:{c},shading:"smooth"}}' for k,c in parts)
    rows.append(invoke(name,"manifold.sweep_assembly_profile",'{title:"Bilateral elbow and radioulnar anatomical reference",parts:['+args+']}'))
    rows.append(invoke(name+"_clean","manifold.realize_instances","{instances:{prototype:"+name+".mesh,points:[[0,0,0]]}}"))
    return name+"_clean"

BONE=[.80,.72,.55,1]
CART=[.60,.77,.74,1]
LIG=[.77,.59,.39,1]

HX=(-26,-24,-22,-20,-18,-16,-14,-12,-10,-8,-6,-4,-2,0,2,4,6,8,10,12,14,16,18,20,22,24,26)
TH=tuple(2*pi*j/52 for j in range(52))
CX=(-16,-14,-12,-10,-8,-6,-4,-2,0,2)
UA=tuple(1.74+(4.76-1.74)*j/36 for j in range(37))
# Shared native anatomical rotating interface and its companion tissue gap.
def trochlea(x):
    return 9.4+1.6*gauss(x,-13.1,4.2)+1.23*gauss(x,1.1,3.8)+1.18*gauss(x,14.7,5.6)
def hx_r(x,t):
    root=trochlea(x)
    taper=min(1.,max(.35,((26.6-abs(x))/4.)**.63))
    root*=taper
    upper=max(0.,cos(t))
    root+=upper**3*(4.6*gauss(x,-20,5.1)+3.2*gauss(x,21.2,4.2))
    return root
def wheel(x,t,r):return x,r*cos(t),r*sin(t)

def fan(rows,k,q,side,flip):
    rows.append(loft(k,[q,[center(q)]*len(q)],side,caps=False,flip=flip,weld=True))

def patch_surface(rows,prefix,rings,window,side,flip):
    i0,i1,lo,hi=window
    parts=[]
    def fan1(q,tag):
        name=prefix+tag
        fan(rows,name,q,side,flip)
        parts.append((name,BONE))
    for k,chain in enumerate((rings[:i0+1],rings[i1:])):
        if len(chain)>1:
            name=prefix+"_whole_"+str(k)
            rows.append(loft(name,chain,side,caps=False,flip=flip))
            parts.append((name,BONE))
    for i in range(i0,i1):
        ar,br=rings[i:i+2]
        j=0
        while j<len(ar):
            if lo<=j<hi:
                j=hi
                continue
            stop=min(j+14,len(ar))
            if j<lo:
                stop=min(stop,lo)
            indices=[q%len(ar) for q in range(j,stop+1)]
            fan1([ar[q] for q in indices]+[br[q] for q in indices[::-1]],f"_{i}_{j}")
            j=stop
    boundary=rings[i0][lo:hi+1]+[rings[i][hi] for i in range(i0+1,i1)]
    boundary+=rings[i1][lo:hi+1][::-1]+[rings[i][lo] for i in range(i1-1,i0,-1)]
    return parts,boundary

PROFILE_CACHE={}

def shaft(rows,prefix,seam,stations,side,flip):
    root=center(seam)
    rx=max(abs(p[0]-root[0]) for p in seam)
    rz=max(abs(p[2]-root[2]) for p in seam)
    theta=[atan2((p[2]-root[2])/rz,(p[0]-root[0])/rx) for p in seam]
    data=[seam]
    for i,(y,x,z,sx,sz) in enumerate(stations):
        f=min(1.,(i+1)/3)
        data.append([(x+sx*((1-f)*(p[0]-root[0])/rx+f*cos(t)),y,z+sz*((1-f)*(p[2]-root[2])/rz+f*sin(t))) for p,t in zip(seam,theta)])
    if prefix.startswith("ulnar_diaphysis"):
        PROFILE_CACHE[side]=data[:]
    data.append([center(data[-1])]*len(seam))
    rows.append(loft(prefix,data,side,caps=False,flip=flip,weld=True))
    return [(prefix,BONE)]

def humerus(rows,side):
    phase=tuple(t-.55 for t in TH)
    rings=[[wheel(x,t,hx_r(x,t)) for t in phase] for x in HX]
    prefix="distal_humerus_"+side
    out,window=patch_surface(rows,prefix,rings,(8,17,1,9),side,True)
    for j,loop in enumerate((rings[0][::-1],rings[-1])):
        key=prefix+"_epicondyle_"+str(j)
        fan(rows,key,loop,side,True)
        out.append((key,BONE))
    collar=[(15,0,-.9,12,8),(22,.6,-1,10.5,7.6),(30,1,-1.26,9.65,7.3),(41,1.4,-1.9,9.0,7.15),
            (52,1.9,-2,8.6,7.1),(62,2.1,-2.15,8.8,7.15),(70,2.25,-2.1,9,7.2)]
    out+=shaft(rows,"humeral_metaphysis_"+side,window,collar,side,True)
    return out

def ulna_inner(x,t):
    return trochlea(x)+2.16+.25*cos(t-.3)+.12*cos(x*.36)
def ulna_recess(x,t):
    depth=6.9+2.45*gauss(t,4.53,.28)+1.86*gauss(t,1.82,.31)
    return ulna_inner(x,t)+depth+(1.4*gauss(x,-9,4.2))
U=(-16,-14,-12,-10,-8,-6,-4,-2,0,2)
def proximal_ulna(rows,side):
    key="proximal_ulna_"+side
    rings=[[wheel(x,t,ulna_inner(x,t)) for t in UA]+[wheel(x,t,ulna_recess(x,t)) for t in UA[::-1]] for x in U]
    i=len(UA)
    out,window=patch_surface(rows,key,rings,(2,7,i+12,i+24),side,False)
    for j,r in enumerate((rings[0],rings[-1])):
        for k in range(0,len(UA)-1,6):
            stop=min(k+6,len(UA)-1)
            arc=list(range(k,stop+1))
            q=[r[j] for j in arc]+[r[-j-1] for j in reversed(arc)]
            if j==0:q=q[::-1]
            name=key+"_notch_margin_"+str(j)+"_"+str(k)
            fan(rows,name,q,side,False)
            out.append((name,BONE))
    levels=[(-25,-6,-.65,8.35,8.25),(-31,-6.5,-.7,7.75,7.45),(-42,-6.8,-.9,6.6,6.7),
       (-56,-7,-1.14,6.02,6.1),(-71,-7.5,-1.20,5.65,5.6),(-89,-7.95,-1.13,5.04,5.17),
       (-110,-8.3,-.92,4.66,4.6),(-133,-8.62,-.64,4.15,4.35),(-155,-8.88,-.06,3.96,4.12),(-178,-9.12,.29,3.76,3.9),
       (-196,-9.10,.5,3.45,3.53),(-210,-8.9,.85,3.52,3.78),(-221,-8.58,1.0,4.21,4.26),
       (-228,-8.28,1.12,5.22,5.10),(-234,-8.14,1.15,5.80,5.56),(-239,-8.0,1.20,5.84,5.61),
       (-241.1,-7.97,1.20,5.72,5.48),(-243.0,-8.21,.78,4.1,4.0),(-245.7,-8.9,-2.3,2.8,2.15),(-248.6,-9.4,-3.0,1.53,1.55)]
    out+=shaft(rows,"ulnar_diaphysis_and_head_"+side,window,levels,side,False)
    return out

RAD=[(-11.9,13.50,.0,7.30,7.22),(-13.1,13.48,.0,8.58,8.27),(-14.5,13.50,.04,9.08,8.60),(-17,13.50,.10,8.93,8.51),
     (-20,13.58,.14,8.43,8.12),(-22.6,13.68,.28,7.48,7.19),(-26,13.90,.37,6.40,6.35),(-31,14.30,.30,5.84,5.62),
     (-38,14.92,.18,6.20,5.74),(-44,15.5,.17,6.75,6.1),(-52,16.5,.27,6.15,5.25),(-65,17.8,.50,5.46,4.74),
     (-79,19.1,.8,5.35,4.65),(-96,20.2,1.30,5.36,4.71),(-112,20.7,1.60,5.48,4.70),(-130,20.9,1.87,5.55,4.73),
     (-150,20.8,1.9,5.84,4.88),(-170,20.3,1.76,6.2,5.02),(-189,19.3,1.64,6.43,5.50),(-201,18.2,1.55,6.78,5.90),
     (-214,16.85,1.31,7.55,6.45),(-223,15.5,1.18,9.15,7.32),(-230,14.2,1.16,11.65,8.46),(-235,13.6,1.22,13.75,9.27),
     (-240,13.85,1.35,15.22,9.58),(-243.9,14.08,1.20,15.1,9.15),(-247.3,15,1.20,12.8,8.38),
     (-250.6,23.0,.17,4.25,4.19),(-252.9,24.4,.02,2.17,2.37)]
def radial_profile(rec,angle):
    y,x,z,rx,rz=rec
    notch=1.56*gauss(y,-237,10)*gauss((angle-pi+pi)%(2*pi)-pi,0,.36)
    xdist=rx-notch
    shift=3.95*gauss(y,-16,22)+4.85*gauss(y,-240,39)
    return x+shift+xdist*cos(angle),y,z+rz*sin(angle)
def radial_rings():
    return [[radial_profile(r,t) for t in TH] for r in RAD]

def annular_ring(x,y,z,r_x,r_z,flared=0.):
    return [(x+(r_x+flared*.3*cos(2*t))*cos(t),y,z+(r_z+flared*.24*sin(t))*sin(t)) for t in TH]

def proximal_annular_wet():
    return [annular_ring(13.5+3.95*gauss(-11.1,-16,22),-11.1,.06,10.95,10.60,1),
            annular_ring(13.5+3.95*gauss(-13.1,-16,22),-13.1,.06,11.65,10.98,1),
            annular_ring(13.5+3.95*gauss(-17,-16,22),-17,.06,11.27,10.75,1),
            annular_ring(13.5+3.95*gauss(-20.3,-16,22),-20.3,.06,10.70,10.31,.8),
            annular_ring(13.54+3.95*gauss(-23.6,-16,22),-23.6,.07,9.71,9.15,.6),
            annular_ring(13.75+3.95*gauss(-26.7,-16,22),-26.7,.09,8.58,8.25,.4)]

def ring_wall(rows,key,wet,side,thickness):
    outer=[[add(center(q),sub(p,center(q)),1+thickness/max(sqrt(dot(sub(v,center(q)),sub(v,center(q)))) for v in q))
           for p in q] for q in wet]
    # Descending y chart. Native outer ring normal points upward;
    # the inner ring reverses traversal to preserve a real open sleeve.
    path=outer+list(reversed(wet))+[outer[0]]
    rows.append(loft(key,path,side,caps=False,flip=True))
    return [(key,LIG)]

def oval_tube(points,r0,r1,n=18):
    result=[]
    prior=None
    for i,p in enumerate(points):
        t=unit(sub(points[min(i+1,len(points)-1)],points[max(i-1,0)]))
        u=unit(cross((0,0,1),t) if prior is None else add(prior,t,-dot(prior,t)))
        prior=u
        v=cross(t,u)
        result.append([add(add(p,u,r0[i]*cos(2*pi*j/n)),v,r1[i]*sin(2*pi*j/n)) for j in range(n)])
    return result

LIGAMENTS={
 "ulnar_anterior_collateral_fan":([(-27.4,2.9,4.9),(-27.5,-3.9,7.52),(-22.3,-10.4,11.25),(-18.5,-19.8,9.48)],[1.53,1.79,2.02,2.07],[.68,.72,.65,.57]),
 "ulnar_posterior_collateral_fan":([(-27.4,2.8,-4.85),(-27.2,-3.7,-8.9),(-21.9,-9.25,-13.7),(-18.8,-15.2,-12.7)],[1.48,1.72,2.02,1.98],[.65,.65,.68,.56]),
 "radial_collateral_fan":([(27.25,1.95,3.55),(30.25,-3.0,4.20),(33.12,-8.35,3.50),(32.55,-14.3,3.42)],[1.29,1.65,1.82,1.67],[.65,.66,.65,.54]),
 "lateral_olecranon_reinforcement":([(27.2,2.4,-3.6),(29.7,-4.8,-9.52),(25.1,-14.9,-15.15),(13.2,-22.1,-15.12),(2.65,-26.6,-12.8),(.35,-31.8,-9.0)],[1.27,1.35,1.42,1.47,1.44,1.27],[.62,.64,.64,.67,.61,.59])}
def section_near(profiles,y):
    for p,q in zip(profiles,profiles[1:]):
        if p[0]>=y>=q[0]:return lerp(p,q,(y-p[0])/(q[0]-p[0]))
    raise ValueError(y)

def sheets(rows,side):
    parts=[]
    for i,(lo,hi) in enumerate(((-205,-159),(-152,-94),(-86,-51))):
        # Thin proximo-medial to disto-lateral collagen directions,
        # with regional fenestrations at the free ends of separate bands.
        rings=[]
        for j in range(14):
            y=lo+(hi-lo)*j/13; f=j/13
            ulna=profile_interp(PROFILE_CACHE[side],y)
            radius=profile_interp(radial_rings(),y)
            medial=max(p[0] for p in ulna)+.46
            lateral=min(p[0] for p in radius)-.45
            dz=1.16*sin(pi*f)+.18
            half=.57+.30*sin(pi*f)
            rings.append([(medial+(lateral-medial)*cos(t)/2+(lateral-medial)/2,y,dz+half*sin(t)) for t in TH[::2]])
        name="interosseous_membrane_"+side+str(i)
        rows.append(loft(name,rings,side,flip=False))
        parts.append((name,LIG))
    return parts

def distal_wet():
    return [annular_ring(-8.25,-225,1.13,7.33,7.18),annular_ring(-8.18,-230,1.14,7.94,7.82),
            annular_ring(-8.12,-234,1.17,8.00,7.87),annular_ring(-8.0,-238,1.18,7.98,7.79),
            annular_ring(-7.98,-241.0,1.18,7.83,7.62),annular_ring(-8.16,-243.8,1.09,7.26,7.12)]

def distal_support(rows,side):
    # A noncircumferential sigmoid notch and distinct distal fibrocartilage
    # roof. Its open medial face is resolved by the companion's local trim.
    wet=distal_wet()
    wet=wet[1:-1]
    i0,i1=42,63
    sector=[[q[j%len(q)] for j in range(i0,i1)] for q in wet]
    outside=[[add(center(row),sub(p,center(row)),1.09) for p in s] for row,s in zip(wet,sector)]
    polygons=[a+list(reversed(b)) for a,b in zip(sector,outside)]
    name="distal_radioulnar_sigmoid_capsule_"+side
    rows.append(loft(name,polygons,side,caps=False,flip=False))
    parts=[(name,LIG)]
    for e,rim in enumerate((polygons[0],polygons[-1])):
        for j in range(0,len(rim)//2-1,3):
            arc=list(range(j,min(j+3,len(rim)//2-1)+1))
            q=[rim[k] for k in arc]+[rim[-k-1] for k in reversed(arc)]
            if e==0:q=q[::-1]
            key=name+"_rim_"+str(e)+"_"+str(j)
            fan(rows,key,q,side,False)
            parts.append((key,LIG))
    roof="tfcc_articular_disc_"+side
    co=[(-7.9,-249.2,1.22,6.65,7.45),(-7.45,-250.2,1.32,7.05,7.61),(-6.78,-251.10,1.5,6.46,7.23)]
    rows.append(loft(roof,[annular_ring(x,y,z,rx,rz,.8) for x,y,z,rx,rz in co],side,flip=True))
    return [*parts,(roof,CART)]

def body(rows,side):
    out=humerus(rows,side)
    out+=proximal_ulna(rows,side)
    key="radius_"+side
    rows.append(loft(key,radial_rings(),side,flip=True))
    out.append((key,BONE))
    out+=ring_wall(rows,"funnel_annular_ligament_"+side,proximal_annular_wet(),side,2.)
    out+=distal_support(rows,side)
    out+=sheets(rows,side)
    for name,(p,q,r) in LIGAMENTS.items():
        k=name+"_"+side
        rolls=oval_tube(p,q,r,20)
        rows.append(loft(k,rolls,side,flip=True))
        out.append((k,LIG))
    return out
def loose_capsule(rows,side):
    parts=[]
    # Joint capsule follows the anterior and posterior transition between
    # the distal humeral footprint and the two margins of the ulnar notch.
    for j,(angle,x0,x1) in enumerate(((1.64,-16.6,3.15),(4.93,-16.6,2.6))):
        x=list(range(-16,3,2))
        rings=[]
        for k,v in enumerate(x):
            r=trochlea(v)+(2.90 if j==0 else 3.22)
            tc=angle+.032*sin(pi*k/(len(x)-1))
            cy=r*cos(tc);cz=r*sin(tc)
            rings.append([(v,cy+.56*cos(t)*cos(tc)-.38*sin(t)*sin(tc),
                            cz+.56*cos(t)*sin(tc)+.38*sin(t)*cos(tc)) for t in TH[::2]])
        name="humeroulnar_capsular_margin_"+side+str(j)
        rows.append(loft(name,rings,side,flip=True))
        parts.append((name,CART))
    return parts


def humeroradial_capsule(rows,side):
    parts=[]
    # Anterior/posterior fibrous transitions around the radial head.
    # The two margins leave the articulating surface and its saline
    # clearance visible along the forearm axis in the teaching chart.
    for tag,sign in (("anterior",1),("posterior",-1)):
        pts=[]
        for i in range(17):
            theta=(.76+1.72*i/16)*sign
            cy=-11.65+.87*sin(pi*i/16)
            radius=8.99+.36*cos(theta)
            x=17.57+radius*cos(theta)
            z=.08+radius*sin(theta)
            pts.append([(x+.54*cos(t)*cos(theta),cy+.51*sin(t),
                         z+.54*cos(t)*sin(theta)) for t in TH[::2]])
        key="humeroradial_"+tag+"_capsular_margin_"+side
        rows.append(loft(key,pts,side,flip=(sign>0)))
        parts.append((key,CART))
    return parts

def exact_control(rows,outputs,source,member,plane):
    key="cut_"+str(len(outputs))
    rows.append(invoke(key,"manifold.configure_interactive_cutaway","{source:"+source+",plane_abcd:"+json.dumps(plane)+"}"))
    outputs[member+".json"]=key+".descriptor"

def seal(rows,key,mesh,iri,cavity,n,pad):
    rows.append(invoke(key,"manifold.seal_sdf_brick_10d",f'{{mesh:{mesh},entity_iri:"{iri}",wall_iri:"{WALL}",lumen_iri:"{cavity}",resolution:{n},padding:{pad},narrow_band_voxels:4.0}}'))

def rig_defs():
    result=[(IRI,None,[0,0,0,0])]
    for side in SIDES:
        i=len(result)
        for key,parent,angles in (
          ("humeral-base",0,[0,0,0,0]),("humeroulnar-flexion",i,[2.45,.06,-.06,.06]),
          ("humeroradial-contact",i+1,[2.45,.06,-.06,.06]),("proximal-radioulnar-pivot",i+2,[.10,.10,-1.32,1.32]),
          ("distal-radioulnar-track",i+3,[.10,.10,-1.32,1.32]),("tfcc-ulnar-registration",i+4,[0,0,0,0])):
            result.append((IRI+"#"+key+"-"+side,parent,angles))
    result.extend(((HINGE,1,[0,0,0,0]),(RADIO,1,[0,0,0,0])))
    return result

def compile_rig(rows):
    terms=[]
    for iri,parent,angles in rig_defs():
        p="" if parent is None else f",parent:{parent}"
        terms.append(f'{{iri:"{iri}"{p},swing_twist_rad:{angles},solver_regime:0,epistemic_tier:6,confidence_q8:171}}')
    rows.append(invoke("rigged","kinetics.compile_skl2_rig","{source:sealed.asset,joints:["+",".join(terms)+"]}"))

def annular_attachment_tracks(side, surface):
    tracks=[]
    for z in (-5,5):
        y=-14.
        p,q=(-7,y,z),(9,y,z)
        boundaries=surface.hits(mm(p,side),mm(q,side))
        if len(boundaries)!=3:
            raise RuntimeError((side,z,boundaries))
        first,second=boundaries[:2]
        positions=tuple(lerp(p,q,f) for f in (first,second))
        centers=[lerp(p,q,f) for f in (first+.012,first+.035,(first+second)/2,second-.032,second-.012)]
        tracks.append((positions,centers))
    return tracks


def attachment(side):
    from physical import Surface
    rows=rows_start()
    base=Surface(ROOT/"native-f"/side/"export"/(side+".10d"))
    out=[]
    for i,(_,centers) in enumerate(annular_attachment_tracks(side,base)):
        ribs=oval_tube(centers,[.19,.29,.49,.35,.18],[.17,.24,.31,.29,.17])
        role=f"{side}_annular_ulnar_attachment_{i}"
        rows.append(loft(role,ribs,side,flip=True))
        out.append((role,LIG))
    mesh=assembly(rows,"annular_attachments",out)
    key=f"{side}-annular-ulnar-attachments"
    rows.append(invoke("native_attachments","manifold.compile_10d",f'{{mesh:{mesh},entity_iri:"{IRI}#{key}"}}'))
    return h.file_bank(rows,{key+".10d":"native_attachments"})


def build(mode):
    rows=rows_start()
    sides=(mode,) if mode in SIDES else SIDES
    parts=[]
    for side in sides:
        parts+=body(rows,side)
        parts+=loose_capsule(rows,side)
        if os.environ.get("ELBOW_HR_CAPSULE")=="1":
            parts+=humeroradial_capsule(rows,side)
    mesh=assembly(rows,"joint_envelopes",parts)
    if mode!="whole":
        rows.append(invoke("probe","manifold.compile_10d",f'{{mesh:{mesh},entity_iri:"{IRI}#{mode}-native-preview"}}'))
        return h.file_bank(rows,{mode+".10d":"probe"})
    seal(rows,"sealed",mesh,IRI,NEUTRAL,56,.004)
    compile_rig(rows)
    outputs={SLUG+".10d":"rigged.container_10d",SLUG+".sdfb":"sealed.field"}
    for name,plane in EXACT.items():
        exact_control(rows,outputs,"rigged.container_10d","controls/"+name,plane)
    for side in SIDES:
        x=transform((-7.0,0,0),side)[0]*.001
        exact_control(rows,outputs,"rigged.container_10d","controls/sagittal-"+side+"-offset-trochlear-olecranon-hinge",[1,0,0,-x])
    return h.file_bank(rows,outputs)

def definition(kind,side):
    if kind=="hinge":
        x=transform((-7.,0,0),side)[0]
        return "sagittal-"+side+"-true-trochlear-contact-recess",[1,0,0,-x*.001],HINGE
    if kind=="proximal":
        y=transform((0,-17.,0),side)[1]
        return "axial-"+side+"-annular-pivot-clearance",[0,1,0,-y*.001],RADIO
    y=transform((0,-235.8,0),side)[1]
    return "axial-"+side+"-distal-radioulnar-tfcc-clearance",[0,1,0,-y*.001],RADIO

def hinge_profile(side):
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

def ring_centerline(rings):
    return [center(a) for a in rings]

def local_hinge(rows,side):
    negative=hinge_profile(side)
    outer=[[(x,13.25*cos(t)-4,14.1*sin(t)) for t in TH] for x in (-16.65,-13,-9,-5,-1.4,2.35)]
    rows.append(loft("recess_solid_trim",outer,side,flip=True))
    # Profile loops are crescent-shaped and their ends are stitched by
    # matched quadrilateral end trims instead of a concave cap fan.
    key="actual_trochlear_and_notch_faces"
    rows.append(loft(key,negative,side,flip=True,caps=False))
    parts=[("recess_solid_trim",BONE),(key,CART)]
    for e,rim in enumerate((negative[0],negative[-1])):
        for j in range(0,len(rim)//2-1,6):
            arc=list(range(j,min(j+6,len(rim)//2-1)+1))
            quad=[rim[k] for k in arc]+[rim[-k-1] for k in reversed(arc)]
            if e==0:quad=quad[::-1]
            k="recess_trim_"+str(e)+"_"+str(j)
            fan(rows,k,quad,side,True)
            parts.append((k,CART))
    return parts

def profile_interp(rows,y):
    for a,b in zip(rows,rows[1:]):
        ay=center(a)[1];by=center(b)[1]
        if ay>=y>=by:
            return [lerp(x,z,(ay-y)/(ay-by)) for x,z in zip(a,b)]
    raise ValueError(y)

def local_pivot(rows,side):
    tissue=radial_rings()
    centers=(.001,)
    wet=proximal_annular_wet()[1:5]
    # Tight solid trim's medial edge is beyond the true sleeve; native
    # disk remains as independently oriented radial-head occupancy.
    outer=[annular_ring(13.5+3.95*gauss(y,-16,22),y,.06,14.1,13.8) for y in (-11.5,-14,-18,-23,-25.6)]
    occupying=[profile_interp(tissue,-12.6)]+tissue[1:5]+[profile_interp(tissue,-24.25)]
    rows.append(loft("capsule_regional_trim",outer,side,flip=True))
    rows.append(loft("registered_annular_wet_face",wet,side,flip=False))
    rows.append(loft("native_radial_head_occupancy",occupying,side,flip=True))
    return [("capsule_regional_trim",BONE),("registered_annular_wet_face",CART),("native_radial_head_occupancy",BONE)]

def local_distal(rows,side):
    proximal_ulna([],side)
    outer=[annular_ring(-8.16,y,1.16,11.7,10.7) for y in (-226.3,-230.9,-236,-240.7,-243.7)]
    negative=[]
    for ring in distal_wet()[1:-1]:
        origin=center(ring)
        exact=profile_interp(PROFILE_CACHE[side],origin[1])
        sector=[ring[k%len(ring)] for k in range(42,63)]
        inner=[]
        for endpoint in sector:
            d=sub(endpoint,origin)
            def cross2(a,b):
                return a[0]*b[2]-a[2]*b[0]
            hits=[]
            for a,b in zip(exact,exact[1:]+exact[:1]):
                edge=sub(b,a)
                denom=cross2(d,edge)
                if abs(denom)>1e-10:
                    u=cross2(sub(a,origin),d)/denom
                    if -1e-8<=u<=1+1e-8:
                        t=cross2(sub(a,origin),edge)/denom
                        if t>0:
                            hits.append(t)
            if not hits or min(hits)>=1:
                raise RuntimeError((origin,endpoint,hits))
            inner.append(add(origin,d,min(hits)))
        negative.append(sector+inner[::-1])
    rows.append(loft("tfcc_local_section_trim",outer,side,flip=True))
    name="sigmoid_wet_wall_and_ulnar_head_occupancy"
    rows.append(loft(name,negative,side,caps=False,flip=False))
    out=[("tfcc_local_section_trim",BONE),(name,CART)]
    for end,rim in enumerate((negative[0],negative[-1])):
        for j in range(0,len(rim)//2-1,3):
            arc=list(range(j,min(j+3,len(rim)//2-1)+1))
            cap=[rim[k] for k in arc]+[rim[-k-1] for k in reversed(arc)]
            if end==0:
                cap.reverse()
            key=f"distal_trim_{end}_{j}"
            fan(rows,key,cap,side,False)
            out.append((key,CART))
    return out

def local(kind,side):
    rows=rows_start()
    parts={"hinge":local_hinge,"proximal":local_pivot,"distal":local_distal}[kind](rows,side)
    mesh=assembly(rows,"region",parts)
    key,plane,target=definition(kind,side)
    seal(rows,"sealed",mesh,IRI+"#"+key,target,48,.0013)
    outputs={key+".10d":"sealed.asset",key+".sdfb":"sealed.field"}
    exact_control(rows,outputs,"sealed.asset","scored/"+key,plane)
    return h.file_bank(rows,outputs)

if __name__=="__main__":
    mode=sys.argv[1]
    recipe=attachment(mode.split("-")[1]) if mode.startswith("attachment-") else local(*mode.split("-")) if "-" in mode else build(mode)
    h.run_source(ROOT/os.environ.get("ELBOW_PROFILE_RUN","native-c")/mode,recipe)

