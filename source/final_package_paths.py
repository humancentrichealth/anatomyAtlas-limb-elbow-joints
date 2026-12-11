from pathlib import Path
p=Path("package.py")
s=p.read_text().replace('RUN=ROOT/"release-final"', 'RUN=ROOT/("release-final-"+REVISION)')
s=s.replace('"medial-collateral","interosseous-membrane","ulnar-head","sigmoid-notch","tfcc")','"medial-collateral","interosseous-membrane","ulnar-head","sigmoid-notch","tfcc")\n    if REVISION=="native-i":\n        names+=("humeroradial-anterior-capsular-margin","humeroradial-posterior-capsular-margin")')
p.write_text(s)
