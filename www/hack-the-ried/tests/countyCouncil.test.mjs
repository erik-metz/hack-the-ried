import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import { createRequire } from 'node:module';
import { renderToStaticMarkup } from 'react-dom/server';
import ts from 'typescript';
const require=createRequire(import.meta.url);
const source=fs.readFileSync(new URL('../app/components/CountyCouncil.tsx',import.meta.url),'utf8');
function render(data){
 const context={exports:{},Date,Object,require};
 vm.runInNewContext(ts.transpileModule(source,{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022,jsx:ts.JsxEmit.ReactJSX}}).outputText,context);
 return renderToStaticMarkup(context.exports.default({data,now:new Date('2026-12-21T12:00:00Z')}));
}
const portal='https://sessionnet.owl-it.de/kreis-bergstrasse/bi/';
const data={body:'Kreis Bergstraße',portal_url:portal+'info.asp',generated_at:'2026-12-21T11:00:00Z',
 council:{name:'Kreistag',seats:3,members:[{name:'A',party:'CDU',group:'CDU-Fraktion',function:null},{name:'B',party:'CDU',group:'CDU-Fraktion',function:null},{name:'C',party:'SPD',group:'SPD-Fraktion',function:null}]},
 sessions:[
  {id:'5816',body:'Kreistag',date:'2026-11-16',start:'2026-11-16T15:00:00+01:00',end:null,place:'Heppenheim',status:'held',public:true,url:portal+'si0057.asp?__ksinr=5816',documents:[{title:'Einladung',kind:'Einladung',url:portal+'getfile.asp?id=1&type=do'}],
   agenda:[{number:'4',title:'Informationsforum AKW Biblis',decision:'erledigt',vote:null,proposal:{number:'20-0300',url:portal+'vo0050.asp?__kvonr=1'},documents:[],municipalities:['Biblis']},{number:'5',title:'Haushalt 2027',decision:'Beschluss gefasst',vote:'Ja: 0, Nein: 0, Enthaltung: 4',proposal:null,documents:[],municipalities:[]}]},
  {id:null,body:'Kreistag',date:'2027-04-26',start:'2027-04-26T16:00:00+02:00',end:null,place:null,status:'planned',public:true,url:null,documents:[],agenda:[]},
  {id:null,body:'Kreisausschuss',date:'2027-01-18',start:'2027-01-18T16:00:00+01:00',end:null,place:null,status:'planned',public:false,url:null,documents:[],agenda:[]}],
 current_proposals:[{id:'28030',title:'Haushaltssatzung 2027',url:portal+'vo0050.asp?__kvonr=28030',documents:[],municipalities:[]}],
 county_law:[{title:'Hauptsatzung',kind:'Kreisrecht',url:portal+'getfile.asp?id=2&type=do'}]};
test('regional mentions, decisions, upcoming sessions and seats are rendered from the publication',()=>{
 const html=render(data);
 assert.match(html,/Betrifft das Ried/);
 assert.match(html,/Biblis · Kreistag/);
 assert.match(html,/Beschluss: Beschluss gefasst · Abstimmung: Ja: 0, Nein: 0, Enthaltung: 4/);
 assert.ok(html.indexOf('18.01.2027')<html.indexOf('26.04.2027'));
 assert.match(html,/Kreisausschuss<span[^>]*> \(nicht öffentlich\)/);
 assert.match(html,/Ort noch nicht veröffentlicht/);
 assert.match(html,/Kreistag: 3 Sitze/);
 assert.match(html,/CDU-Fraktion<\/span><span[^>]*>2/);
 assert.match(html,/Hauptsatzung/);
});
test('no invented regional relevance and an explicit unavailable state',()=>{
 const html=render({...data,sessions:data.sessions.map(s=>({...s,agenda:s.agenda.map(i=>({...i,municipalities:[]}))}))});
 assert.match(html,/derzeit nicht ausdrücklich genannt/);
 assert.match(render(null),/aktuell nicht verfügbar/);
});
