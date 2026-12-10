"""Read supported Coral Island GVAS saves without modifying the source."""
from pathlib import Path
import datetime, hashlib, json, math, re, struct, zlib
from .read_properties import Reader

NONE=struct.pack('<i',5)+b'None\0'
def marker(name):
 raw=name.encode()+b'\0'
 return struct.pack('<i',len(raw))+raw

def property_bounds(data, name, offset=0):
 start=data.index(marker(name),offset); r=Reader(data,start)
 assert r.string()==name
 kind=r.string();size=r.u32();r.u32()
 if kind=='StructProperty':r.string();r.take(16)
 elif kind in ('ArrayProperty','SetProperty','EnumProperty','ByteProperty'):r.string()
 elif kind=='MapProperty':r.string();r.string()
 elif kind=='BoolProperty':r.take(1)
 if r.take(1)[0]:r.take(16)
 end=r.pos+size
 if end>len(data):raise ValueError(f'Truncated {name}')
 return start,r.pos,end,kind

def prop(data,name,offset=0):
 start,_,end,_=property_bounds(data,name,offset)
 return Reader(data[start:end]+NONE).properties()[name]

def decode(source):
 if not source.startswith(b'GVAS'):raise ValueError('Not a GVAS save')
 _,start,end,kind=property_bounds(source,'compressedSaveData')
 if kind!='ArrayProperty':raise ValueError('Unsupported compression property')
 count=struct.unpack_from('<I',source,start)[0];start+=4
 if start+count!=end:raise ValueError('Invalid compressed data length')
 parts=[];pos=start
 while pos<end:
  magic,chunk_size,compressed,uncompressed=struct.unpack_from('<4Q',source,pos);pos+=32
  if magic!=0x9e2a83c1 or not 0<chunk_size<=16*1024*1024:raise ValueError('Unsupported compression frame')
  n=(uncompressed+chunk_size-1)//chunk_size
  sizes=[struct.unpack_from('<2Q',source,pos+16*i) for i in range(n)];pos+=16*n
  if sum(c for c,u in sizes)!=compressed or sum(u for c,u in sizes)!=uncompressed:raise ValueError('Invalid frame size')
  for c,u in sizes:
   if pos+c>end:raise ValueError('Truncated compressed frame')
   z=zlib.decompressobj();decoded=z.decompress(source[pos:pos+c],u+1)
   if len(decoded)!=u or not z.eof or z.unused_data:raise ValueError('Invalid compressed chunk')
   parts.append(decoded);pos+=c
 if pos!=end:raise ValueError('Invalid compressed payload')
 return b''.join(parts)

def name_collection(data,key,kind):
 _,start,end,actual=property_bounds(data,key)
 assert actual==kind
 r=Reader(data[start:end])
 if kind=='SetProperty':assert r.u32()==0
 count=r.u32();values=[r.string() for _ in range(count)]
 assert r.pos==end-start
 return values

def analyze(source,save_path,saved_at,root):
 b=decode(source)
 version=prop(source,'Version')
 if version!=252:raise ValueError(f'Unsupported save format {version}; this parser is validated for 252. Existing pages kept.')
 inventory=json.loads((root/'DT_InventoryItems.json').read_text())[0]['Rows']
 museum=prop(b,'museumCollectionProgress')
 _,start,end,_=property_bounds(b,'donatedItemInfo')
 donated={x.decode() for x in re.findall(rb'item_\d+',b[start:end])}
 catches={key:prop(b,key) for key in ['fishingCaughtables','catchingCaughtables']}
 categories=[]
 for category,group in museum.items():
  items=[]
  for k,complete in group['progress'].items():
   if complete!=(k in donated):raise ValueError(f'Donation records disagree for {k}')
   name=inventory.get(k,{}).get('name',{}).get('LocalizedString') or k
   items.append(dict(id=k,name=name,complete=complete,donated=complete,caught=max((v.get(k,{}).get('totalCaught',0) for v in catches.values()),default=0)))
  categories.append(dict(key=category.split('::')[-1],items=items))
 date=prop(b,'currentDate');info=prop(b,'playerInfo');town=prop(b,'townRankData');play=prop(b,'totalPlayTime')
 if not math.isfinite(play) or play<0:raise ValueError('Invalid playtime')
 season=date['season'].split('::')[-1]
 if season not in ['Spring','Summer','Fall','Winter'] or not 1<=date['day']<=28 or date['year']<1:raise ValueError('Invalid saved date')
 rank=int(town['currentRank'],16)
 if not 0<=rank<=6:raise ValueError('Invalid town rank')
 weather=prop(b,'currentWeather').split('::')[-1].lower()
 if weather not in ['sunny','rain','storm','windy','snow','blizzard']:weather='any'
 meta=dict(save=str(save_path),savedAt=datetime.datetime.fromtimestamp(saved_at,datetime.timezone.utc).isoformat(),sha256=hashlib.sha256(source).hexdigest(),bytes=len(source),decodedBytes=len(b),day=date['day'],year=date['year'],season=season,playSeconds=play,saveVersion=version,player=info['Name'],farm=info['farmName'],rank=rank,weather=weather)
 quests=[]
 for m in re.finditer(re.escape(marker('quests')),b):quests.append(prop(b,'quests',m.start()))
 story=dict(achievements=prop(b,'achievementSaveData'),questMaps=quests)
 if not categories or not story['achievements'] or not quests:raise ValueError('Missing progress records')
 return {'data.json':dict(meta=meta,categories=categories),'shipping-save.json':prop(b,'itemTrackDataArray'),'offerings-save.json':{'offeringGroupsMap':prop(b,'offeringGroupsMap')},'story-save.json':story,'unlocks-save.json':{'recipes':name_collection(b,'unlockedRecipes','ArrayProperty'),'fastTravel':name_collection(b,'unlockedFastTravelPoints','SetProperty')}}
