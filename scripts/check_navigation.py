#!/usr/bin/env python3
"""Validate statically declared internal routes against Next.js App Router files.

This is a static smoke test, not a browser navigation test.
"""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
app=ROOT/'frontend/src/app'
source=ROOT/'frontend/src'
missing=[];count=0
for file in source.rglob('*.tsx'):
    for route in re.findall(r'href\s*=\s*[\'\"](/[^\'\"?#]*)',file.read_text()):
        route=route.rstrip('/')
        if route in ('','/') or route.startswith('/api/') or (app/route.lstrip('/')/'page.tsx').exists():
            count+=1
        else:missing.append((str(file.relative_to(ROOT)),route))
print('Verified',count,'static local links; unresolved:',len(missing))
for path,route in missing:print('ERROR',path,'->',route)
raise SystemExit(1 if missing else 0)
