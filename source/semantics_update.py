from pathlib import Path
p=Path("package.py")
s=p.read_text()
s=s.replace('    for side in a.SIDES:\n        strip=', '''    vocab={
        "elbow":(h.VAULT_FMA,"http://purl.org/sig/ont/fma/fma35294","elbow"),
        "humeroulnar":(h.VAULT_FMA,"http://purl.org/sig/ont/fma/fma38856","humeroulnar"),
        "annular-ligament":(h.VAULT_UBERON,"http://purl.obolibrary.org/obo/UBERON_0007657","ligament"),
    }
    for side in a.SIDES:
        strip=''')
s=s.replace('        for kind in KINDS:\n            row=selected','''        data.extend((f'<{strip}> skos:closeMatch <{vocab["elbow"][1]}> .',
                     f'<{IRI}#ulnar-trochlear-notch-{side}> a:belongsToAnatomicalJoint <{vocab["humeroulnar"][1]}> .',
                     f'<{IRI}#annular-ligament-{side}> skos:closeMatch <{vocab["annular-ligament"][1]}> .'))
        for kind in KINDS:
            row=selected''')
s=s.replace('    graph={}\n    for name', '''    graph={}
    for label,(vault,term,expected) in vocab.items():
        result=sparql(vault,f'SELECT ?label WHERE {{ <{term}> <http://www.w3.org/2000/01/rdf-schema#label> ?label . }}')
        assert any(expected in str(q).lower() for q in result),(label,result)
        graph[label]=dict(vault=h.pin(vault),term=term,nativeLabels=result)
    for name''')
p.write_text(s)
