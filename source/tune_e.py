from pathlib import Path
p=Path("author.py")
s=p.read_text()
s=s.replace('rows.append(loft(k,[q,[center(q)]*len(q)],side,caps=False,flip=flip,weld=True))','rows.append(loft(k,[q,[center(q)]*len(q)],side,caps=False,flip=flip))')
s=s.replace('range(0,len(rim)//2-1,6)','range(0,len(rim)//2-1,2)').replace('min(j+6,len(rim)//2-1)','min(j+2,len(rim)//2-1)')
p.write_text(s)
