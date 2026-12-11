from pathlib import Path
p=Path("author.py")
s=p.read_text()
i=s.index('def build(mode):')
s=s[:i]+'''def annular_attachment_tracks(side, surface):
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


''' +s[i:]
s=s.replace('recipe=local(*mode.split("-")) if "-" in mode else build(mode)','recipe=attachment(mode.split("-")[1]) if mode.startswith("attachment-") else local(*mode.split("-")) if "-" in mode else build(mode)')
p.write_text(s)
