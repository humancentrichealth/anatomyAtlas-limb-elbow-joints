from pathlib import Path
p=Path("author.py")
s=p.read_text()
s=s.replace('rows.append(loft(k,[q,[center(q)]*len(q)],side,caps=False,flip=flip))','rows.append(loft(k,[q,[center(q)]*len(q)],side,caps=False,flip=flip,weld=True))')
s=s.replace('j+10,len(ar)', 'j+14,len(ar)')
s=s.replace('range(0,len(rim)//2-1,2)','range(0,len(rim)//2-1,3)').replace('min(j+2,len(rim)//2-1)','min(j+3,len(rim)//2-1)')
left=s.index('def local_hinge')
right=s.index('def profile_interp')
s=s[:left]+s[left:right].replace(',3):',',6):').replace('j+3,','j+6,')+s[right:]
p.write_text(s)
