from pathlib import Path
from html.parser import HTMLParser
import json,re,subprocess
p=Path(__file__).parent
class Page(HTMLParser):
 def __init__(self):super().__init__();self.buttons=[];self.dialogs={};self.ids=[];self.current=None
 def handle_starttag(self,t,a):
  a=dict(a)
  if 'id' in a:self.ids.append(a['id'])
  if 'data-guide' in a:self.buttons.append(a)
  if t=='dialog':self.current=a['id'];self.dialogs[self.current]={'steps':0,'links':0}
  if self.current and t=='li':self.dialogs[self.current]['steps']+=1
  if self.current and t=='a':
   assert a['href'].startswith('https://');self.dialogs[self.current]['links']+=1
 def handle_endtag(self,t):
  if t=='dialog':self.current=None
s=(p/'story.html').read_text();parser=Page();parser.feed(s)
active={k for m in json.loads((p/'story-save.json').read_text())['questMaps'] for k,v in m.items() if v.endswith('::Active')}
assert len(active)==13
assert set(x['data-guide'] for x in parser.buttons)==active
assert len(parser.buttons)==32 # 13 overview, 13 appendix, 6 main-story rows
assert len(parser.ids)==len(set(parser.ids))
assert set(parser.dialogs)=={'guide-'+k for k in active}
assert all(x['steps']>=4 and x['links']>=1 for x in parser.dialogs.values())
script=re.search(r'<script>(.*?)</script>',s,re.S).group(1)
data=json.dumps({'buttons':parser.buttons,'ids':list(parser.dialogs)})
js='''const assert=require('node:assert/strict');const d=DATA;
const mk=()=>({value:'',textContent:'',handlers:{},addEventListener(t,f){this.handlers[t]=f}});
const els={search:mk(),status:mk(),count:mk()};els.status.value='remaining';
for(const id of d.ids)els[id]={...mk(),open:false,showModal(){this.open=true},close(){this.open=false},getBoundingClientRect(){return {left:10,right:600,top:10,bottom:500}}};
const buttons=d.buttons.map(b=>({...mk(),dataset:{guide:b['data-guide']}}));
const rows=[{dataset:{search:'fish',status:'remaining'}},{dataset:{search:'cook',status:'complete'}}];
global.document={getElementById:id=>els[id],querySelectorAll:q=>q==='[data-guide]'?buttons:q==='dialog'?d.ids.map(id=>els[id]):q==='#achievements tr'?rows:[]};
SCRIPT
for(const button of buttons){button.handlers.click();const dialog=els['guide-'+button.dataset.guide];assert.equal(dialog.open,true);assert.equal(dialog.scrollTop,0);dialog.handlers.click({target:dialog,clientX:100,clientY:100});assert.equal(dialog.open,true);dialog.handlers.click({target:dialog,clientX:0,clientY:0});assert.equal(dialog.open,false)}
assert.equal(rows[0].hidden,false);assert.equal(rows[1].hidden,true);
els.search.value='missing';els.search.handlers.input();assert.equal(els.count.textContent,'0 achievements');
console.log('PASS: 13 guides, 32 buttons, valid source links, dialog handlers and achievement search');
'''.replace('DATA',data).replace('SCRIPT',script)
node=p/'.venv/lib/python3.14/site-packages/playwright/driver/node'
subprocess.run([str(node),'-e',js],check=True)
