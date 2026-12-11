from pathlib import Path
p=Path("author.py")
s=p.read_text()
insertion='''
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
        rows.append(loft(key,pts,side,flip=(sign<0)))
        parts.append((key,CART))
    return parts

'''
marker='def exact_control('
s=s.replace(marker,insertion+marker)
s=s.replace('        parts+=loose_capsule(rows,side)','        parts+=loose_capsule(rows,side)\n        if os.environ.get("ELBOW_HR_CAPSULE")=="1":\n            parts+=humeroradial_capsule(rows,side)')
p.write_text(s)
