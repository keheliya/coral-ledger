"""Integration tests use temporary copies only. No gameplay save is written."""
from pathlib import Path
import argparse,copy,fcntl,hashlib,json,os,struct,subprocess,sys,tempfile,zlib
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from coral_ledger.save_reader import analyze,decode,marker,prop,property_bounds
from coral_ledger.updater import DEFAULT_WORLD,choose_save
from coral_ledger.pipeline import ROOT,REFERENCE_DIR,OUTPUTS,BUILDERS,read_inputs,stage_inputs

def run(*args,expected=0,env=None):
 p=subprocess.run([sys.executable,str(ROOT/'update.py'),*map(str,args)],capture_output=True,text=True,env=env,cwd=ROOT.parent)
 assert p.returncode==expected,(p.stdout,p.stderr)
 return p.stdout+p.stderr

def repack(source,b):
 frames=[]
 for start in range(0,len(b),131072):
  raw=b[start:start+131072];packed=zlib.compress(raw);frames.append(struct.pack('<6Q',0x9e2a83c1,131072,len(packed),len(raw),len(packed),len(raw))+packed)
 payload=b''.join(frames);field=marker('compressedSaveData')+marker('ArrayProperty')+struct.pack('<2I',len(payload)+4,0)+marker('ByteProperty')+b'\0'+struct.pack('<I',len(payload))+payload
 start,_,end,_=property_bounds(source,'compressedSaveData')
 return source[:start]+field+source[end:]

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--save',type=Path);args=parser.parse_args()
 save=args.save or choose_save(DEFAULT_WORLD);source=save.read_bytes();original_hash=hashlib.sha256(source).hexdigest()
 with tempfile.TemporaryDirectory(prefix='coral-tests-') as tmp:
  tmp=Path(tmp);world=tmp/'World_0';world.mkdir();manual=world/'ManualSave0.sav';manual.write_bytes(source)
  out=tmp/'published';guard=tmp/'guard';guard.mkdir()
  (guard/'sitecustomize.py').write_text('import socket\ndef denied(*a,**k): raise RuntimeError("NETWORK FORBIDDEN DURING TEST")\nsocket.socket=denied\nsocket.create_connection=denied\nsocket.getaddrinfo=denied\n')
  env={**os.environ,'PYTHONPATH':str(guard)}
  assert 'UPDATED' in run('--save-dir',world,'--output',out,env=env)
  state=json.loads((out/'update-state.json').read_text());pointer=os.readlink(out/'.current')
  mtimes={f:(out/f).stat().st_mtime_ns for f in OUTPUTS}
  assert 'UNCHANGED' in run('--save-dir',world,'--output',out,env=env)
  assert pointer==os.readlink(out/'.current')
  assert mtimes=={f:(out/f).stat().st_mtime_ns for f in OUTPUTS}
  assert all((out/f).is_symlink() for f in OUTPUTS)
  baseline=analyze(source,save,save.stat().st_mtime,REFERENCE_DIR)
  # Fixed-size edits preserve serialized property boundaries.
  b=bytearray(decode(source));date_start=b.index(marker('currentDate'))
  _,start,_,_=property_bounds(b,'day',date_start);struct.pack_into('<i',b,start,10)
  _,start,end,_=property_bounds(b,'currentWeather');weather_raw=b[start:end];weather_name=prop(b,'currentWeather').split('::')[-1];replacement={'Sunny':'Windy','Windy':'Sunny','Rain':'Snow','Snow':'Rain','Storm':'Sunny','Blizzard':'Blizzard'}[weather_name];b[start:end]=weather_raw.replace(weather_name.encode()+b'\0',replacement.encode()+b'\0')
  town_start=b.index(marker('townRankData'));_,start,_,_=property_bounds(b,'currentRank',town_start);b[start]=5
  catches=b.index(marker('fishingCaughtables'));_,start,_,_=property_bounds(b,'totalCaught',catches);old_count=struct.unpack_from('<i',b,start)[0];struct.pack_into('<i',b,start,old_count+7)
  track=b.index(marker('itemTrackDataArray'));_,start,_,_=property_bounds(b,'totalShipped',track);struct.pack_into('<i',b,start,struct.unpack_from('<i',b,start)[0]+11)
  changed=repack(source,bytes(b));auto=world/'MidDayAutoSave.sav';auto.write_bytes(changed);os.utime(auto,(manual.stat().st_mtime+10,)*2)
  assert 'UPDATED: MidDay' in run('--save-dir',world,'--output',out,env=env)
  data=json.loads((out/'data.json').read_text());planner=json.loads((out/'planner-data.json').read_text())
  assert data['meta']['day']==10 and planner['rank']==5 and planner['weather']==replacement.lower()
  assert f"{data['meta']['season']} 10, Year {data['meta']['year']}" in (out/'story.html').read_text()
  assert 'rank A · '+replacement.lower() in (out/'planner.html').read_text()
  assert json.loads((out/'shipping-save.json').read_text())[0]['totalShipped']==baseline['shipping-save.json'][0]['totalShipped']+11
  old_catches={i['id']:i['caught'] for c in baseline['data.json']['categories'] for i in c['items']}
  new_catches={i['id']:i['caught'] for c in data['categories'] for i in c['items']}
  first_catch=next(iter(prop(decode(source),'fishingCaughtables')))
  if first_catch in old_catches:assert new_catches[first_catch]==old_catches[first_catch]+7
  assert hashlib.sha256(changed).hexdigest()==json.loads((out/'update-state.json').read_text())['saveSha256']
  # Partial/new-format saves must leave every published file unchanged.
  previous=(out/'update-state.json').read_bytes();pointer=os.readlink(out/'.current')
  auto.write_bytes(changed[:-100]);assert 'ERROR:' in run('--save-dir',world,'--output',out,expected=1,env=env)
  assert previous==(out/'update-state.json').read_bytes() and pointer==os.readlink(out/'.current')
  bad=bytearray(changed);_,start,_,_=property_bounds(bad,'Version');struct.pack_into('<i',bad,start,999);auto.write_bytes(bad)
  assert 'Unsupported save format' in run('--save-dir',world,'--output',out,expected=1,env=env)
  assert previous==(out/'update-state.json').read_bytes()
  auto.write_bytes(changed)
  with (out/'.update.lock').open('a') as lock:
   fcntl.flock(lock,fcntl.LOCK_EX)
   assert 'another update' in run('--save-dir',world,'--output',out,env=env)
  (out/'index.html').write_text('broken')
  assert 'UPDATED' in run('--save-dir',world,'--output',out,env=env)
  assert '<!doctype html>' in (out/'index.html').read_text()
  assert 'UPDATED' in run('--save-dir',world,'--output',out,'--force',env=env)
  assert len(list((out/'.generations').iterdir()))==2
  # Future state model: completed quest disappears; new cached/unmapped quests render.
  stage=tmp/'future';stage.mkdir()
  stage_inputs(stage, read_inputs())
  model=analyze(source,save,save.stat().st_mtime,stage)
  for q in model['story-save.json']['questMaps']:
   if 'FreeWaterGiant' in q:q['FreeWaterGiant']='EC_QuestState::Completed'
   for k in ['mq_ToTheSurface','sq035']:
    if k in q:q[k]='EC_QuestState::Active'
  model['story-save.json']['questMaps'][0]['future_unknown']='EC_QuestState::Active'
  for a in model['story-save.json']['achievements']:
   a['isCompleted']=True;a['progress']=1.0
  for c in model['data.json']['categories']:
   for i in c['items']:i['donated']=True;i['complete']=True
  model['data.json']['meta']['farm']='Test <farm>';model['data.json']['meta']['player']='</script><script>bad</script>'
  for name,value in model.items():(stage/name).write_text(json.dumps(value))
  for builder in BUILDERS:
   result=subprocess.run([sys.executable,str(stage/builder)],capture_output=True,text=True,env=env)
   assert result.returncode==0,(builder,result.stderr)
  story=(stage/'story.html').read_text();coverage=json.loads((stage/'guide-coverage.json').read_text())
  assert '51 / 51' in story and '100.0%' in story and '340/340 donated' in story
  assert 'data-guide="FreeWaterGiant"' not in story and 'data-guide="mq_ToTheSurface"' in story
  assert coverage['future_unknown']=='unmapped' and coverage['sq035']=='cached mail reference'
  assert 'Test &lt;farm&gt;' in story
  assert '</script><script>bad</script>' not in (stage/'planner.html').read_text()
  assert '__FARM__' not in (stage/'planner.html').read_text()
  assert len(list((out/'.generations').iterdir()))==2
  # A reference change rebuilds even when the save bytes are unchanged.
  other=tmp/'other-published'
  checkout=tmp/'checkout with spaces';checkout.mkdir()
  for name,content in read_inputs().items():
   target=checkout/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(content)
  def isolated():
   r=subprocess.run([sys.executable,str(checkout/'update.py'),'--save',str(manual),'--output',str(other)],capture_output=True,text=True,env=env)
   assert r.returncode==0,(r.stdout,r.stderr)
   return r.stdout
  assert 'UPDATED' in isolated()
  assert 'UNCHANGED' in isolated()
  for name in ['data/reference/quest-walkthroughs.json','assets/planner-core.js',
               'src/coral_ledger/builders/build_story.py','src/coral_ledger/save_reader.py','update.py']:
   dependency=checkout/name;dependency.write_text(dependency.read_text()+'\n')
   assert 'UPDATED' in isolated(),name
   assert 'UNCHANGED' in isolated(),name
 assert hashlib.sha256(save.read_bytes()).hexdigest()==original_hash
 print('PASS: offline builds, unchanged skip, newer autosave, live fields, corrupt/unsupported save retention, lock, output repair, force, input invalidation, retention, future quests/achievements/donations, escaped names, source unchanged')
if __name__=='__main__':main()
