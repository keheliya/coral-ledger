#!/usr/bin/env python3
"""Build a fictional Coral Ledger example without reading a game save."""
import argparse,json,shutil,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / "src"))
from coral_ledger.pipeline import REFERENCE_DIR, BUILDERS, read_inputs, stage_inputs

def build(output):
 output=output.resolve()
 if output==ROOT:raise ValueError('Choose a separate demo output directory')
 output.mkdir(parents=True,exist_ok=True)
 stage_inputs(output, read_inputs())
 load=lambda n:json.loads((REFERENCE_DIR/n).read_text())
 inventory=load('DT_InventoryItems.json')[0]['Rows'];categories=[];tracks=[]
 for filename in sorted(REFERENCE_DIR.glob('*DonationList.json')):
  rows=list(load(filename.name)[0]['Rows'].values());cat=rows[0]['category'].split('::')[-1];items=[]
  for index,row in enumerate(rows):
   key=row['item']['itemID'];done=index%5<3;caught=(index%9+1) if index%5<4 and cat in ['FISH','BUG','OCEAN_CRITTER'] else 0
   items.append(dict(id=key,name=inventory[key]['name']['LocalizedString'],complete=done,donated=done,caught=caught))
   tracks.append(dict(ItemId=key,totalShipped=(index%7+1) if index%4<2 else 0,totalCrafted=0))
  categories.append(dict(key=cat,items=items))
 groups={}
 for group in load('offerings.json'):
  bundles={}
  for index,b in enumerate(group['offerings']):
   required=[]
   for r in b['requiredItems']:
    key=r['item'].get('id')
    if key:required.append(dict(itemData={'ItemId':key},useGenericItem=False,itemQuantity=r['amount']))
   bundles['demo_'+b['imageName']]=dict(requiredItems=required,placedItems=required if index%3==0 else [])
  groups[group['key']]=dict(offeringsMap=bundles)
 meta=dict(save='Demo/fictional-example.sav',savedAt='2026-01-01T12:00:00+00:00',sha256='fictional-demo-no-save-file-used',bytes=0,decodedBytes=0,day=9,year=3,season='Summer',playSeconds=180000,saveVersion=252,player='Alex',farm='Seabreeze',rank=3,weather='rain')
 achievements=[]
 for i,a in enumerate(load('achievements.json')):
  complete=i%3==0
  achievements.append(dict(achievementId=a['id'],isCompleted=complete,progress=1.0 if complete else (i%8)/10,completedDate=dict(day=5,season='EC_Season::Spring' if complete else 'EC_Season::None',year=2)))
 quests={'FreeWaterGiant':'Active','mq_OneOfUs':'Active','mq000_GoddessOfFlowers':'Active','mq_MerfolkResupply':'Active','sq020':'Active','mq003':'Completed','mq013_RoadToRankA':'Inactive','mq_ToTheSurface':'Inactive'}
 data={'data.json':dict(meta=meta,categories=categories),'shipping-save.json':tracks,'offerings-save.json':{'offeringGroupsMap':groups},'story-save.json':dict(achievements=achievements,questMaps=[{k:'EC_QuestState::'+v for k,v in quests.items()}]),'unlocks-save.json':dict(recipes=['Chest','Furnace','RecyclingMachine','Extractor'],fastTravel=['Farm','LakeTemple','Beach'])}
 for name,value in data.items():(output/name).write_text(json.dumps(value,indent=2))
 for builder in BUILDERS:subprocess.run([sys.executable,str(output/builder)],cwd=output,check=True,stdout=subprocess.DEVNULL)
 for name in ['index.html','planner.html','story.html','reference.html']:
  f=output/name;s=f.read_text().replace('<main>','<main><p style="margin:0 0 8px;color:#f2c883;font-size:13px">DEMO · Fictional farm and progress · No game save used</p>',1);f.write_text(s)
 print('Demo ready:',output/'index.html')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,default=ROOT/'demo-output');build(p.parse_args().output)
