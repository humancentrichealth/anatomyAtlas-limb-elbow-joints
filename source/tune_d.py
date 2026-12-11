from pathlib import Path
p=Path("author.py")
s=p.read_text()
s=s.replace("(-25.9,2.9,4.9),(-26.0,-3.9,7.52)","(-27.4,2.9,4.9),(-27.5,-3.9,7.52)").replace("(-25.9,2.8,-4.85),(-25.8,-3.7,-8.9)","(-27.4,2.8,-4.85),(-27.2,-3.7,-8.9)").replace("(26.4,1.95,3.55),(29.5,-3.0,4.20),(31.70,-8.35,3.50),(31.31,-14.3,2.85)","(27.25,1.95,3.55),(30.25,-3.0,4.20),(33.12,-8.35,3.50),(32.55,-14.3,3.42)").replace("(26.3,2.4,-3.6),(29.4,-4.8,-9.52)","(27.2,2.4,-3.6),(29.7,-4.8,-9.52)")
s=s.replace('if e==1:q=q[::-1]', 'if e==0:q=q[::-1]')
start=s.index('def local_distal(')
stop=s.index('\ndef local(',start)
s=s[:start]+'''def local_distal(rows,side):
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
    rows.append(loft(name,negative,side,caps=False,flip=True))
    out=[("tfcc_local_section_trim",BONE),(name,CART)]
    for end,rim in enumerate((negative[0],negative[-1])):
        for j in range(0,len(rim)//2-1,6):
            arc=list(range(j,min(j+6,len(rim)//2-1)+1))
            cap=[rim[k] for k in arc]+[rim[-k-1] for k in reversed(arc)]
            if end==0:
                cap.reverse()
            key=f"distal_trim_{end}_{j}"
            fan(rows,key,cap,side,True)
            out.append((key,CART))
    return out
''' +s[stop:]
p.write_text(s)
