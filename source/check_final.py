from package import *
from named_planes import named_planes
from target_review import check_targets
from time import sleep
deadline=80
while deadline and read(ROOT/"selection.json")["rows"][0]["files"]["leaf"]["sha256"]!="99a6aa4cc17e1911b18bf3e19d08a7bab45ffb4526716bad4e05b08c3b973bd5":
    sleep(2)
    deadline-=2
assert deadline
selection=ROOT/"selection.json"
handoff=ROOT/"producer-handoff.json"
row=read(selection)["rows"][0]
note=read(handoff)
p=next(x for x in read(DISPATCH/"wave-roster.json")["rows"] if x["job"]==a.JOB)
claims={str(Path(x["path"]).resolve()):x["sha256"] for x in note["artifacts"]}
for key,sha in claims.items():
    assert h.sha(Path(key))==sha,key
assert claims[str(selection.resolve())]==h.sha(selection)
bundle=Path(row["files"]["bundle"]["path"])
descriptors=examine(bundle)
r=check_targets(p,note,descriptors,claims,350,bundle,row["files"],{a.JOB:note})
planes=named_planes(p,descriptors,note)
print("candidate checks",len(claims),len(r),len(planes),flush=True)
print("selection",h.sha(selection),"handoff",h.sha(handoff),"canonical",h.sha(bundle),flush=True)

