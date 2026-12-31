#!/usr/bin/env python3
"""Test Living People anatomy, pose variation, rendering and crowd behavior."""
import pathlib,re,shutil,subprocess,tempfile,sys
root=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "source")
chrome=next((shutil.which(c) for c in ("google-chrome","google-chrome-stable","chromium","chromium-browser") if shutil.which(c)),None)
if not chrome:raise RuntimeError("Chromium missing")
checks=r"""
 const assert=(v,msg)=>{if(!v)throw Error(msg);};
 try{
  assert(npcProfiles.length===16&&new Set(people.map(p=>p.style)).size===16,'16 varied character profiles in the crowd');
  assert(new Set(npcProfiles.map(p=>p.hairStyle)).size>=8&&new Set(npcProfiles.map(p=>p.outfit)).size>=5,'Hair and clothing variety');
  const counts=[];
  for(let style=0;style<16;style++){
   const meshes=[0,1,2].map(lod=>livingHumanGeometry(style,1.2,lod));
   for(const g of meshes){
    assert(g.v.length%36===0&&g.v.every(Number.isFinite),'Finite mesh '+style);
    let min=Infinity,max=-Infinity;for(let k=0;k<g.v.length;k+=12){min=Math.min(min,g.v[k+1]);max=Math.max(max,g.v[k+1]);}
    assert(min>-.08&&min<.13&&max>1.45&&max<2.15,'Human bounds '+style);
   }
   assert(meshes[0].v.length<meshes[1].v.length&&meshes[1].v.length<meshes[2].v.length,'Three geometry LODs');
   counts.push(meshes[2].v.length/36);
  }
  const m0=npcMesh(0,0,2),m1=npcMesh(0,3,2),m2=npcMesh(0,12,2),m3=npcMesh(0,13,2);
  assert(m0.v.some((v,i)=>v!==m1.v[i])&&m2.v.some((v,i)=>v!==m3.v[i]),'Walk cycle and reaction pose geometry differ');
  assert(npcMesh(0,0,2)===m0,'Mesh caching');
  for(let i=0;i<16;i++)for(let j=0;j<12;j++)npcMesh(i,j,0);
  assert([...npcCPUMeshes.keys()].filter(k=>k.endsWith(':0')).length<=npcCacheLimits[0],'Bounded low detail cache');
  setGameState('playing');onFoot=true;cityRide=null;player.x=0;player.z=24;player.y=walkGround(0,24)+.7;
  const p={a:[8.6,12],b:[8.6,64],x:8.6,z:30,rate:1.25,phase:0,npcPhase:0,npcTravel:18,yaw:0,walk:0,style:0};
  assert(npcWalkable(p.x,p.z),'Test sidewalk clear');
  stepLivingPerson(p,.2);assert(p.z>30&&p.walk>0&&!p.npcIdle,'Walk animation follows real motion');
  player.x=p.x;player.z=p.z+.9;const x=p.x,z=p.z,w=p.walk,route=p.npcTravel;stepLivingPerson(p,.2);
  assert(p.npcIdle&&p.x===x&&p.z===z&&p.walk===w&&p.npcTravel===route&&npcPose(p,2)===12,'NPC stops rather than sliding near the player');
  p.reactionT=2.5;p.reactionX=0;p.reactionZ=-1;stepLivingPerson(p,.1);
  assert(p.reactionT<2.5&&p.z<z&&npcPose(p,2)===13,'NPC recoils with a distinct pose');
  // Render real crowd geometry through the software projection callback.
  const list=people.slice();people.length=0;people.push({...p,x:0,z:30,yaw:Math.PI,style:6,reactionT:0,npcIdle:true});
  const cam={x:0,y:1.6,z:26,tx:0,ty:1.6,tz:30};let polys=0;
  drawLivingPeopleSoftware(cam,getDayEnv(),(pts,c)=>{assert(pts.every(v=>v.every(Number.isFinite))&&c.every(Number.isFinite),'NPC projected triangle');polys++;});
  assert(polys>100,'Detailed NPC draws in software');
  people.length=0;people.push(...list);
  const out=document.createElement('pre');out.id='npcSmoke';out.textContent='LIVING_PEOPLE_PASS';document.body.append(out);
  console.log('NPC_HIGH_DETAIL_TRIANGLES',Math.min(...counts),Math.max(...counts));
 }catch(e){const out=document.createElement('pre');out.id='npcSmoke';out.textContent='LIVING_PEOPLE_FAIL '+e.message+' '+e.stack;document.body.append(out);}
"""
for rel in ("web/index.html","web/pc.html"):
 s=(root/rel).read_text(encoding="utf-8").replace("setRendererMode(save.rendererPref || 'auto');","save.quality='low';setRendererMode('canvas2d');",1)
 i=s.rfind("  requestAnimationFrame(frame);")
 if i<0:raise RuntimeError("Missing frame marker")
 s=s[:i]+checks+s[i:].replace("  requestAnimationFrame(frame);","",1)
 with tempfile.TemporaryDirectory() as d:
  p=pathlib.Path(d)/"test.html";p.write_text(s,encoding="utf-8")
  cmd=[chrome,"--headless","--no-sandbox","--disable-gpu","--disable-dev-shm-usage","--no-first-run","--user-data-dir="+d+"/profile","--allow-file-access-from-files","--virtual-time-budget=3500","--dump-dom",p.as_uri()]
  r=subprocess.run(cmd,capture_output=True,text=True,timeout=180)
  m=re.search(r'<pre id="npcSmoke">(.*?)</pre>',r.stdout,re.S)
  print(rel,m.group(1) if m else r.stderr[-2000:])
  if not m or m.group(1)!="LIVING_PEOPLE_PASS":raise RuntimeError("NPC test failed: "+rel)
