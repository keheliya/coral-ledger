import datetime,html
from pathlib import Path
from zoneinfo import ZoneInfo

def fill_meta(page,meta,items=0,categories=0,tracks=0):
 saved=datetime.datetime.fromisoformat(meta['savedAt']).astimezone(ZoneInfo('America/New_York'))
 minutes=int(meta['playSeconds']//60)
 replacements={'FARM':meta['farm'],'PLAYER':meta['player'],'DATE':f"{meta['season']} {meta['day']}, Year {meta['year']}",'SAVED':saved.strftime('%b %d, %Y · %H:%M %Z'),'PLAY':f'{minutes//60} h {minutes%60} min','FORMAT':meta['saveVersion'],'CATALOG':f'{items} items · {categories} categories','ITEMCOUNT':items,'TRACKCOUNT':tracks,'SOURCE':str(Path(meta['save']).parent.name+'/'+Path(meta['save']).name),'RANK':'FEDCBAS'[meta['rank']],'WEATHER':meta['weather']}
 for k,v in replacements.items():page=page.replace('__'+k+'__',html.escape(str(v)))
 return page
