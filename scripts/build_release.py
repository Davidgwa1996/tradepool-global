#!/usr/bin/env python3
"""Rebuild an integrity-checked source ZIP, without developer secrets or local data."""
import hashlib,json,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT.parent/(ROOT.name+'.zip')
SKIP_DIRS={'.git','.venv','node_modules','.next','__pycache__','.pytest_cache','dist'}

def include(f:Path):
    rel=f.relative_to(ROOT)
    if any(part in SKIP_DIRS for part in rel.parts):return False
    if f.name in {'.env','.env.local','.env.production','RELEASE_MANIFEST.json'}:return False
    if f.suffix in {'.db','.sqlite3','.pyc'}:return False
    return True

def build():
    files=sorted((p for p in ROOT.rglob('*') if p.is_file() and include(p)),key=str)
    entries=[{'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,
              'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]
    manifest={'project':'TradePool Investor Concept Demo','release':'0.3.0','file_count_without_manifest':len(files),
      'status':'demo_only_no_live_bank_integrations',
      'known_unverified':['npm install / tsc / Next.js build','Docker Compose runtime','Railway integration'],
      'files':entries}
    (ROOT/'RELEASE_MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=True) as archive:
        for p in files:archive.write(p,arcname=ROOT.name+'/'+p.relative_to(ROOT).as_posix())
        archive.write(ROOT/'RELEASE_MANIFEST.json',arcname=ROOT.name+'/RELEASE_MANIFEST.json')
    with zipfile.ZipFile(OUT) as archive:
        bad=archive.testzip()
        if bad:raise RuntimeError('Corrupted archive member: '+bad)
        assert len(archive.namelist())==len(files)+1
    print(f'ZIP: {OUT}\nFiles: {len(files)+1}\nBytes: {OUT.stat().st_size:,}\nSHA256: {hashlib.sha256(OUT.read_bytes()).hexdigest()}')
if __name__=='__main__':build()
