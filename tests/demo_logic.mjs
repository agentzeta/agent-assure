import fs from 'node:fs';import vm from 'node:vm';
const html=fs.readFileSync('docs/index.html','utf8');const js=html.match(/<script>([\s\S]*)<\/script>/)[1];
class El{constructor(id){this.id=id;this.value=id==='payee'?'vendor-acme':id==='amount'?'6000':'';this.innerHTML='';this.textContent='';this.disabled=false;this.dataset={};}addEventListener(_e,f){this.listener=f}}
const ids=['stepno','steptitle','stepsay','next','reset','result','payee','amount','state','attempts','log','vbadge'];const els=Object.fromEntries(ids.map(x=>[x,new El(x)]));
const buttons=[];const document={getElementById:id=>els[id],querySelectorAll:()=>buttons};
const context={document,TextEncoder,console};vm.createContext(context);
vm.runInContext(js+`\nfor(let i=0;i<11;i++){steps[i][2]();si++;render()} globalThis.__result={verified,E,attempts};`,context);
if(context.__result.verified!==false)throw Error('tamper step must break verification');
if(context.__result.E.m.spent!==6000||context.__result.E.m.reserved!==0)throw Error('final accounting mismatch');
if(!context.__result.attempts.some(x=>!x.ok&&x.label.includes('changed payee')))throw Error('changed payee was not blocked');
console.log('11-step demo logic: OK');
