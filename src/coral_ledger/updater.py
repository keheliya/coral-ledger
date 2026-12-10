#!/usr/bin/env python3
"""Coral Ledger: offline, locked and transactional save dashboard refresh."""
import argparse, datetime, fcntl, hashlib, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
from .save_reader import analyze
from .pipeline import ROOT, OUTPUTS, BUILDERS, read_inputs, stage_inputs

DEFAULT_WORLD=Path.home()/'.local/share/Steam/steamapps/compatdata/1158160/pfx/drive_c/users/steamuser/AppData/Local/ProjectCoral/Saved/SaveGames/World_0'

def digest(data):return hashlib.sha256(data).hexdigest()
def read_stable(path):
 before=path.stat();data=path.read_bytes();after=path.stat()
 if (before.st_ino,before.st_size,before.st_mtime_ns)!=(after.st_ino,after.st_size,after.st_mtime_ns) or len(data)!=after.st_size:raise ValueError('Save changed during read; retry on next run')
 return data,after

def choose_save(world):
 candidates=[p for p in world.glob('*.sav') if p.name.startswith('ManualSave') or p.name in ('EndOfDayAutoSave.sav','MidDayAutoSave.sav')]
 if not candidates:raise FileNotFoundError(f'No gameplay saves in {world}')
 return max(candidates,key=lambda p:(p.stat().st_mtime_ns,p.name))

def refresh(args):
 output=args.output.resolve();output.mkdir(parents=True,exist_ok=True)
 with (output/'.update.lock').open('a') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:
   print('SKIP: another update is running');return 0
  save=args.save.resolve() if args.save else choose_save(args.save_dir).resolve()
  source,stat=read_stable(save)
  inputs=read_inputs()
  refs={name:digest(content) for name,content in inputs.items()}
  signature=digest(json.dumps(refs,sort_keys=True).encode())
  fingerprint=digest(source)
  state_path=output/'update-state.json'
  state=json.loads(state_path.read_text()) if state_path.exists() else {}
  intact=all((output/name).is_file() and digest((output/name).read_bytes())==state.get('outputs',{}).get(name) for name in OUTPUTS)
  if not args.force and state.get('saveSha256')==fingerprint and state.get('inputSha256')==signature and intact:
   print(f'UNCHANGED: {save.name} {fingerprint[:12]}');return 0
  generations=output/'.generations';generations.mkdir(exist_ok=True)
  with tempfile.TemporaryDirectory(prefix='.build-',dir=output) as temp:
   stage=Path(temp)
   stage_inputs(stage, inputs)
   for name,value in analyze(source,save,stat.st_mtime,stage).items():(stage/name).write_text(json.dumps(value,indent=2))
   for builder in BUILDERS:
    result=subprocess.run([sys.executable,str(stage/builder)],cwd=stage,capture_output=True,text=True,timeout=120)
    if result.returncode:raise RuntimeError(f'{builder} failed:\n{result.stderr[-4000:]}')
    if args.verbose:print(result.stdout.strip())
   for name in OUTPUTS:
    content=(stage/name).read_text()
    if not content:raise ValueError(f'Empty output: {name}')
    if name.endswith('.json'):json.loads(content)
    elif '__FARM__' in content or '__DATE__' in content or '__DATA__' in content:raise ValueError(f'Unfilled page template: {name}')
   # Never commit an obsolete snapshot if gameplay continued during generation.
   latest=args.save.resolve() if args.save else choose_save(args.save_dir).resolve()
   current,current_stat=read_stable(latest)
   if latest!=save or digest(current)!=fingerprint:raise ValueError('A newer save appeared during generation; retry on next run')
   if any(digest((ROOT/name).read_bytes())!=h for name,h in refs.items()):raise ValueError('Build inputs changed during generation; retry')
   state={'schema':1,'save':str(save),'saveSha256':fingerprint,'saveMtimeNs':stat.st_mtime_ns,'inputSha256':signature,'inputs':refs,'updatedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'outputs':{name:digest((stage/name).read_bytes()) for name in OUTPUTS}}
   (stage/'update-state.json').write_text(json.dumps(state,indent=2))
   generation=Path(tempfile.mkdtemp(prefix=fingerprint[:12]+'-',dir=generations))
   for name in OUTPUTS+['update-state.json']:shutil.copy2(stage/name,generation/name)
   # All page and JSON links resolve through one atomically swapped pointer.
   pointer=output/'.current.next';pointer.unlink(missing_ok=True)
   pointer.symlink_to(generation.relative_to(output),target_is_directory=True)
   os.replace(pointer,output/'.current')
   for name in OUTPUTS+['update-state.json']:
    target=output/name
    if target.is_symlink() and os.readlink(target)=='.current/'+name:continue
    link=output/('.link-'+name);link.unlink(missing_ok=True);link.symlink_to('.current/'+name);os.replace(link,target)
   old=sorted((p for p in generations.iterdir() if p.is_dir() and p!=generation),key=lambda p:p.stat().st_mtime,reverse=True)
   for obsolete in old[1:]:shutil.rmtree(obsolete)
   print(f'UPDATED: {save.name} {fingerprint[:12]} → {output}/index.html')
   return 0

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 group=parser.add_mutually_exclusive_group();group.add_argument('--save',type=Path,help='Read exactly this save');group.add_argument('--save-dir',type=Path,default=DEFAULT_WORLD,help='Select newest manual/end-of-day/midday save in this world')
 parser.add_argument('--output',type=Path,default=ROOT,help='Destination (default: this directory)')
 parser.add_argument('--force',action='store_true',help='Rebuild even when save and inputs are unchanged');parser.add_argument('--verbose',action='store_true')
 args=parser.parse_args()
 try:return refresh(args)
 except Exception as e:print(f'ERROR: {e}. Previous published generation retained.',file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())
