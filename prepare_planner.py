from pathlib import Path
import json,re,struct
root=Path(__file__).parent
load=lambda name:json.loads((root/name).read_text())
d=load('detailed-data.json');inventory=load('DT_InventoryItems.json')[0]['Rows'];states={i['id']:i for c in d['categories'] for i in c['items']}
fishes=load('fish.json')
for f in fishes:
 f['name']=inventory[f['item']['id']]['name']['LocalizedString'];f['progress']=states[f['item']['id']]
shops=load('general-store-shop-items.json');shipping={}
for track in load('shipping-save.json'):
 k=track['ItemId'].split('-')[0];shipping[k]=shipping.get(k,0)+track['totalShipped']
offerings=load('offerings-save.json')['offeringGroupsMap'];crop_requirements={};offered=set()
for group in offerings.values():
 for bundle,v in group['offeringsMap'].items():
  for x in v['requiredItems']:
   if not x['useGenericItem']:crop_requirements.setdefault(x['itemData']['ItemId'].split('-')[0],[]).append(bundle)
  for x in v['placedItems']:
   if x['itemQuantity']>0 and not x['useGenericItem']:offered.add(x['itemData']['ItemId'].split('-')[0])
crops=[]
for c in load('crops.json'):
 offers=[s for s in shops if s['enabled'] and s['item']['id']==c['key']]
 if not offers or not c['dropData'] or c['size']!={'length':1,'width':1}:continue
 k=c['pickupableItemId'];name=inventory[k]['name']['LocalizedString']
 drops=c['dropData'];assert len(drops)==1 and drops[0]['dropRange']=={'min':1,'max':1} and drops[0]['dropChance']==100,(name,drops)
 crops.append({'id':k,'name':name,'seasons':c['growableSeason'],'growth':c['growTime'],'regrowth':c['regrowableLength'] if c['isRegrowable'] else 0,'seedPrice':min(s['priceOverride'] or s['item']['price'] for s in offers),'sellPrice':inventory[k]['sellPrice'],'rank':min(s['townRank'] for s in offers),'shopSeasons':sorted(set(z for s in offers for z in s['allowedSeasons'])),'shipped':shipping.get(k,0),'offeringBundles':crop_requirements.get(k,[]),'offered':k in offered})
rank=d['meta']['rank']
result={'meta':d['meta'],'rank':rank,'weather':d['meta']['weather'],'fish':fishes,'crops':crops,'scope':'Single-tile land crops sold at the General Store. Base-quality direct sales, daily watering, no fertilizer or mastery effects.'}
(root/'planner-data.json').write_text(json.dumps(result,indent=2))
print('Prepared',len(fishes),'fish and',len(crops),'crops. Saved rank index',rank)
