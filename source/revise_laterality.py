from pathlib import Path
p=Path("package.py")
s=p.read_text()
s=s.replace('RUN=ROOT/("release-final-"+REVISION)','RUN=ROOT/"release-final-native-i-laterality"')
s=s.replace('''        "elbow":(h.VAULT_FMA,"http://purl.org/sig/ont/fma/fma35294","elbow"),
        "humeroulnar":(h.VAULT_FMA,"http://purl.org/sig/ont/fma/fma38856","humeroulnar"),''','''        "elbow-right":(h.VAULT_FMA,"http://purl.org/sig/ont/fma/fma35294","right elbow joint"),
        "elbow-left":(h.VAULT_FMA,"http://purl.org/sig/ont/fma/fma35295","left elbow joint"),
        "humeroulnar-right":(h.VAULT_FMA,"http://purl.org/sig/ont/fma/fma38856","right humeroulnar joint"),
        "humeroulnar-left":(h.VAULT_FMA,"http://purl.org/sig/ont/fma/fma38857","left humeroulnar joint"),''')
s=s.replace('vocab["elbow"][1]', 'vocab["elbow-"+side][1]').replace('vocab["humeroulnar"][1]', 'vocab["humeroulnar-"+side][1]')
s=s.replace('''    h.write_text(RUN/"element.n3",template+"\\n".join(data)+"\\n")''','''    for statement in data:
        anchors=statement.split("<"+IRI+"#")[1:]
        names=[part.split(">",1)[0] for part in anchors]
        sides=set()
        for name in names:
            for side in a.SIDES:
                if name.startswith(side+"-") or name.endswith("-"+side) or ("-"+side+"-") in name:
                    sides.add(side)
        assert len(sides)<=1,(statement,sides)
    h.write_text(RUN/"element.n3",template+"\\n".join(data)+"\\n")''')
s=s.replace('''        graph[name]=dict(vault=h.pin(output),nativeNamedTargets=native,nativeRegionalScopes=scopes,rights=rights)''','''        bindings=[]
        for role,property_iri,fragment in (
                ("elbow","http://www.w3.org/2004/02/skos/core#closeMatch","{side}-forearm-and-elbow"),
                ("humeroulnar",h.NS+"belongsToAnatomicalJoint","ulnar-trochlear-notch-{side}"),
                ("annular-ligament","http://www.w3.org/2004/02/skos/core#closeMatch","annular-ligament-{side}")):
            for side in a.SIDES:
                term_key=role if role=="annular-ligament" else role+"-"+side
                subject=IRI+"#"+fragment.format(side=side)
                matches=sparql(output,f'SELECT ?target WHERE {{ <{subject}> <{property_iri}> ?target . }}')
                assert {r["?target"] for r in matches}=={vocab[term_key][1]},(name,role,side,matches)
                bindings.append(dict(side=side,subject=subject,predicate=property_iri,term=matches[0]["?target"]))
        graph[name]=dict(vault=h.pin(output),nativeNamedTargets=native,nativeRegionalScopes=scopes,
                         auditedLaterality=bindings,rights=rights)''')
s=s.replace('''    native=native_leaf(primary)''','''    native=native_leaf(primary)
    lexical=h.section_bytes(primary,8).lower()
    assert all(term not in lexical for term in (b"fma35294",b"fma35295",b"fma38856",b"fma38857"))
    assert h.sha(primary)=="99a6aa4cc17e1911b18bf3e19d08a7bab45ffb4526716bad4e05b08c3b973bd5"''')
s=s.replace('"physical.py","package.py","cap_geometry.py"', '"physical.py","package-laterality.py","cap_geometry.py"')
Path("package-laterality.py").write_text(s,encoding="utf-8")
