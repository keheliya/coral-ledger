"""Select cached walkthroughs; derive mail/event references without networking."""
import copy,json,re
from pathlib import Path
ROOT=Path(__file__).parent
BASE='https://github.com/koenigderluegner/coral-island-guide/blob/main/packages/guide/src/assets/live/database/'
def load(name):return json.loads((ROOT/name).read_text())
def guides_for(questmap):
 cache=load('quest-walkthroughs.json');en=load('game-en.json');result={};coverage={}
 def text(value):return re.sub(r'<[^>]*>','',str(en.get(value,value))) if value else ''
 mails={e['meta']['questId']:m for m in load('mail-data.json') for e in m.get('effects',[]) if e['type']=='SetQuestActive' and e.get('meta',{}).get('questId')}
 events={}
 for group in load('heart-events.json'):
  for npc,items in group.items():
   for event in items:
    for trigger in event['trigger']:
     for effect in trigger.get('effects',[]):
      if effect['type']=='SetQuestCompleted':events[effect['meta']['questId']]=(npc,event,trigger)
     events.setdefault(trigger['id']+'_helper',(npc,event,trigger))
 for k,state in questmap.items():
  if not state.endswith('::Active'):continue
  if k in cache:
   g=copy.deepcopy(cache[k]);coverage[k]='cached walkthrough'
  elif k in mails:
   m=mails[k];sender=text(m['sender']);title=text(m['title']);letter=text(m['content'])
   g=dict(title=f'{title} · {sender}',kind='Mail quest reference',need='Items specified in the cached letter and current journal',steps=[f'Read the “{title}” letter from {sender}.',f'Gather the requested items described below. Match the quantity and quality displayed in your journal.',f'Use the map to locate {sender}, carry the items in your backpack and follow the delivery objective.', 'Check the journal after delivery. If the letter specifies a location or a scene, follow that instruction before handing over items.'],note='Cached letter: '+letter+' Exact journal requirements take precedence if the game version differs.',sources=[dict(title='Game mail and quest activation data',url=BASE+'mail-data.json')]);coverage[k]='cached mail reference'
  elif k in events:
   npc,event,t=events[k];location=text(t['location']);hour=t.get('time',{})
   def clock(key):
    v=hour.get(key,{})
    return f"{v['hours']:02d}:{v['minutes']:02d}" if v.get('hours') is not None and v.get('minutes') is not None else 'unspecified'
   requirements=[text(x) for x in t.get('descriptionRequirements',[])];conditions='; '.join(requirements+['Days: '+', '.join(t['specificDay'])] if t.get('specificDay') else requirements)
   prior=', '.join(next(iter(x)) for x in t.get('otherCutscenesState',[]) if next(iter(x.values())))
   steps=[f'Check your relationship/event journal for {npc.title()} and meet its friendship requirement.',f'Complete preceding event(s): {prior}.' if prior else 'Read any invitation or quest letter associated with this event.',f'Visit {location} from {clock("fromTime")} to {clock("toTime")}. '+conditions,'Watch the full event and check your relationship journal afterward.']
   if not t.get('canTriggerSameDay'):steps.insert(2,'Allow a new in-game day after the previous event if this event does not trigger immediately.')
   g=dict(title=f'{npc.title()} · {t["id"]}',kind='Heart-event reference',need=f'{location} · {clock("fromTime")}–{clock("toTime")}',steps=steps,note='Reference generated from cached game event data. Internal helper matching can be approximate; this is not a verified standalone quest walkthrough. Unspecified conditions should be checked in the relationship journal.',sources=[dict(title='Game heart-event triggers',url=BASE+'heart-events.json')]);coverage[k]='cached event reference'
  else:
   g=dict(title=k,kind='Unmapped saved record',need='In-game quest or relationship journal',steps=['Find the matching objective in the in-game quest or relationship journal.','Use its displayed location, item quantities and prerequisites to continue.'],note='No verified walkthrough for this internal ID is present in the offline cache. The saved state is shown accurately; no completion route is inferred. A future reference-cache update can add a guide without changing the save.',sources=[dict(title='Quest reference (requires internet when opened)',url='https://coralisland.wiki/wiki/Quest')]);coverage[k]='unmapped'
  if k=='mq_OneOfUs':g['note']='The oracle ritual is already completed in this save. Check your journal before repeating the delivery.' if questmap.get('mq_oracleRitual','').endswith('::Completed') else 'Start at your current journal objective.'
  if k=='sq020':g['note']='Choose a route matching the saved season in the day planner. Area access is not inferred.'
  if k=='sq021':g['steps'][-1]='Check the journal for completion. The letter mentions the 26th; use the current journal to determine whether a deadline applies.'
  if k=='mq_MerfolkResupply':g['note']='The internal record does not establish your current stage. Begin with the first unfinished objective in your journal. Published guides list rank A for the invitation.'
  result[k]=g
 (ROOT/'guide-coverage.json').write_text(json.dumps(coverage,indent=2))
 return result
