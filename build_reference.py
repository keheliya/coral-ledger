from pathlib import Path
import html,json,re
root=Path(__file__).parent
load=lambda n:json.loads((root/n).read_text())
en=load('game-en.json');esc=html.escape

def label(value):return esc(re.sub(r'<[^>]*>','',en.get(value,value)))
def items(rows):
 out=[]
 for r in rows:
  item=r['item'];name=label(item.get('displayName',item.get('id',item.get('key','Unknown'))));amount=r.get('amount');quality=r.get('quality')
  out.append(f'{amount if amount else "quantity unspecified"} × {name}'+(' ('+esc(quality)+')' if quality and quality!='base' else ''))
 return '<br>'.join(out)
sections=[]
rows=[]
for g in load('offerings.json'):
 for b in g['offerings']:
  rows.append('<tr><th>'+label(b['title'])+'<small>'+label(g['offeringGroupTitle'])+'</small></th><td>'+items(b['requiredItems'])+'</td><td>Choose '+str(b['numOfItemRequired'])+' entries</td></tr>')
sections.append(('offerings','Offerings · all cached altars',rows))
rows=[]
for a in load('attractions.json'):
 rows.append('<tr><th>'+label(a['name'])+'</th><td>'+items(a['requirements'])+'</td><td>'+str(a['price'])+' gold · '+str(a['daysToComplete'])+' construction days</td></tr>')
sections.append(('attractions','Town attractions',rows))
rows=[]
for r in load('underwater-seeds-item-mixing-data.json'):
 rows.append('<tr><th>'+label(r['item']['displayName'])+'</th><td>'+items(r['ingredients'])+'</td><td>Output '+str(r['amount'])+'</td></tr>')
sections.append(('ocean-seeds','Ocean seed recipes',rows))
page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Coral Ledger · Offline reference</title><style>:root{color-scheme:dark;font:14px 'Segoe UI',sans-serif;background:#0a1921;color:#edf5f4}body{margin:0}main{max-width:1500px;margin:auto;padding:16px}a{color:#92dfca}h1{font-size:25px}h2{font-size:18px}nav{display:flex;gap:18px}section{background:#142c36;border:1px solid #304b58;padding:10px;margin:10px 0}table{border-collapse:collapse;width:100%}td,th{padding:6px;text-align:left;border-bottom:1px solid #304b58;vertical-align:top;font-weight:normal}small{display:block;color:#a0bbc5}input{font:inherit;padding:8px;width:min(400px,90%)}p{line-height:1.5;color:#b6ccd4}.scroll{overflow:auto}thead{background:#1d3945}</style><main><nav><a href="index.html">Dashboard</a><a href="planner.html">Day planner</a><a href="story.html">Story & achievements</a></nav><h1>Coral Ledger · Offline reference</h1><p>Reference data cached December 10, 2026. These tables describe requirements, not your current inventory or unlock status. They remain available without internet. Verify the in-game panel when a game update changes requirements. Quantities missing or zero in the cached source are labeled unspecified.</p><label>Find an item or project <input type="search" id="find"></label>'''
for id,title,rows in sections:
 page+=f'<section id="{id}"><h2>{title}</h2><div class="scroll"><table><thead><tr><th>Entry</th><th>Materials</th><th>Requirement / cost</th></tr></thead><tbody>'+''.join(rows)+'</tbody></table></div></section>'
page+='''<p>Sources: <a href="https://github.com/koenigderluegner/coral-island-guide/blob/main/packages/guide/src/assets/live/database/offerings.json">Offering catalog</a> · <a href="https://github.com/koenigderluegner/coral-island-guide/blob/main/packages/guide/src/assets/live/database/attractions.json">Attractions</a> · <a href="https://github.com/koenigderluegner/coral-island-guide/blob/main/packages/guide/src/assets/live/database/underwater-seeds-item-mixing-data.json">Ocean seeds</a></p></main><script>document.getElementById('find').addEventListener('input',e=>{const q=e.target.value.toLowerCase();document.querySelectorAll('tbody tr').forEach(row=>row.hidden=!row.textContent.toLowerCase().includes(q));});</script></html>'''
(root/'reference.html').write_text(page)
for name in ['index.html','planner.html','story.html']:
 p=root/name;s=p.read_text();s=s.replace('</nav>','<a href="reference.html">Offline reference</a></nav>',1);p.write_text(s)
print('Built offline reference')
