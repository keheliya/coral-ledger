const fs=require('fs');const assert=require('assert');const vm=require('vm');
const path=require('path');
const pages=path.resolve(process.argv[2] || path.join(__dirname,'../demo-output'));
const data=JSON.parse(fs.readFileSync(path.join(pages,'planner-data.json'),'utf8'));
const {fishPlan,cropPlan,dateMatches}=require('../assets/planner-core.js');
const base={year:3,season:'Summer',day:9,weather:'rain',time:'any',rank:3,neededOnly:false};
const current=fishPlan(data,base);assert(current.length>0);
for(const f of current)for(const r of f.routes){assert(r.spawnSeason.summer);assert(r.spawnWeather.rain);assert(dateMatches(r,'Summer',9,3));}
const crops=cropPlan(data,base);const pineapple=crops.find(c=>c.name==='Pineapple');assert.equal(pineapple.harvests,2);assert.equal(pineapple.profit,182);assert.equal(pineapple.firstHarvest,18);
assert(cropPlan(data,{...base,day:28}).every(c=>c.harvests===0&&c.goldPerDay===0));
assert.equal(cropPlan(data,{...base,day:19}).find(c=>c.name==='Pineapple').harvests,1);
assert.equal(cropPlan(data,{...base,day:20}).find(c=>c.name==='Pineapple').harvests,0);
const spring=fishPlan(data,{...base,season:'Spring',day:14,weather:'sunny'});const late=fishPlan(data,{...base,season:'Spring',day:15,weather:'sunny'});
assert(spring.find(f=>f.name==='Monkfish').routes.some(r=>r.key==='Monkfish'));assert(!late.find(f=>f.name==='Monkfish').routes.some(r=>r.key==='Monkfish'));assert(late.find(f=>f.name==='Monkfish').routes.some(r=>r.key==='Monkfish_DeepForest'));
assert(fishPlan(data,{...base,neededOnly:true}).every(f=>f.goals.length));
assert(cropPlan(data,{...base,rank:0}).find(c=>c.name==='Pineapple').available===false);
// Execute the page's actual inline script with DOM controls to verify default and change entry points.
const html=fs.readFileSync(path.join(pages,'planner.html'),'utf8');const script=html.match(/<script>([\s\S]*)<\/script>/)[1];
const elements={};const ids=['year','season','day','weather','time','rank','needed','reset','context','stats','priorities','planting','fishRows','cropRows'];
for(const id of ids)elements[id]={value:'',checked:false,innerHTML:'',textContent:'',listeners:{},addEventListener(type,fn){this.listeners[type]=fn;}};
const context=vm.createContext({document:{getElementById:id=>elements[id]}});vm.runInContext(script,context);
assert.equal(elements.day.value,9);assert.equal(elements.season.value,'Summer');assert.equal(elements.year.value,3);assert(elements.fishRows.innerHTML.includes('<tr>'));assert(elements.cropRows.innerHTML.includes('Pineapple'));
const old=elements.fishRows.innerHTML;elements.season.value='Winter';elements.season.listeners.change();assert.notEqual(elements.fishRows.innerHTML,old);
elements.day.value=28;elements.day.listeners.change();assert(elements.planting.innerHTML.includes('No purchasable crop'));
elements.reset.listeners.click();assert.equal(elements.day.value,9);assert.equal(elements.season.value,'Summer');
assert(!html.includes('__DATA__'));assert(html.includes('href="index.html"'));
console.log('PASS: save defaults, interactive change/reset paths, seasonal/weather filtering, Monkfish date boundary, crop profits/replanting, rank locks and day-28 behavior.');
console.log('Saved day:',current.length,'fish; best crop:',crops.find(c=>c.available&&c.harvests).name);
