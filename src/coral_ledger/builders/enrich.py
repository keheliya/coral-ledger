import json,re,collections
from pathlib import Path
root=Path(__file__).parent
load=lambda name:json.loads((root/name).read_text())
d=load('data.json');inventory=load('DT_InventoryItems.json')[0]['Rows'];engine={x['Key']:x['Value'] for x in load('DA_InventoryItemsEngineData.json')[0]['Properties']['dataMap']};generic=load('DT_TagBasedItemGeneric.json')[0]['Rows']
base=lambda x:x.split('-')[0]
shipping=collections.Counter()
for x in load('shipping-save.json'):shipping[base(x['ItemId'])]+=x['totalShipped']
# Validate the complete donation rosters against the save.
for f in root.glob('*DonationList.json'):
 rows=list(load(f.name)[0]['Rows'].values());cat=rows[0]['category'].split('::')[1]
 assert {x['item']['itemID'] for x in rows}=={i['id'] for c in d['categories'] if c['key']==cat for i in c['items']}
# Additional fossil-category items that have no museum entry.
fossils=next(c for c in d['categories'] if c['key']=='FOSSIL')
for k,v in inventory.items():
 if '-' not in k and v.get('inventoryDisplayCategory',{}).get('LocalizedString')=='Fossil' and k not in {i['id'] for i in fossils['items']}:
  fossils['items'].append({'id':k,'name':v['name']['LocalizedString'],'caught':0,'donated':None,'complete':False})
allitems={i['id']:i for c in d['categories'] for i in c['items']}
for c in d['categories']:
 for i in c['items']:
  i['catchApplicable']=c['key'] in ('FISH','BUG','OCEAN_CRITTER');i['shipApplicable']=inventory[i['id']]['sellPrice']>0;i['shipped']=shipping[i['id']];i['offeringEligible']=False;i['offered']=0;i['offerUnknown']=False;i['offeringBundles']=[]
slots=[]
for group,g in load('offerings-save.json')['offeringGroupsMap'].items():
 for bundle,v in g['offeringsMap'].items():
  # Placed entries are packed independently of requirement order.
  for placed in v['placedItems']:
   key=base(placed['itemData']['ItemId'])
   if key in allitems and not placed['useGenericItem']:allitems[key]['offered']+=placed['itemQuantity']
  for req in v['requiredItems']:
   key=base(req['itemData']['ItemId']);eligible=[];unknown=False;submitted=0
   if req['useGenericItem']:
    tagkey=req['genericItem']['genericItem']['RowName']
    if tagkey not in generic:continue
    query=generic[tagkey]['tagQuery'];tags=[x['TagName'].lower() for x in query['TagDictionary']]
    if not any(t.startswith(('item.gem','item.artifact','item.fossil','item.dinoprint')) for t in tags):continue
    assert len(tags)==1
    excluded={base(x['itemID']) for x in req['genericItem']['exludedItems']}
    eligible=[k for k in allitems if k not in excluded and any(t.lower()==tags[0] or t.lower().startswith(tags[0]+'.') for t in engine[k]['tags'])]
    for placed in v['placedItems']:
     if placed['useGenericItem'] and placed['genericItem']['genericItem']['RowName']==tagkey:
      submitted+=placed['queueQuantity'] if req['canBeQueued'] else placed['itemQuantity']
    unknown=submitted>0
    title=generic[tagkey]['readableText']['LocalizedString']
    needed=req['genericItem']['amount']
   else:
    if key not in allitems:continue
    eligible=[key];title=allitems[key]['name'];needed=req['itemQuantity']
    submitted=sum(p['itemQuantity'] for p in v['placedItems'] if base(p['itemData']['ItemId'])==key)
   assert eligible,(group,bundle,title)
   slots.append({'group':group,'bundle':bundle,'name':title,'required':needed,'submitted':submitted,'eligible':eligible,'generic':req['useGenericItem']})
   for k in eligible:
    i=allitems[k];i['offeringEligible']=True;i['offerUnknown']|=unknown;i['offeringBundles'].append(bundle)
d['altarSlots']=slots
d['scopeNotes']=['Fossils include 60 museum pieces, 10 dinosaur prints and 5 fossil-node variants.','Cardinal shrimp is an inventory definition absent from the ocean-critter and donation rosters. Mystery nodule is explicitly marked unused. Both are excluded from obtainable-item totals.','Quality variants are combined under their base item for lifetime shipping and offering history.','Shared offering slots retain group progress. Item identities in those slots are unverified, so eligible items show Unknown when a group has received contributions.']
(root/'detailed-data.json').write_text(json.dumps(d,indent=2))
for c in d['categories']:
 print(c['key'],len(c['items']),'caught',sum(i['caught']>0 for i in c['items']),'donated',sum(i['donated'] is True for i in c['items']),'shipped',sum(i['shipped']>0 for i in c['items']),'offered',sum(i['offered']>0 for i in c['items']),'eligible',sum(i['offeringEligible'] for i in c['items']))
