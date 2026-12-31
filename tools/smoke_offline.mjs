import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const listeners={},store=new Map();const base='https://example.test/Horizon-Drive/';
let offline=true,precache=[];
const scope={self:{location:{origin:'https://example.test'},registration:{scope:base},addEventListener:(n,f)=>listeners[n]=f,skipWaiting:async()=>{},clients:{claim:async()=>{}}},URL,fetch:async req=>{if(offline)throw Error('offline');return {ok:true,body:'NETWORK:'+req.url};},caches:{open:async()=>({addAll:async files=>{precache=files;for(const f of files)store.set(new URL(f,base).href,{body:f});},match:async req=>store.get(typeof req==='string'?new URL(req,base).href:req.url)}),keys:async()=>['horizon-drive-mobile-v3','horizon-drive-mobile-v4'],delete:async()=>true},Promise,Error};
vm.runInNewContext(fs.readFileSync('source/web/sw.js','utf8'),scope);
await new Promise((resolve,reject)=>listeners.install({waitUntil:p=>p.then(resolve,reject)}));
assert(precache.includes('./pc.html'));
assert(precache.includes('./index.html'));
function nav(path){let p;listeners.fetch({request:{method:'GET',mode:'navigate',url:new URL(path,base).href},respondWith:r=>p=r});return p;}
assert.equal((await nav('pc.html?edition=desktop')).body,'./pc.html');
assert.equal((await nav('index.html')).body,'./index.html');
assert.equal((await nav('')).body,'./index.html');
assert.equal(nav('unknown.html'),undefined);
offline=false;
assert.equal((await nav('pc.html')).body,'NETWORK:'+base+'pc.html');
assert(fs.readFileSync('source/web/pc.html','utf8').includes("navigator.serviceWorker.register('./sw.js')"));
console.log('OFFLINE_REGRESSION_PASS');
