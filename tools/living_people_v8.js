// HORIZON_LIVING_PEOPLE_V8
// Deterministic fictional pedestrians; no photographic assets or personal data.
// skin, hair, jacket/shirt, trousers, hairstyle, outfit, body height, shoulder width, accessory
const npcProfiles=[
 ['#b98467','#2c2423','#3b536b','#35414c','short','jacket',1.80,1.03,'watch'],
 ['#dfb59b','#64402c','#a8785b','#424b58','bob','coat',1.66,.90,'bag'],
 ['#77513d','#252123','#4c7663','#373b49','curl','hoodie',1.84,1.13,'pack'],
 ['#c8a083','#3a2b25','#766582','#34394c','long','coat',1.72,.91,'glasses'],
 ['#94654c','#211f21','#e2d5bc','#6e6258','buzz','shirt',1.76,1.05,'watch'],
 ['#e2b896','#a17a45','#a04d47','#384354','bun','jacket',1.62,.87,'bag'],
 ['#ab7557','#49342d','#263b50','#484b4d','side','suit',1.87,1.08,'glasses'],
 ['#b38a73','#a7a19a','#6b7b76','#65584b','short','coat',1.71,1.03,'none'],
 ['#6b493b','#242026','#bd9b62','#35475c','bun','hoodie',1.69,.96,'pack'],
 ['#d1a181','#382c25','#477f83','#4b555b','cap','jacket',1.79,1.08,'none'],
 ['#e1c1a6','#795235','#76535f','#54484d','pony','shirt',1.74,.93,'watch'],
 ['#9c6b53','#392a22','#566378','#515c58','side','suit',1.83,.99,'case'],
 ['#c8a18d','#ba9164','#c4b7a4','#4c5f73','bob','jacket',1.65,.93,'bag'],
 ['#805b48','#231f20','#65704f','#49423c','buzz','shirt',1.77,1.18,'watch'],
 ['#d4ab91','#382c28','#293c48','#6e635d','cap','hoodie',1.82,1.06,'pack'],
 ['#a67861','#2f2423','#925f68','#434c57','long','coat',1.68,.93,'glasses']
].map((a,i)=>({id:i,skin:a[0],hair:a[1],top:a[2],pants:a[3],hairStyle:a[4],outfit:a[5],height:a[6],width:a[7],extra:a[8]}));
const npcCPUMeshes=new Map();
const npcCacheLimits=[72,36,20];
function trimNpcCache(cache,lod,dispose){const tail=':'+lod,keys=[...cache.keys()].filter(k=>k.endsWith(tail));while(keys.length>npcCacheLimits[lod]){const k=keys.shift();if(dispose)dispose(cache.get(k));cache.delete(k);}}
const NPC_WALK_FRAMES=12;
function npcProfile(id){return npcProfiles[((Number(id)||0)%npcProfiles.length+npcProfiles.length)%npcProfiles.length]||npcProfiles[0];}
function npcShade(c,k){return c.map(v=>clamp(v*k,0,1));}
// Tapered, rounded garment surface with continuous normals across the sections.
function npcRings(g,rows,col,mat,seg){
 const point=(j,i)=>{const [y,rx,rz,z]=rows[j],a=i*Math.PI*2/seg;return [rx*Math.cos(a),y,z+rz*Math.sin(a)]};
 for(let j=0;j<rows.length-1;j++)for(let i=0;i<seg;i++){
  const n=(k,t)=>{const a=t*Math.PI*2/seg,prev=rows[Math.max(0,k-1)],next=rows[Math.min(rows.length-1,k+1)],r=rows[k],dy=next[0]-prev[0]||1;
    return unit([Math.cos(a)/Math.max(.002,r[1]),-(Math.cos(a)**2*(next[1]-prev[1])/Math.max(.002,r[1])+Math.sin(a)**2*(next[2]-prev[2])/Math.max(.002,r[2])+Math.sin(a)*(next[3]-prev[3])/Math.max(.002,r[2]))/dy,Math.sin(a)/Math.max(.002,r[2])]);};
  const a=point(j,i),b=point(j+1,i),c=point(j+1,i+1),d=point(j,i+1),na=n(j,i),nb=n(j+1,i),nc=n(j+1,i+1),nd=n(j,i+1);
  g.tri(a,b,c,col,mat,na,nb,nc);g.tri(a,c,d,col,mat,na,nc,nd);
 }
}
function livingHumanGeometry(style,phase,lod=2,state='walk'){
 const p=npcProfile(style),g=new Geo(),skin=C(p.skin),hair=C(p.hair),top=C(p.top),pants=C(p.pants),shoe=C(p.outfit==='suit'?'#302d2c':'#363b40'),trim=npcShade(top,.65),lining=npcShade(top,1.16);
 const high=lod===2,medium=lod===1,seg=high?14:medium?9:6,rings=high?9:medium?6:4;
 const walking=state==='walk'||state==='retreat',guard=state==='guard',idle=state==='idle',s=walking?Math.sin(phase):0,bob=walking?Math.abs(s)*.020:0,hip=.875+bob,shoulder=1.36+bob;
 const E=(x,y,z,rx,ry,rz,col,mat=MAT.fabric,n=seg,m=rings)=>g.ellipsoid(x,y,z,rx,ry,rz,col,mat,n,m);
 const T=(a,b,r1,r2,col,mat=MAT.fabric,n=seg)=>g.tube(a,b,r1,r2,col,mat,n);
 const B=(x,y,z,w,h,d,col,mat=MAT.fabric)=>g.box(x,y,z,w,h,d,col,mat);
 // Rounded, shaped ribcage and waist instead of a single ball or cuboid torso.
 const coat=p.outfit==='coat',jacket=p.outfit==='jacket'||p.outfit==='suit',hood=p.outfit==='hoodie';
 npcRings(g,[[hip-.08,.135,.085,0],[hip+.015,.181,.115,0],[1.02+bob,.166,.108,0],[1.20+bob,.197,.133,.008],[1.32+bob,.213,.118,0],[1.405+bob,.147,.090,0],[1.43+bob,.063,.060,0]],top,MAT.fabric,seg);
 E(0,hip-.03,0,.166,.127,.113,pants,MAT.fabric);
 if(coat)npcRings(g,[[.68+bob,.184,.112,0],[.79+bob,.186,.123,0],[.94+bob,.178,.119,0],[1.03+bob,.169,.11,0]],top,MAT.fabric,seg);
 T([0,1.41+bob,0],[0,1.505+bob,.004],.065,.057,skin,MAT.skin,seg);
 // Collar, seam, lapels and waist details at nearby distances.
 if(lod>0){
  if(jacket||coat){const y=1.36+bob;for(const q of [-1,1]){
    const a=[q*.060,y,.079],b=[q*.145,y-.035,.108],c=[q*.055,y-.24,.137];g.tri(a,b,c,lining,MAT.fabric);g.tri(c,b,a,lining,MAT.fabric);
    B(q*.108,1.04+bob,.112,.102,.018,.015,trim);
  }B(0,1.08+bob,.139,.014,.25,.012,trim);
  if(p.outfit==='suit'){g.tri([-.052,y,.089],[.052,y,.089],[0,y-.21,.145],C('#eee8db'),MAT.fabric);T([0,y-.045,.113],[0,y-.19,.149],.019,.022,C('#80614c'),MAT.fabric,6);}
  }else if(hood){E(0,1.365+bob,-.088,.115,.095,.082,trim);for(const q of [-1,1])T([q*.038,1.37+bob,.111],[q*.055,1.23+bob,.146],.006,.006,C('#d5cbb6'),MAT.fabric,5);}
  else{B(0,1.22+bob,.14,.012,.22,.012,trim);B(-.105,1.25+bob,.123,.085,.075,.018,lining);}
  if(high){for(let i=0;i<3;i++)E(0,1.25+bob-i*.081,.148,.009,.009,.006,trim,MAT.solid,6,4);}
 }
 // Sculpted head: jaw, cheekbones, chin, skull and a slightly forward face.
 const h=1.60+bob;
 npcRings(g,[[h-.143,.025,.030,.025],[h-.121,.067,.073,.025],[h-.085,.095,.092,.012],[h-.02,.108,.104,.005],[h+.045,.112,.110,.001],[h+.105,.096,.092,-.004],[h+.14,.047,.045,-.010],[h+.152,.003,.003,-.01]],skin,MAT.skin,high?20:medium?12:8);
 for(const q of [-1,1]){E(q*.108,h-.018,0,.023,.041,.026,skin,MAT.skin,high?9:6,high?6:4);if(high)E(q*.118,h-.018,.013,.009,.023,.012,npcShade(skin,.78),MAT.skin,8,5);}
 if(lod>0){
  const white=C('#ede8df'),iris=C(style%3===0?'#45646a':style%3===1?'#4b392a':'#333b42'),brow=npcShade(hair,.86);
  for(const q of [-1,1]){
   const x=q*.044,eye=h+.026;
   E(x,eye,.102,.026,.014,.016,npcShade(skin,.78),MAT.skin,high?12:7,5);
   E(x,eye,.113,.021,.009,.009,white,MAT.skin,high?12:7,5);
   E(x,eye,.121,.009,.009,.004,iris,MAT.solid,high?10:6,5);
   if(high){E(x,eye,.124,.004,.004,.002,C('#16181b'),MAT.solid,7,4);E(x-.003,eye+.003,.126,.002,.002,.0015,C('#fff9ef'),MAT.light,6,3);T([x-q*.021,eye+.034,.108],[x+q*.021,eye+.029,.109],.005,.004,brow,MAT.hair,6);}
  }
  E(0,h-.001,.115,.017,.034,.020,skin,MAT.skin,high?13:8,high?8:5);
  E(0,h-.022,.131,.022,.017,.018,skin,MAT.skin,high?12:7,6);
  E(0,h-.064,.100,.039,.010,.015,npcShade(skin,.72),MAT.skin,high?14:8,5);
  if(high){E(0,h-.058,.108,.031,.006,.008,npcShade(skin,.87),MAT.skin,10,5);for(const q of [-1,1])E(q*.014,h-.030,.139,.006,.004,.004,npcShade(skin,.65),MAT.skin,7,4);}
  if(p.extra==='glasses'){const frame=C('#343638');for(const q of [-1,1]){
    const x=q*.044,y=h+.026;for(let i=0;i<10;i++){const a=i*Math.PI/5,b=(i+1)*Math.PI/5;T([x+.035*Math.cos(a),y+.021*Math.sin(a),.129],[x+.035*Math.cos(b),y+.021*Math.sin(b),.129],.0035,.0035,frame,MAT.metal,5);}
    T([q*.078,y,.129],[q*.112,y,-.004],.003,.003,frame,MAT.metal,5);
  }T([-.01,h+.028,.130],[.01,h+.028,.130],.004,.004,frame,MAT.metal,5);}
  if(high&&[0,6,11,13].includes(p.id)){E(0,h-.104,.047,.062,.039,.061,npcShade(hair,1.12),MAT.hair,12,6);E(0,h-.041,.112,.034,.007,.006,hair,MAT.hair,10,4);}
 }
 // Original hair silhouettes, including textured curls, ponytail, bun, bob and cap.
 const hairSeg=high?15:medium?10:7;
 E(0,h+.098,-.019,.116,p.hairStyle==='buzz'?.056:.075,.112,hair,MAT.hair,hairSeg,high?8:5);
 if(p.hairStyle==='side')E(-.04,h+.13,.023,.09,.045,.082,hair,MAT.hair,hairSeg,5);
 if(p.hairStyle==='bob'||p.hairStyle==='long'||p.hairStyle==='pony'){for(const q of [-1,1])E(q*.09,h-.005,-.039,.039,p.hairStyle==='long'?.146:.096,.074,hair,MAT.hair,hairSeg,6);E(0,h-.021,-.088,.10,p.hairStyle==='long'?.155:.095,.044,hair,MAT.hair,hairSeg,6);}
 if(p.hairStyle==='bun')E(0,h+.10,-.11,.067,.069,.065,hair,MAT.hair,hairSeg,6);
 if(p.hairStyle==='pony')E(0,h-.10,-.13,.042,.13,.046,hair,MAT.hair,hairSeg,6);
 if(p.hairStyle==='curl'&&lod>0){for(let i=0;i<(high?14:7);i++){const a=i*2.399;E(.087*Math.cos(a),h+.11+.027*Math.sin(i*1.8),-.02+.079*Math.sin(a),.040,.035,.039,npcShade(hair,1+(i%3)*.075),MAT.hair,7,5);}}
 if(p.hairStyle==='cap'){E(0,h+.111,-.012,.124,.069,.124,top,MAT.fabric,hairSeg,5);E(0,h+.067,.105,.113,.012,.092,trim,MAT.fabric,hairSeg,4);}
 // Two-segment leg and arm poses. Foot height follows alternating swing arcs.
 for(const q of [-1,1]){
   const swing=s*q,legZ=.255*swing,air=walking?Math.max(0,-Math.cos(phase+(q>0?Math.PI:0)))*.09:0;
   const H=[q*.090,hip,0],A=[q*.094,.085+air,legZ],dy=A[1]-H[1],dz=A[2]-H[2],d=Math.hypot(dy,dz),uy=dy/(d||1),uz=dz/(d||1),along=d*.51,bend=Math.sqrt(Math.max(0,.415*.415-along*along));
   const K=[q*.093,H[1]+uy*along+uz*bend,H[2]+uz*along-uy*bend];
   T(H,K,.079,.062,pants);E(K[0],K[1],K[2],.063,.066,.062,pants);T(K,A,.061,.044,pants);
   E(A[0],A[1]-.026,A[2]+.053,.068,.050,.123,shoe,MAT.fabric,seg,5);E(A[0],A[1]-.058,A[2]+.052,.069,.014,.122,C('#b6b4ad'),MAT.rubber,seg,4);
   if(high&&p.outfit!=='suit')for(let i=0;i<3;i++)B(A[0],A[1]+.011,A[2]+.055+i*.021,.064,.006,.009,C('#d1c9b8'));
   const swingArm=-swing*.16;
   const S=[q*.192,shoulder,0],J=[q*.236,1.108+bob,swingArm*.7+(guard?.085:0)],W=[q*.244,guard?1.30+bob:.88+bob+(idle?.007:0),guard?.22:swingArm+.025];
   E(S[0],S[1]-.02,S[2],.064,.079,.067,top);T(S,J,.065,.050,top);E(J[0],J[1],J[2],.050,.052,.050,top);
   const sleeve=p.outfit==='shirt'?lerp(.25,.35,(style%3)/2):.87,mid=J.map((n,i)=>lerp(n,W[i],sleeve));
   T(J,mid,.049,.039,top);T(mid,W,.037,.028,skin,MAT.skin,seg);
   E(W[0],W[1]-.038,W[2],.035,.049,.028,skin,MAT.skin,seg,5);
   if(high){E(W[0]-q*.028,W[1]-.025,W[2]+.012,.011,.023,.014,skin,MAT.skin,8,5);for(let f=0;f<3;f++)T([W[0]+q*(.014-f*.012),W[1]-.054,W[2]],[W[0]+q*(.014-f*.012),W[1]-.075,W[2]+.006],.008,.007,skin,MAT.skin,6);}
   if(p.extra==='watch'&&q===-1&&lod>0){E(W[0],W[1]+.008,W[2],.038,.014,.038,C('#3e4144'),MAT.metal,9,4);B(W[0],W[1]+.01,W[2]+.039,.034,.026,.008,C('#b5c4be'),MAT.metal);}
   if(p.extra==='case'&&q===1){E(W[0]+.035,W[1]-.20,W[2],.067,.17,.175,C('#4b3b32'),MAT.fabric,seg,6);T([W[0],W[1]-.04,W[2]],[W[0]+.035,W[1]-.065,W[2]],.014,.014,C('#2c2827'),MAT.fabric,6);}
 }
 if(p.extra==='pack'){E(0,1.16+bob,-.177,.158,.208,.105,C('#414952'),MAT.fabric,seg,rings);if(lod>0)for(const q of [-1,1])T([q*.118,1.36+bob,.062],[q*.119,1.03+bob,.122],.019,.017,C('#343b43'),MAT.fabric,7);}
 if(p.extra==='bag'){E(-.22,.97+bob,-.021,.076,.136,.137,C('#705b48'),MAT.fabric,seg,6);if(lod>0)T([-.15,1.40+bob,.048],[-.22,1.10+bob,.039],.013,.013,C('#705b48'),MAT.fabric,7);}
 // Individual heights and body builds preserve the mesh's planted feet.
 const scale=p.height/1.77;
 for(let i=0;i<g.v.length;i+=12){g.v[i]*=p.width*scale;g.v[i+1]*=scale;g.v[i+2]*=scale;const n=unit([g.v[i+3]/p.width,g.v[i+4],g.v[i+5]]);g.v[i+3]=n[0];g.v[i+4]=n[1];g.v[i+5]=n[2];}
 return g;
}
function npcMeshKey(style,pose,lod){return style+':'+pose+':'+lod;}
function npcPose(person,lod){
 if(person.reactionT>2.15)return 13;
 if(person.npcIdle)return 12;
 const p=((Math.round(person.walk/(Math.PI*2)*NPC_WALK_FRAMES)%NPC_WALK_FRAMES)+NPC_WALK_FRAMES)%NPC_WALK_FRAMES;
 const step=lod===2?1:lod===1?2:3;return Math.round(p/step)*step%NPC_WALK_FRAMES;
}
function npcMesh(style,pose,lod){
 const key=npcMeshKey(style,pose,lod);let g=npcCPUMeshes.get(key);
 if(g){npcCPUMeshes.delete(key);npcCPUMeshes.set(key,g);return g;}
 g=livingHumanGeometry(style,pose>=12?0:pose*Math.PI*2/NPC_WALK_FRAMES,lod,pose===13?'guard':pose===12?'idle':'walk');
 g.v=new Float32Array(g.v);npcCPUMeshes.set(key,g);
 trimNpcCache(npcCPUMeshes,lod);
 return g;
}
function npcGpuMesh(actors,style,pose,lod){
 const key=npcMeshKey(style,pose,lod),cache=actors.npcCache;let mesh=cache.get(key);
 if(mesh){cache.delete(key);cache.set(key,mesh);return mesh;}
 mesh=bufGeo(npcMesh(style,pose,lod));cache.set(key,mesh);
 trimNpcCache(cache,lod,m=>gl.deleteBuffer(m.b));
 return mesh;
}
function initLivingPeople(){
 for(let i=0;i<people.length;i++){const p=people[i];p.style=((i*7+Math.floor(p.phase*19))%npcProfiles.length+npcProfiles.length)%npcProfiles.length;p.npcPhase=(p.phase||0);p.npcTravel=null;p.npcIdle=false;}
}
function npcWalkable(x,z){
 if(!landAllowed(x,z)||nearStructures(x,z,.22))return false;
 if(originalCity(x,z))for(const c of colliders)if(x+.2>c.minX&&x-.2<c.maxX&&z+.2>c.minZ&&z-.2<c.maxZ)return false;
 return true;
}
function npcTurn(a,b,dt){let d=Math.atan2(Math.sin(b-a),Math.cos(b-a));return a+d*Math.min(1,dt*7);}
function stepLivingPerson(p,dt){
 const dx=p.b[0]-p.a[0],dz=p.b[1]-p.a[1],len=Math.hypot(dx,dz)||1;
 if(p.npcTravel==null){p.npcTravel=((p.phase+worldTime*p.rate)%(2*len)+2*len)%(2*len);const f=p.npcTravel<len?p.npcTravel/len:2-p.npcTravel/len;p.x=lerp(p.a[0],p.b[0],f);p.z=lerp(p.a[1],p.b[1],f);p.walk=p.npcPhase||0;}
 const distance=Math.hypot(p.x-player.x,p.z-player.z),local=distance<120;
 let idle=onFoot&&!insideShop&&distance<1.7;
 let reacting=p.reactionT>0;
 if(reacting){
   p.reactionT=Math.max(0,p.reactionT-dt);const nx=p.x+(p.reactionX||0)*dt*1.5,nz=p.z+(p.reactionZ||0)*dt*1.5;
   if(!local||npcWalkable(nx,nz)){p.x=nx;p.z=nz;p.walk+=dt*8;}
   p.yaw=npcTurn(p.yaw,Math.atan2(p.reactionX||0,p.reactionZ||1),dt);p.npcIdle=false;
 }else if(idle){
   p.npcIdle=true;p.yaw=npcTurn(p.yaw,Math.atan2(player.x-p.x,player.z-p.z),dt);
 }else{
   const pause=local&&Math.sin(worldTime*.31+p.npcPhase*.13)>.982;
   if(!pause)p.npcTravel=(p.npcTravel+Math.max(0,dt)*p.rate)%(2*len);
   const forward=p.npcTravel<len,f=forward?p.npcTravel/len:2-p.npcTravel/len,tx=lerp(p.a[0],p.b[0],f),tz=lerp(p.a[1],p.b[1],f);
   const vx=tx-p.x,vz=tz-p.z,d=Math.hypot(vx,vz),amount=Math.min(d,dt*p.rate*1.4),nx=p.x+(d?vx/d*amount:0),nz=p.z+(d?vz/d*amount:0);
   if(d>.005&&(!local||npcWalkable(nx,nz)||!npcWalkable(p.x,p.z))){p.x=nx;p.z=nz;p.yaw=npcTurn(p.yaw,Math.atan2(vx,vz),dt);p.walk+=amount*8.8;p.npcIdle=false;}
   else{p.npcIdle=true;if(local&&d>.4&&!pause)p.npcTravel=(2*len-p.npcTravel)%(2*len);}
 }
 if(!onFoot&&distance<2.3){player.vx*=.35;player.vz*=.35;notifyWorld('Pedestrian nearby — slow down',1.2);}
}
function visibleLivingPeople(cam,limit){
 const fx=cam.tx-cam.x,fz=cam.tz-cam.z,fl=Math.hypot(fx,fz)||1;
 return people.map(p=>({p,d:Math.hypot(p.x-cam.x,p.z-cam.z)})).filter(o=>o.d<=limit&&((o.p.x-cam.x)*fx+(o.p.z-cam.z)*fz)/fl>-3&&!waterInfo(o.p.x,o.p.z)).sort((a,b)=>a.d-b.d);
}
function drawLivingPeopleWeb(program,actors,cam,near,shadow){
 const quality=effectiveQuality(),visible=visibleLivingPeople(cam,near).slice(0,shadow?48:quality==='low'?28:quality==='medium'?40:60);for(const {p,d} of visible){
   const lod=shadow?0:d<14&&quality!=='low'?2:d<(quality==='low'?22:42)?1:0;
   const pose=npcPose(p,lod),y=originalCity(p.x,p.z)?Math.max(.16,groundY(p.x,p.z)):groundY(p.x,p.z);
   drawObject(program,npcGpuMesh(actors,p.style,pose,lod),[p.x,y+.012,p.z],p.yaw,[1,1,1],0,p.reactionT>2.15?-.14:0,0);
 }
}
function drawLivingPeopleSoftware(cam,env,pushRegionPoly){
 const low=effectiveQuality()==='low',visible=visibleLivingPeople(cam,low?65:95).slice(0,low?14:24);
 for(let idx=0;idx<visible.length;idx++){
  const {p,d}=visible[idx],lod=d<12&&idx<(low?1:3)?2:d<27&&idx<7?1:0,v=npcMesh(p.style,npcPose(p,lod),lod).v,co=Math.cos(p.yaw),si=Math.sin(p.yaw),y=originalCity(p.x,p.z)?Math.max(.16,groundY(p.x,p.z)):groundY(p.x,p.z),L=env.lightDir;
  for(let k=0;k<v.length;k+=36){
   const nx=(v[k+3]+v[k+15]+v[k+27])/3,ny=(v[k+4]+v[k+16]+v[k+28])/3,nz=(v[k+5]+v[k+17]+v[k+29])/3,Nx=nx*co+nz*si,Nz=-nx*si+nz*co;
   const X=p.x+v[k]*co+v[k+2]*si,Y=y+v[k+1],Z=p.z-v[k]*si+v[k+2]*co;
   if(Nx*(cam.x-X)+ny*(cam.y-Y)+Nz*(cam.z-Z)<-.03)continue;
   const vertices=[];for(let j=0;j<3;j++){const i=k+j*12;vertices.push([p.x+v[i]*co+v[i+2]*si,y+v[i+1],p.z-v[i]*si+v[i+2]*co]);}
   const light=.74+.39*Math.max(0,Nx*L[0]+ny*L[1]+Nz*L[2])+.08*Math.max(0,ny);
   pushRegionPoly(vertices,[v[k+6]*light,v[k+7]*light,v[k+8]*light],0);
  }
 }
}
