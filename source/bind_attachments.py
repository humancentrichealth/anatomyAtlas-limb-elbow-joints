from pathlib import Path
p=Path("package.py")
s=p.read_text()
s=s.replace('from itertools import product','from itertools import product\nfrom math import dist')
s=s.replace('''    evidence=dict(primary=h.pin(primary),wholeField=h.pin(field),nativeLeaf=native,nativeMesh=topo,''','''    registered_attachments={}
    surface=Surface(primary)
    if REVISION=="native-i":
        for side in a.SIDES:
            site=ROOT/REVISION/f"attachment-{side}"/"export"/f"{side}-annular-ulnar-attachments.10d"
            insert=Surface(site)
            msh=h.topology(site)
            assert msh["passClosed"] and len(msh["components"])==2 and min(c["signedVolumeMm3"] for c in msh["components"])>0
            crossings=h.proper_intersections(site)
            assert not crossings["properCrossings"]
            patches=[]
            for z in (-5,5):
                p0,p1=a.mm((-7,-14,z),side),a.mm((9,-14,z),side)
                b=surface.hits(p0,p1)
                j=insert.hits(p0,p1)
                assert len(b)>=3 and len(j)==2 and b[0]<j[0]<j[1]<b[1],(side,b,j)
                ray_length=1000*dist(p0,p1)
                patches.append(dict(routeModelM=[p0,p1],ulnarNotchSurfaceM=a.lerp(p0,p1,b[0]),
                    annularLigamentSurfaceM=a.lerp(p0,p1,b[1]),nativeAttachmentEndsM=[a.lerp(p0,p1,t) for t in j],
                    gapToUlnaMm=(j[0]-b[0])*ray_length,gapToAnnulusMm=(b[1]-j[1])*ray_length))
            registered_attachments[side]=dict(leaf=h.pin(site),nativeTopology=msh,pathPatches=patches,
                scope="Finite paired insertion-fiber witness. The recorded teaching gaps separate solid surfaces at the named insertions.")
    evidence=dict(primary=h.pin(primary),wholeField=h.pin(field),nativeLeaf=native,nativeMesh=topo,
                  registeredAnnularUlnaAttachments=registered_attachments,''')
s=s.replace('''    bindings.extend((k,RUN/k) for k in (*semantic(selected),topology.name,motion_file.name))''','''    for side, site in registered_attachments.items():
        p=Path(site["leaf"]["path"])
        bindings.append((p.name,p))
        bindings.append(("authoring/attachment-"+side+".vibe",p.parent.parent/"source.vibe"))
    bindings.extend((k,RUN/k) for k in (*semantic(selected),topology.name,motion_file.name))''')
s=s.replace('''        p=a.definition("proximal",side)[0]''','''        if REVISION=="native-i":
            link=f"{side}-annular-ulnar-attachments"
            data.append(f'<{IRI}#annular-ligament-{side}> a:hasRegisteredNativeAttachment <{IRI}#{link}> .')
            data.append(f'<{IRI}#{link}> a:memberKey "outputs/{link}.10d" .')
        p=a.definition("proximal",side)[0]''')
p.write_text(s)
