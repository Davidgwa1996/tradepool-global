#!/usr/bin/env python3
"""Non-destructive checks; --fix-safe only attempts formatting, never banking logic."""
from pathlib import Path
import argparse,sys,subprocess,shutil,os
root=Path(__file__).resolve().parents[1]
def run(args,cwd):
    print('RUN:',' '.join(args))
    p=subprocess.run(args,cwd=cwd,check=False)
    print('PASS' if p.returncode==0 else 'FAIL')
    return p.returncode==0
p=argparse.ArgumentParser();p.add_argument('--full',action='store_true');p.add_argument('--fix-safe',action='store_true');flags=p.parse_args()
needed=['README.md','compose.yaml','frontend/src/app/signup/page.tsx','frontend/src/app/pools/new/page.tsx','frontend/src/app/how-it-works/video/page.tsx','backend/app/marketplace.py','backend/alembic/versions/cb20261010_marketplace_accounts.py']
missing=[x for x in needed if not (root/x).exists()]
if missing:print('MISSING:',missing);sys.exit(1)
checks=[run([sys.executable,'-m','compileall','-q','app'],root/'backend'),run([sys.executable,'-m','pytest','-q','tests'],root/'backend'),run([sys.executable,'scripts/check_navigation.py'],root)]
if shutil.which('docker'):checks.append(run(['docker','compose','config','--quiet'],root))
if (root/'frontend/node_modules').exists():
 checks.append(run(['npm','run','typecheck'],root/'frontend'))
 if flags.full:checks.append(run(['npm','run','build'],root/'frontend'))
else:print('UNVERIFIED: Node packages absent; run npm install in frontend and repeat.')
if flags.fix_safe:
 if shutil.which('ruff'):checks.append(run(['ruff','format','backend/app','backend/tests'],root))
 print('Formatting does not fix business logic or security bugs.')
sys.exit(0 if all(checks) else 1)
