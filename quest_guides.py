"""Offline, source-linked walkthroughs for every active saved quest record."""
from pathlib import Path
import html,json
esc=html.escape

def inject_guides(page, questmap):
 from offline_guides import guides_for
 guides=guides_for(questmap)
 def button(k):
  return f'<button type="button" class="guide-button" data-guide="{esc(k)}" aria-haspopup="dialog" aria-controls="guide-{esc(k)}" aria-label="How to complete {esc(guides[k]["title"])}">How to complete</button>'
 dialogs=[];rows=[]
 for k,g in sorted(guides.items(),key=lambda pair:(pair[1]['kind'],pair[1]['title'])):
  sources=' · '.join(f'<a href="{esc(s["url"])}" target="_blank" rel="noopener noreferrer">{esc(s["title"])}</a>' for s in g['sources'])
  steps=''.join(f'<li>{esc(step)}</li>' for step in g['steps'])
  note=f'<p class="note">{esc(g["note"])}</p>' if g['note'] else ''
  dialogs.append(f'<dialog id="guide-{esc(k)}" aria-labelledby="title-{esc(k)}"><form method="dialog" class="guide-top"><span>{esc(g["kind"])} · saved Active</span><button autofocus aria-label="Close walkthrough">Close</button></form><h2 id="title-{esc(k)}">{esc(g["title"])}</h2><small>{esc(k)}</small><p><b>Prepare:</b> {esc(g["need"])}</p>{note}<ol>{steps}</ol><p class="guide-source"><b>Sources</b> · checked December 10, 2026<br>{sources}</p><p class="guide-footnote">Start at your first unfinished in-game objective. This save is a snapshot; opening a guide does not change game progress.</p></dialog>')
  rows.append(f'<tr><th>{esc(g["title"])}<small>{esc(k)}</small></th><td>{esc(g["kind"])}</td><td>{esc(g["need"])}</td><td>{button(k)}</td></tr>')
  page=page.replace(f'<small>{esc(k)}</small></th><td class="active">Active</td><td>Check the current objective in your quest journal.</td>',f'<small>{esc(k)}</small></th><td class="active">Active</td><td>{button(k)}</td>')
  page=page.replace(f'<td>{esc(k)}</td><td>Active</td>',f'<td>{esc(k)}</td><td>Active · {button(k)}</td>')
 section='<section id="active-guides"><h2>Active quests · '+str(len(guides))+' records</h2><p>Open a guide for cached steps, supplies, locations, timing and sources. Mail/event references, uncertain matches and unmapped records are labeled. No internet connection is required to read the cached instructions.</p><div class="scroll"><table><thead><tr><th>Quest / record</th><th>Type</th><th>Bring / plan</th><th>Instructions</th></tr></thead><tbody>'+''.join(rows)+'</tbody></table></div></section>'
 page=page.replace('<section><h2>Achievements',section+'<section><h2>Achievements',1)
 page=page.replace('</main>', '</main>'+''.join(dialogs),1)
 css='''button{font:inherit;background:#244b54;color:#d3fff0;border:1px solid #559485;border-radius:4px;padding:5px 9px;cursor:pointer}button:hover{background:#356473}button:focus-visible,a:focus-visible{outline:2px solid #f2c883;outline-offset:3px}.guide-button{white-space:nowrap;font-size:13px}dialog{color:#edf5f4;background:#142c36;border:1px solid #63828b;border-radius:6px;padding:16px;width:min(740px,calc(100vw - 24px));max-height:85vh;overflow:auto}dialog::backdrop{background:#000b}.guide-top{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:12px;font-size:12px;color:#a9c5cd}dialog h2{font-size:21px;margin-bottom:4px}dialog ol{padding-left:24px}dialog li{padding-left:4px;margin:10px 0;color:#e2efee}dialog .guide-source{border-top:1px solid #45616b;padding-top:10px;font-size:13px}.guide-footnote{font-size:12px}#active-guides td{padding:5px 8px}#active-guides small{overflow-wrap:anywhere}@media(max-width:550px){#active-guides table{min-width:650px}dialog{padding:12px}}'''
 page=page.replace('</style>',css+'</style>',1)
 script='''document.querySelectorAll('[data-guide]').forEach(button=>button.addEventListener('click',()=>{const dialog=document.getElementById('guide-'+button.dataset.guide);dialog.showModal();dialog.scrollTop=0;}));document.querySelectorAll('dialog').forEach(dialog=>dialog.addEventListener('click',event=>{if(event.target!==dialog)return;const r=dialog.getBoundingClientRect();if(event.clientX<r.left||event.clientX>r.right||event.clientY<r.top||event.clientY>r.bottom)dialog.close();}));'''
 return page.replace('</script>',script+'</script>',1)
