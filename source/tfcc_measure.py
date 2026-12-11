from pathlib import Path
p=Path("physical.py")
s=p.read_text()
start=s.index('def motion(leaf')
s=s[:start]+'''def tfcc_interface(surface,side):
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


''' +s[start:]
s=s.replace('humeroradialOpposingFinitePatch=humeroradial(surface,side))',
            'humeroradialOpposingFinitePatch=humeroradial(surface,side),\n                           ulnarStyloidToTfccFinitePatch=tfcc_interface(surface,side))')
p.write_text(s)
