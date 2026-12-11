# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Reopen, validate and bind the bilateral native elbow production artifacts."""
from itertools import product
from math import dist
from pathlib import Path
import json
import sys

import author as a
import native_helpers as h
from cap_geometry import cap_centroid_filter
from signed_fields import field_check
from physical import Surface, registration, motion

ROOT=a.ROOT
DISPATCH=Path("C:/github/anatomy/working/medical-atlas/production-wave-79-dispatch")
sys.path.insert(0,str(DISPATCH))
from release_sections import examine
from release_native import native_leaf

REVISION=sys.argv[1] if len(sys.argv)>1 else "native-f"
RUN=ROOT/"release-final-native-i-laterality"
OUT=RUN/"export"
PRIMARY=ROOT/REVISION/"whole"/"export"
SLUG,IRI=a.SLUG,a.IRI
BUNDLE=RUN/(SLUG+".hmc")
SCOPE="Independent right and left adult elbow through distal forearm charts. Native paired distal humeri, trochlear notches, capitella and radial heads, collateral and annular tissue, radial/ulnar shafts and interosseous bands, distal sigmoid interval and TFCC. Registered local cuts distinguish the humeroulnar recess, proximal annular clearance and distal radioulnar compartment."
OPEN="Synthetic adult female reference charts. Both sides have independent native coordinates and outward winding. Native sections show finite local cartilage and ligament geometry. Regional crop closures bound the section study. Proximal radioulnar clearance borders the elbow complex while the distal articulation is isolated by the interosseous span. Motion measures the stated rigid geometry and sampled small rotations only. Clinically calibrated kinetics, patient dimensions and contact forces are unmeasured. Clinical release is held for qualified review."
REFERENCES=("https://pubmed.ncbi.nlm.nih.gov/22971623/","https://pubmed.ncbi.nlm.nih.gov/16321461/",
            "https://pubmed.ncbi.nlm.nih.gov/34109063/","https://pubmed.ncbi.nlm.nih.gov/32800375/",
            "https://pubmed.ncbi.nlm.nih.gov/28951101/")
KINDS=("hinge","proximal","distal")


def read(path):
    return json.loads(h.fs(path).read_text(encoding="utf-8-sig"))


def sparql(vault,query):
    result=h.native(RUN,["sparql","--vault",vault,"--query",query,"--format","json","--limit",1000])
    return json.loads(result.stdout)["bindings"]


def semantic(selected):
    template=h.prefixes()
    data=[
        f'<{IRI}> a a:BilateralElbowEngineeringReference .',
        f'<{IRI}> rdfs:label "Adult bilateral elbow and radioulnar reference" .',
        f'<{IRI}> dct:creator "Timothy Charles Holborn" .',
        f'<{IRI}> dct:rights {h.quote(h.RIGHTS)} .',
        f'<{IRI}> dct:license <{h.LICENSE_IRI}> .',
        f'<{IRI}> a:engineeringScope {h.quote(SCOPE)} .',
        f'<{IRI}> a:openScope {h.quote(OPEN)} .',
        f'<{IRI}> a:clinicalRelease "held-pending-qualified-review" .',
        f'<{IRI}> a:memberKey "outputs/{SLUG}.10d" .',
        f'<{IRI}> a:hasNamedLumen <{a.HINGE}> .',
        f'<{IRI}> a:hasNamedLumen <{a.RADIO}> .',
    ]
    data.extend(f'<{IRI}> dct:source <{url}> .' for url in REFERENCES)
    names=("humeral-trochlea","humeral-capitellum","ulnar-trochlear-notch","olecranon","coronoid",
           "radial-head","annular-ligament","ulnar-radial-notch","lateral-collateral",
           "medial-collateral","interosseous-membrane","ulnar-head","sigmoid-notch","tfcc")
    if REVISION=="native-i":
        names+=("humeroradial-anterior-capsular-margin","humeroradial-posterior-capsular-margin")
    vocab={
        "elbow-right":(h.VAULT_FMA,"http://purl.org/sig/ont/fma/fma35294","right elbow joint"),
        "elbow-left":(h.VAULT_FMA,"http://purl.org/sig/ont/fma/fma35295","left elbow joint"),
        "humeroulnar-right":(h.VAULT_FMA,"http://purl.org/sig/ont/fma/fma38856","right humeroulnar joint"),
        "humeroulnar-left":(h.VAULT_FMA,"http://purl.org/sig/ont/fma/fma38857","left humeroulnar joint"),
        "annular-ligament":(h.VAULT_UBERON,"http://purl.obolibrary.org/obo/UBERON_0007657","ligament"),
    }
    for side in a.SIDES:
        strip=IRI+"#"+side+"-forearm-and-elbow"
        data.extend((f'<{IRI}> a:hasSide <{strip}> .',f'<{strip}> a:laterality "{side}" .'))
        data.extend(f'<{strip}> a:hasPart <{IRI}#{part}-{side}> .' for part in names)
        for left,right in (("humeral-trochlea","ulnar-trochlear-notch"),("humeral-capitellum","radial-head"),
                           ("radial-head","annular-ligament"),("annular-ligament","ulnar-radial-notch"),
                           ("ulnar-head","sigmoid-notch"),("tfcc","ulnar-head")):
            data.append(f'<{IRI}#{left}-{side}> a:registeredAdjacency <{IRI}#{right}-{side}> .')
        data.extend((f'<{strip}> skos:closeMatch <{vocab["elbow-"+side][1]}> .',
                     f'<{IRI}#ulnar-trochlear-notch-{side}> a:belongsToAnatomicalJoint <{vocab["humeroulnar-"+side][1]}> .',
                     f'<{IRI}#annular-ligament-{side}> skos:closeMatch <{vocab["annular-ligament"][1]}> .'))
        for kind in KINDS:
            row=selected[kind,side]
            name,_,target=a.definition(kind,side)
            local=IRI+"#"+name
            data.extend((f'<{strip}> a:hasNativeCarrier <{local}> .',
                         f'<{local}> a:memberKey "outputs/{name}.10d" .',
                         f'<{local}> a:representsPairedLumen <{target}> .',
                         f'<{local}> a:physicalCompartment "{kind}" .',
                         f'<{local}> a:sourceSha256 "{row["leaf"]["sha256"]}" .'))
        if REVISION=="native-i":
            link=f"{side}-annular-ulnar-attachments"
            data.append(f'<{IRI}#annular-ligament-{side}> a:hasRegisteredNativeAttachment <{IRI}#{link}> .')
            data.append(f'<{IRI}#{link}> a:memberKey "outputs/{link}.10d" .')
        p=a.definition("proximal",side)[0]
        d=a.definition("distal",side)[0]
        data.append(f'<{IRI}#{p}> a:separatedFrom <{IRI}#{d}> .')
    for statement in data:
        anchors=statement.split("<"+IRI+"#")[1:]
        names=[part.split(">",1)[0] for part in anchors]
        sides=set()
        for name in names:
            for side in a.SIDES:
                if name.startswith(side+"-") or name.endswith("-"+side) or ("-"+side+"-") in name:
                    sides.add(side)
        assert len(sides)<=1,(statement,sides)
    h.write_text(RUN/"element.n3",template+"\n".join(data)+"\n")
    h.write_text(RUN/"element.shacl.ttl",template+'''a:ElbowShape a sh:NodeShape ; sh:targetClass a:BilateralElbowEngineeringReference ;
  sh:property a:ElbowLicense, a:ElbowSides, a:ElbowNamedTargets .
a:ElbowLicense a sh:PropertyShape ; sh:path dct:license ; sh:minCount 1 ; sh:maxCount 1 ; sh:nodeKind sh:IRI .
a:ElbowSides a sh:PropertyShape ; sh:path a:hasSide ; sh:minCount 2 ; sh:maxCount 2 ; sh:nodeKind sh:IRI .
a:ElbowNamedTargets a sh:PropertyShape ; sh:path a:hasNamedLumen ; sh:minCount 2 ; sh:maxCount 2 ; sh:nodeKind sh:IRI .
''')
    h.write_text(RUN/"element.shex",h.HEADER+f'''PREFIX a: <{h.NS}>
PREFIX dct: <http://purl.org/dc/terms/>
START = @<BilateralElbow>
<BilateralElbow> {{ a:hasSide IRI {{2}} ; a:hasNamedLumen IRI {{2}} ; dct:license IRI }}
''')
    h.write_text(RUN/"element.rules.n3",template+'''@forAll <#side>, <#carrier>, <#target>.
{ <#side> a:hasNativeCarrier <#carrier> . <#carrier> a:representsPairedLumen <#target> . }
=> { <#side> a:hasRegisteredLuminalPart <#target> . } .
''')
    h.write_text(RUN/"manifest.q42.yaml",h.HEADER+f'''schema: yaml-ld-q42/v2
asset_id: {IRI}
copyright: "{h.RIGHTS}"
license: "{h.LICENSE}"
license_iri: "{h.LICENSE_IRI}"
species: Homo sapiens
geometry_unit: m
strata:
  L0: "Bilateral signed tissue and separately registered native joint surfaces"
  L1: "Right and left SKL2 joint trees and anatomical axes"
  L2: "No assayed contact forces or ligament strain"
  L3: "Molecular composition unmeasured"
  L4: "Connective tissue microstructure unmodeled"
  L5: "Ecology outside scope"
  L6: L6QuantumPhysics
''')
    graph={}
    for label,(vault,term,expected) in vocab.items():
        result=sparql(vault,f'SELECT ?label WHERE {{ <{term}> <http://www.w3.org/2000/01/rdf-schema#label> ?label . }}')
        assert any(expected in str(q).lower() for q in result),(label,result)
        graph[label]=dict(vault=h.pin(vault),term=term,nativeLabels=result)
    for name in ("element",SLUG):
        output=RUN/(name+".q42")
        if not output.is_file():
            h.native(RUN,["compile","--source",RUN/"element.n3","--out",output,"--format","n3"],RUN/(name+"-compile.log"))
        native=sparql(output,f'SELECT ?target WHERE {{ <{IRI}> <{h.NS}hasNamedLumen> ?target . }}')
        assert {r["?target"] for r in native}=={a.HINGE,a.RADIO},native
        scopes=sparql(output,f'SELECT ?side ?local ?kind WHERE {{ <{IRI}> <{h.NS}hasSide> ?side . ?side <{h.NS}hasNativeCarrier> ?local . ?local <{h.NS}physicalCompartment> ?kind . }}')
        assert len(scopes)==6
        rights=sparql(output,f'SELECT ?license ?rights WHERE {{ <{IRI}> <http://purl.org/dc/terms/license> ?license . <{IRI}> <http://purl.org/dc/terms/rights> ?rights . }}')
        assert len(rights)==1 and rights[0]["?license"]==h.LICENSE_IRI
        bindings=[]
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
                         auditedLaterality=bindings,rights=rights)
    h.write_json(RUN/"semantic-parity.json",graph,overwrite=True)
    return ("element.n3","element.shacl.ttl","element.rules.n3","element.shex","manifest.q42.yaml","element.q42",SLUG+".q42")


def folder(kind,side):
    root=ROOT/("native-e" if kind=="proximal" else "native-g")
    return root/f"{kind}-{side}"/"export"


def measured(primary):
    whole=Surface(primary)
    selected={}
    tracks={}
    for kind,side in product(KINDS,a.SIDES):
        area=folder(kind,side)
        key,plane,target=a.definition(kind,side)
        leaf=area/(key+".10d")
        field=leaf.with_suffix(".sdfb")
        [raw]=examine(area.parent/"source-leaf.hmc")
        assert raw["sourceSha256"]==h.sha(leaf)
        assert raw["wallTriangles"]>=200 and raw["lumenTriangles"]>=350,raw
        assert {x["iri"] for x in raw["picks"] if x["surface_region"]==2}=={target}
        measured_flow=registration(whole,Surface(leaf),kind,side)
        tracks[kind,side]=measured_flow
        assert measured_flow["polylineCollisionTests"]>=3, (kind,side,measured_flow)
        occupancy=field_check(field,measured_flow["freeSeedM"])
        assert occupancy["positiveAtAnchor"] and not occupancy["exteriorReach"], (kind,side,occupancy)
        count,genuine=cap_centroid_filter(field,leaf,plane)
        assert count==raw["lumenTriangles"] and genuine>=350,(kind,side,count,genuine,raw)
        replayed_walls,genuine_walls=cap_centroid_filter(field,leaf,plane,polarity=-1)
        assert genuine_walls>=200 and genuine_walls<=raw["wallTriangles"],(kind,side,replayed_walls,genuine_walls,raw["wallTriangles"])
        contour=h.cut_contours(Surface(leaf).triangles,plane)
        assert not contour["openVertices"]
        selected[kind,side]=dict(plane=plane,target=target,descriptor=raw,leaf=h.pin(leaf),field=h.pin(field),
                                  nativePhysicalContours=contour,physicalPath=measured_flow,signedOccupancy=occupancy,
                                  genuineLumenTriangles=genuine,excludedBoundaryTriangles=count-genuine,
                                  rawReplayedTissueTriangles=replayed_walls,genuineTissueCentroids=genuine_walls)
        print("verified",kind,side,genuine,count,len(measured_flow["clearPathM"]),flush=True)
    return selected,tracks


def history():
    inventory=DISPATCH.parent/"production-wave-78"/"active-release.json"
    row=next(x for x in read(inventory)["jobs"] if x["job"]==a.JOB)
    claims={k:h.pin(Path("C:/github/anatomy")/v["path"],v["sha256"]) for k,v in row["files"].items()}
    return dict(inventory=h.pin(inventory),assetId=row["assetId"],files=claims,scope=row["scope"],openScope=row["openScope"])


def packet():
    RUN.mkdir(exist_ok=True)
    primary=PRIMARY/(SLUG+".10d")
    field=primary.with_suffix(".sdfb")
    native=native_leaf(primary)
    lexical=h.section_bytes(primary,8).lower()
    assert all(term not in lexical for term in (b"fma35294",b"fma35295",b"fma38856",b"fma38857"))
    assert h.sha(primary)=="99a6aa4cc17e1911b18bf3e19d08a7bab45ffb4526716bad4e05b08c3b973bd5"
    topo=h.topology(primary)
    assert native["triangles"]>=6000 and native["innerSdfbSha256"]==h.sha(field)
    assert topo["passClosed"],topo
    intersects=h.proper_intersections(primary)
    assert not intersects["properCrossings"],intersects
    selected,tracks=measured(primary)
    inherited=history()
    topology=RUN/"topology-and-openings.json"
    registered_attachments={}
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
                  registeredAnnularUlnaAttachments=registered_attachments,
                  nativeIntersections=intersects,historicalRightRegional=inherited,
                  registeredScoring={f"{k}-{side}":v for (k,side),v in selected.items()})
    h.write_json(topology,evidence,overwrite=True)
    motion_file=RUN/"articulation-and-physical-clearance.json"
    h.write_json(motion_file,motion(primary,tracks),overwrite=True)
    bindings=[]
    for src in [PRIMARY]+[folder(k,s) for k,s in product(KINDS,a.SIDES)]:
        for ext in ("*.10d","*.sdfb","controls/*.json","scored/*.json"):
            bindings.extend((p.relative_to(src).as_posix(),p) for p in sorted(src.glob(ext)))
        bindings.append(("authoring/"+src.parent.name+".vibe",src.parent/"source.vibe"))
    for side, site in registered_attachments.items():
        p=Path(site["leaf"]["path"])
        bindings.append((p.name,p))
        bindings.append(("authoring/attachment-"+side+".vibe",p.parent.parent/"source.vibe"))
    bindings.extend((k,RUN/k) for k in (*semantic(selected),topology.name,motion_file.name))
    assert len({k for k,p in bindings})==len(bindings)
    inputs=[]
    refs=[]
    for i,(key,path) in enumerate(bindings):
        handle=f"native-{i}"
        kind=path.suffix[1:]
        inputs.extend(("--input",handle,kind,path))
        refs.append(f'{{key:"{key}",kind:"{kind}",input:"{handle}"}}')
    repack=RUN/"repack.vibe"
    h.write_text(repack,h.HEADER.replace("# ","// ")+"let mut asset={files:[\n"+",\n".join(refs)+"]};\n")
    if not BUNDLE.is_file():
        h.native(RUN,["produce","--profile","files","--quality-profile","production16","--source",repack,
                      "--out",BUNDLE,"--export-dir",OUT,*inputs],RUN/"produce.log")
    members=h.verify_hmc_members(BUNDLE,OUT,[key for key,_ in bindings])
    h.write_json(RUN/"hmc-member-sha256.json",dict(bundle=h.pin(BUNDLE),members=members),overwrite=True)
    strict=h.reopen_overlay(RUN,BUNDLE)
    leaf=OUT/(SLUG+".10d")
    preview=h.preview_overlay(RUN,BUNDLE,leaf)
    h.verify_overlay(RUN)
    assert read(RUN/"verify-outputs.log")["overall_technical_status"]=="pass"
    val=h.validate_overlay(RUN,leaf,evidence)
    review=[topology,motion_file,*[RUN/k for k in ("semantic-parity.json","hmc-member-sha256.json",
        "native-model-validation-receipt.json","verify-outputs.log","strict-reopen.log","model-parameter-ledger.json")]]
    views={k:h.pin(preview/(v+"-view-assumed.png")) for k,v in (("front","front"),("side","side"),("threeQuarter","three-quarter"))}
    files=dict(leaf=leaf,field=leaf.with_suffix(".sdfb"),bundle=BUNDLE,elementVault=OUT/"element.q42",structureVault=OUT/(SLUG+".q42"))
    dossier={}
    for target,kinds in ((a.HINGE,("hinge",)),(a.RADIO,("proximal","distal"))):
        entries=[]
        aids=[h.pin(topology),h.pin(motion_file)]
        for kind,side in product(kinds,("right","left")):
            row=selected[kind,side]
            d=row["descriptor"]
            key=a.definition(kind,side)[0]
            aids.extend(h.pin(p) for p in (OUT/d["member"].removeprefix("outputs/"),OUT/(key+".10d"),OUT/(key+".sdfb")))
            entries.append(dict(side=side,compartment=kind,member=d["member"],sourceSha256=d["sourceSha256"],
                               genuineLumenTriangles=row["genuineLumenTriangles"],offTargetComponents=0,
                               excludedBoundaryTriangles=row["excludedBoundaryTriangles"],boundaryComparison=h.pin(topology)))
        dossier[target]={**entries[0],"counterparts":entries[1:],"mode":"enclosed","artifacts":aids,
                         "physicalScope":"Each same-frame native cut credits the corresponding compartment only. The distal and proximal regions remain separate along the interosseous forearm."}
    planes={name:dict(member="outputs/controls/"+name+".json",reason="The whole native bilateral chart retains the named anatomical control.") for name in a.EXACT}
    planes["sagittal-trochlear-olecranon-hinge"]=dict(member="outputs/controls/sagittal-right-offset-trochlear-olecranon-hinge.json",
         reason="The true regional sagittal plane is at right X=85.4 mm through the hinge and olecranon. Global X=0 and the separately registered left sagittal are retained.")
    selection=ROOT/"selection.json"
    row=dict(job=a.JOB,assetId=IRI,producer=a.PRODUCER,scope=SCOPE,openScope=OPEN,mode="repaired",
             packageRoot=ROOT.as_posix(),files={k:h.pin(p) for k,p in files.items()},
             threeViews=views,strictHmc=h.pin(strict),reviewEvidence=[h.pin(p) for p in review])
    h.write_json(selection,dict(rows=[row]),overwrite=True)
    paths=[selection,BUNDLE,strict,repack,preview/"review-receipt.json",*review,
           *[Path(x["path"]) for x in views.values()],*[OUT/key for key,_ in bindings],
           *[ROOT/k for k in ("author.py","native_helpers.py","signed_fields.py","physical.py","package-laterality.py","cap_geometry.py")],
           Path(inherited["inventory"]["path"]),*[Path(x["path"]) for x in inherited["files"].values()],DISPATCH/"wave-roster.json"]
    h.write_json(ROOT/"producer-handoff.json",dict(job=a.JOB,jobIds=[a.JOB],assetId=IRI,wave=79,
         producer=a.PRODUCER,status="engineering-candidate",scope=SCOPE,openScope=[OPEN],packageRoot=ROOT.as_posix(),
         technicalStatus="pass",modelValidationStatus=val["status"],reopenMatch=True,primarySha256=h.sha(leaf),
         targetReviews=dossier,planeReviews=planes,artifacts=[h.pin(p) for p in dict.fromkeys(paths)]),overwrite=True)


if __name__=="__main__":
    packet()

