#!/usr/bin/env python3
"""New Year & Adventure update. Preserve all existing editions and saved data."""
import pathlib,re,sys,subprocess,tempfile
root=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "source")
paths=["web/index.html","web/pc.html","android/app/src/main/assets/game.html","ios/HorizonDrive/game.html"]
def upgrade(s):
    if "HORIZON_ADVENTURE_V5" in s:return s
    def rep(a,b):
        nonlocal s
        if a not in s:raise RuntimeError("Missing anchor: "+a[:140])
        s=s.replace(a,b,1)
    def before(a,b):rep(a,b+"\n"+a)
    before("  function buildWorld() {",r"""
  const LEISURE_PLOTS=[{id:'park',x:-120,z:120},{id:'themepark',x:120,z:120}];
  function inLeisurePlot(x,z,w=0,d=0){return LEISURE_PLOTS.some(p=>Math.abs(x-p.x)<29+w/2&&Math.abs(z-p.z)<29+d/2);}
  """)
    rep("  buildWorld();",r"""  buildWorld();
  // Reserve two complete pedestrian blocks without changing the procedural seed.
  for(let i=boxes.length-1;i>=0;i--){const b=boxes[i];if(!['ground','road','water','bridge','tunnel'].includes(b.kind)&&inLeisurePlot(b.x,b.z,b.w,b.d))boxes.splice(i,1);}
  for(let i=colliders.length-1;i>=0;i--){const c=colliders[i];if(inLeisurePlot((c.minX+c.maxX)/2,(c.minZ+c.maxZ)/2,c.maxX-c.minX,c.maxZ-c.minZ))colliders.splice(i,1);}
  """)
    rep("function validShopFootprint(x,z,w,d,city){","function validShopFootprint(x,z,w,d,city){\n    if(city&&inLeisurePlot(x,z,w+3,d+3))return false;")
    rep("itemIds:['outfitBlue','outfitSand','outfitBlack']","itemIds:['outfitBlue','outfitSand','outfitBlack','outfitEmerald','outfitWine','outfitIvory','outfitSlate','outfitPlum']")
    before("    sidearm:{name:",r"""    outfitEmerald:{name:'Emerald tailored suit',price:95,desc:'Deep green tailored eveningwear.',type:'clothing',tint:[.74,1.8,.92]},
    outfitWine:{name:'Burgundy tailored suit',price:110,desc:'Rich burgundy jacket and matching trousers.',type:'clothing',tint:[2.1,.63,.87]},
    outfitIvory:{name:'Ivory celebration suit',price:125,desc:'Light cream New Year formalwear.',type:'clothing',tint:[3.5,3.0,2.05]},
    outfitSlate:{name:'Slate grey business suit',price:90,desc:'Muted grey formalwear.',type:'clothing',tint:[1.45,1.35,1.18]},
    outfitPlum:{name:'Plum evening suit',price:105,desc:'Purple eveningwear with coordinated trousers.',type:'clothing',tint:[1.65,.85,1.65]},""")
    # Match trousers to jacket for new coordinated outfits.
    rep("place(parts.thigh[i],hip,Math.atan2(-(knee[2]-hip[2]),-(knee[1]-hip[1])));","place(parts.thigh[i],hip,Math.atan2(-(knee[2]-hip[2]),-(knee[1]-hip[1])),0,0,jacket);")
    rep("place(parts.shin[i],knee,Math.atan2(-(ankle[2]-knee[2]),-(ankle[1]-knee[1])));","place(parts.shin[i],knee,Math.atan2(-(ankle[2]-knee[2]),-(ankle[1]-knee[1])),0,0,jacket);")
    rep("for(const entry of specs)addShopSite(...entry);","for(const entry of specs)addShopSite(...entry);\n    const fashion=addShopSite('city-fashion','city','clothing',35,-65);if(fashion)fashion.name='City Threads Fashion Flagship';")
    rep("function initCityLife(){\n    const candidates=[];","function initCityLife(){\n    initLeisureSites();const candidates=[];")
    rep("for(const [id,name,sign,color,desc,x,z] of siteSpecs){","for(const [id,name,sign,color,desc,x,z] of siteSpecs){\n      if(id==='park')continue;")
    # Both the map and the phone use these destination records. Existing local
    # service, shop and apartment systems remain in place.
    rep("for(const s of citySites){const c=C(s.color),sn=Math.sin(s.yaw)","for(const s of citySites){if(s.leisure)continue;const c=C(s.color),sn=Math.sin(s.yaw)")
    rep("for(const s of citySites){if(Math.hypot(s.x-cam.x,s.z-cam.z)>160)continue;","for(const s of citySites){if(s.leisure||Math.hypot(s.x-cam.x,s.z-cam.z)>160)continue;")
    rep("for(const s of citySites)if(s.id!=='apartments'&&s.h>6","for(const s of citySites)if(!s.leisure&&s.id!=='apartments'&&s.h>6")
    rep("drawRegion(p,cam,env,shadow);drawShopWorld(p,cam,shadow);","drawRegion(p,cam,env,shadow);drawShopWorld(p,cam,shadow);drawLeisureWeb(p,cam,shadow);")
    rep("softwareCityGeometry(pushBox,cam,env);","softwareCityGeometry(pushBox,cam,env);drawLeisureSoftware(cam,pushRegionPoly,pushBox);")
    rep("function getCamera() {\n    if(cityRide?.state==='riding')","function getCamera() {\n    if(amusementRide)return amusementCamera();\n    if(cityRide?.state==='riding')")
    rep("function stepPhysics(dt) {","function stepPhysics(dt) {\n    if(amusementRide){worldTime+=dt;stepAmusementRide(dt);return;}")
    rep("function cityInteract(){if(gameState!=='playing'||cityRide?.state==='riding')return;","function cityInteract(){if(gameState!=='playing'||cityRide?.state==='riding')return;if(amusementRide){finishAmusementRide(false);return;}")
    rep("if(lifeInteract())return;const s=cityNear();","if(lifeInteract())return;if(leisureInteract())return;const s=cityNear();")
    rep("function toggleVehicle(){\n    if(gameState!=='playing')return;","function toggleVehicle(){\n    if(gameState!=='playing')return;if(amusementRide){finishAmusementRide(false);return;}")
    rep("function shopInteract(){","function shopInteract(){\n    if(amusementRide)return;")
    rep("function returnToDriving(){","function returnToDriving(){\n    if(amusementRide)finishAmusementRide(false);")
    rep("function resetLifePlus(){cancelFamilyCall();","function resetLifePlus(){if(amusementRide)finishAmusementRide(false);cancelFamilyCall();")
    rep("if(!onFoot||gameState!=='playing'||punchTime>=0||mealAnim||energy<2)return;","if(!onFoot||gameState!=='playing'||punchTime>=0||mealAnim||amusementRide||energy<2)return;")
    rep("function openPhone(page='home'){\n    if(gameState==='title')return;","function openPhone(page='home'){\n    if(amusementRide){notifyWorld('Finish or exit your ride first.',2);return;}if(gameState==='title')return;")
    rep("['Events','🎟','events','#f5a6d8']","['Events','🎟','events','#f5a6d8'],['Parks','🎡','parks','#f4c777'],['Clothes','👔','fashion','#d4c5f4']")
    rep("    }else if(page==='autos'){","    }else if(page==='parks'||page==='fashion'){renderAdventurePage(page,title,line,btn,pageTo);\n    }else if(page==='autos'){")
    rep("function serviceAction(id,action){const s=cityDestination(id);","function serviceAction(id,action){if(action==='parkapp'){navigatePhone('parks');return;}const s=cityDestination(id);")
    rep("  function updateCityHUD(){","  function updateCityHUD(){")
    rep("    hint.textContent=text;hint.classList.toggle('hidden',!text||gameState==='title');",
        """    if(amusementRide)text=amusementRide.spec.name+' · '+Math.max(0,Math.ceil(amusementRide.spec.duration-amusementRide.elapsed))+' s · Interact to exit';else if(!insideShop&&onFoot){const r=nearAmusementRide();if(r)text='K · Ride '+r.name+' · '+money(r.price);else if(Math.hypot(player.x+120,player.z-120)<27)text='CENTRAL GARDENS · K to relax in the park';}
    hint.textContent=text;hint.classList.toggle('hidden',!text||gameState==='title');""")
    rep("if(cityRide?.state==='riding'){document.getElementById('modeLabel').textContent='PASSENGER';","if(amusementRide){document.getElementById('modeLabel').textContent='THEME PARK RIDE';document.getElementById('gearVal').textContent='RIDE';}if(cityRide?.state==='riding'){document.getElementById('modeLabel').textContent='PASSENGER';")
    rep("for(const s of citySites)badge(s.x,s.y+s.h+.60,s.z,s.sign,s.color,65);","for(const s of citySites)badge(s.x,s.y+s.h+.60,s.z,s.sign,s.color,65);for(const r of adventureRides)badge(r.bx,2.8,r.bz,r.name.toUpperCase()+' · '+money(r.price),'#ffcf6e',65);")
    # A non-interactive welcome banner complements the real world sign.
    rep("  document.getElementById('startBtn').addEventListener('click',setQualityLabel);","  document.getElementById('startBtn').addEventListener('click',setQualityLabel);\n  document.getElementById('startBtn').addEventListener('click',showNewYearWelcome);")
    # Add a single shared module immediately before the main initialisation.
    before("// ---------------- INIT & MAIN LOOP ----------------",r"""
  // HORIZON_ADVENTURE_V5 - public gardens, original theme park and ride physics.
  const adventureRides=[
    {id:'wheel',name:'Skyview Wheel',x:103,z:111,bx:103,bz:100,radius:8,price:10,duration:32},
    {id:'coaster',name:'Comet Roller Coaster',x:137,z:115,bx:126,bz:101,price:18,duration:24},
    {id:'carousel',name:'Golden Carousel',x:104,z:137,bx:113,bz:137,price:6,duration:20}
  ];
  let amusementRide=null,leisureStatic=null,leisureGpu=null,leisureGpuOwner=null;
  function initLeisureSites(){
    citySites.push({id:'park',name:'Central Gardens',sign:'CENTRAL GARDENS',color:'#8ad5a3',desc:'Walkable public gardens · fountain, pond, benches and picnic paths',x:-120,z:120,dx:-120,dz:90,y:0,h:2,w:58,d:58,yaw:Math.PI,leisure:true},
      {id:'themepark',name:'Horizon Adventure Kingdom',sign:'ADVENTURE KINGDOM',color:'#f5bf62',desc:'Original castle-themed amusement park · Ferris wheel, roller coaster and carousel',x:120,z:120,dx:120,dz:90,y:0,h:3,w:58,d:58,yaw:Math.PI,leisure:true});
    // Only solid props and machinery get colliders; leave the grounds and gates walkable.
    const solid=(x,z,w,d,h=3)=>colliders.push({minX:x-w/2,maxX:x+w/2,minZ:z-d/2,maxZ:z+d/2,maxY:h});
    solid(-120,120,6.4,6.4,1);solid(-140,127,7.6,7.6,.3);solid(120,144,13,7,16);for(const x of [-9.1,9.1])solid(x,6,.75,.75,6);
    solid(103,111,16.8,5.4,19);solid(137,115,19.5,19.5,9);solid(104,137,12,12,7);
    for(const x of [-136,-104])for(const z of [105,135])solid(x,z,1,1,7);
    for(const x of [-131,-109])for(const z of [116,124])solid(x,z,2.5,.65,1);
    for(let i=0;i<8;i++){const x=-142+i*6.1;people.push({a:[x,95],b:[x,101],rate:.7+i*.035,phase:i*7,style:i%6,town:'city',x,z:96,yaw:0,walk:0});}
    for(let i=0;i<6;i++){const x=117+i*.85;people.push({a:[x,94],b:[x,136],rate:.8+i*.04,phase:i*6,style:i%6,town:'city',x,z:94,yaw:0,walk:0});}
  }
  function adventureRide(id){return adventureRides.find(r=>r.id===id);}
  function nearAmusementRide(){return adventureRides.find(r=>Math.hypot(player.x-r.bx,player.z-r.bz)<4.8);}
  function leisureInteract(){
    if(!onFoot||insideShop||cityRide?.state==='riding')return false;
    const r=nearAmusementRide();if(r){startAmusementRide(r.id);return true;}
    if(Math.hypot(player.x+120,player.z-120)<29){energy=Math.min(100,energy+18);lifeState().wellness=Math.min(100,lifeState().wellness+10);persistSave();notifyWorld('Relaxing in Central Gardens · energy and wellness restored.',4);return true;}
    if(Math.hypot(player.x-120,player.z-120)<34){openPhone('parks');return true;}return false;
  }
  function startAmusementRide(id){
    const r=adventureRide(id);
    if(!r||amusementRide||!onFoot||insideShop||cityRide||mealAnim||Math.hypot(player.x-r.bx,player.z-r.bz)>5){phoneNotice('Walk to the ride entrance first.');notifyWorld('Walk to the ride entrance on foot.',3);return false;}
    if(save.credits<r.price){phoneNotice('Not enough cash for the ride.');notifyWorld('Not enough cash for the ride.',3);return false;}
    closePhone();save.credits-=r.price;
    amusementRide={spec:r,elapsed:0,oldView:footView,oldYaw:player.yaw};footView='first';player.vx=player.vz=player.speed=0;resetAttack();footJump=footJumpV=footBlend=footRunBlend=0;smoothCamera=null;persistSave();updateModeUI();notifyWorld('Enjoy '+r.name+'! Interact to exit early.',4);return true;
  }
  function stepAmusementRide(dt){if(!amusementRide)return;amusementRide.elapsed+=dt;if(amusementRide.elapsed>=amusementRide.spec.duration)finishAmusementRide(true);}
  function finishAmusementRide(completed){
    if(!amusementRide)return false;const a=amusementRide,r=a.spec;amusementRide=null;
    player.x=r.bx;player.z=r.bz;player.y=walkGround(player.x,player.z)+.7;player.yaw=a.oldYaw;footCameraYaw=a.oldYaw;footView=a.oldView;player.vx=player.vz=player.speed=0;smoothCamera=null;updateModeUI();
    if(completed){const l=lifeState();l.wellness=Math.min(100,l.wellness+15);l.xp+=8;save.parkRides=(Number(save.parkRides)||0)+1;persistSave();}
    notifyWorld(completed?'Ride complete! +8 XP · wellness restored.':'You left the ride.',4);return true;
  }
  function coasterPoint(a){const r=adventureRides[1];return {x:r.x+8.4*Math.cos(a),z:r.z+8.7*Math.sin(a),y:3.6+2.3*Math.sin(a*2)+.85*Math.cos(a)};}
  function rideSeat(id,t,index=0){
    const r=adventureRide(id);
    if(id==='wheel'){const a=t*Math.PI*2/32+index*Math.PI/4;return {x:r.x+8*Math.sin(a),y:9.7-8*Math.cos(a),z:r.z,yaw:0};}
    if(id==='carousel'){const a=t*Math.PI*2/10+index*Math.PI/4;return {x:r.x+3.8*Math.sin(a),z:r.z+3.8*Math.cos(a),y:1.2+.36*Math.sin(a*3+t*2),yaw:a+Math.PI/2};}
    const a=t*Math.PI*2/24-index*.15,p=coasterPoint(a),q=coasterPoint(a+.025);return {...p,yaw:Math.atan2(q.x-p.x,q.z-p.z),pitch:Math.atan2(q.y-p.y,Math.hypot(q.x-p.x,q.z-p.z))};
  }
  function amusementCamera(){
    const r=amusementRide.spec,p=rideSeat(r.id,worldTime),next=r.id==='coaster'?rideSeat(r.id,worldTime+.30):null;
    const sy=Math.sin(p.yaw),cy=Math.cos(p.yaw);
    return {x:p.x,y:p.y+1.0,z:p.z,tx:next?next.x:p.x+sy*10,ty:next?next.y+1.0:p.y+.55,tz:next?next.z:p.z+cy*10};
  }
  function renderAdventurePage(page,title,line,btn,pageTo){
    if(page==='fashion'){
      title.textContent='City Threads';line('New Year formalwear and everyday tailoring','metroPhoneHero');
      const shop=shops.find(s=>s.id==='city-fashion')||shops.find(s=>s.type==='clothing'&&s.town==='city');
      if(shop){btn('Navigate to '+shop.name,()=>setCityPin(shop),'metroPrimary');if(onFoot&&!insideShop&&shopDistance(shop)<3.3)btn('Enter clothing shop',()=>{closePhone();enterShop(shop);},'metroPrimary');}
      for(const id of SHOP_TYPES.clothing.itemIds){const g=GOODS[id];line(g.name+' · '+money(g.price)+(shopOwned(id)?' · Owned':''));}
      btn('Open my wardrobe',()=>{closePhone();openShopPanel('inventory');});return;
    }
    title.textContent='Parks & Rides';line('Horizon Adventure Kingdom','metroPhoneHero');line('Free entry · Pay only for individual rides. Walk to each ride entrance to board.');
    const s=cityDestination('themepark');if(s)btn('Navigate to Adventure Kingdom',()=>setCityPin(s),'metroPrimary');
    for(const r of adventureRides){line(r.name+' · '+money(r.price)+' · '+r.duration+' sec');btn('Find '+r.name,()=>setCityPin({id:r.id,name:r.name,dx:r.bx,dz:r.bz,color:'#ffca6f'}));if(onFoot&&!insideShop&&Math.hypot(player.x-r.bx,player.z-r.bz)<5)btn('Board '+r.name,()=>startAmusementRide(r.id),'metroPrimary');}
    line('Completed rides: '+(Number(save.parkRides)||0));const park=cityDestination('park');if(park)btn('Navigate to Central Gardens',()=>setCityPin(park),'metroPrimary');
  }
  serviceButtons.themepark=[['parkapp','Explore the theme park & rides']];
  serviceButtons.park.push(['parkapp','Parks and recreation guide']);
  // Static 3D meshes built once. The same shapes are used in both renderers.
  function leisureScene(){
    if(leisureStatic)return leisureStatic;
    const garden=new Geo(),theme=new Geo(),welcome=new Geo(),green=C('#4b783d'),leaf=C('#416b43'),gold=C('#efbe64'),cream=C('#ecdfc7'),navy=C('#304b70'),steel=C('#b4c9d4'),wood=C('#916544'),rose=C('#b85c71');
    const B=(g,x,y,z,w,h,d,c,m=MAT.solid)=>g.box(x,y,z,w,h,d,c,m);
    const tree=(g,x,z,h=5)=>{g.tube([x,0,z],[x,h*.64,z],.24,.14,wood,MAT.bark,8);g.ellipsoid(x,h*.75,z,h*.33,h*.35,h*.30,leaf,MAT.leaf,12,7);g.ellipsoid(x-.6,h*.9,z+.4,h*.20,h*.23,h*.20,green,MAT.leaf,10,6);};
    const bench=(g,x,z)=>{B(g,x,.45,z,2.4,.15,.55,wood,MAT.bark);B(g,x,.85,z+.25,2.4,.48,.12,wood,MAT.bark);for(const a of [-1,1]){B(g,x+a*.85,.22,z,.15,.43,.43,navy,MAT.metal);B(g,x+a*1.04,.68,z,.09,.10,.65,navy,MAT.metal);}};
    const lamp=(g,x,z)=>{g.tube([x,0,z],[x,3.1,z],.075,.052,navy,MAT.metal,8);g.ellipsoid(x,3.16,z,.20,.23,.20,cream,MAT.light,10,6);};
    const lawn=(g,x,z)=>{B(g,x,-.04,z,57,.16,57,green,MAT.grass);B(g,x,.055,z,5,.055,55,cream,MAT.stone);B(g,x,.06,z,55,.06,4.3,cream,MAT.stone);};
    lawn(garden,-120,120);lawn(theme,120,120);
    // Fountain with concentric stone rim and water jets, benches and flowering gardens.
    garden.tube([-120,.02,120],[-120,.32,120],3.2,3.2,cream,MAT.stone,32);
    garden.tube([-120,.33,120],[-120,.37,120],2.85,2.85,C('#59a9bd'),MAT.water,32);
    garden.tube([-120,.38,120],[-120,1.52,120],.39,.22,cream,MAT.stone,16);
    garden.tube([-120,1.42,120],[-120,1.62,120],.95,.85,cream,MAT.stone,22);
    for(let i=0;i<10;i++){const a=i*Math.PI/5;for(let j=0;j<5;j++){const t=j/5,u=(j+1)/5,p=t=>[-120+Math.cos(a)*2.35*t,1.65+.95*Math.sin(Math.PI*t),120+Math.sin(a)*2.35*t];garden.tube(p(t),p(u),.028,.028,C('#8cd5eb'),MAT.water,5);}}
    for(const x of [-136,-104])for(const z of [105,135])tree(garden,x,z,6);
    for(const x of [-131,-109])for(const z of [116,124])bench(garden,x,z);
    for(const x of [-143,-97])for(const z of [99,141]){tree(garden,x,z,5);lamp(garden,x+(x<-120?3:-3),z);}
    for(const x of [-135,-105])for(const z of [111,129]){B(garden,x,.14,z,5,.28,2.0,wood,MAT.bark);B(garden,x,.29,z,4.8,.05,1.8,leaf,MAT.grass);for(let k=0;k<9;k++)garden.ellipsoid(x-2+k*.5,.46,z+.55*Math.sin(k*2),.19,.23,.19,k%2?rose:gold,MAT.leaf,8,5);}
    garden.tube([-140,.02,127],[-140,.16,127],3.8,3.8,cream,MAT.stone,28);garden.tube([-140,.17,127],[-140,.20,127],3.45,3.45,C('#66a4bd'),MAT.water,28);
    for(const x of [-123,-117])lamp(garden,x,94);
    // A fairytale entrance and castle with original architecture, not a copy of any branded park.
    for(const x of [112,128]){B(theme,x,2.1,93,.72,4.2,.72,cream,MAT.stone);theme.ellipsoid(x,4.4,93,.46,.46,.46,gold,MAT.light,10,6);}
    B(theme,120,4.4,93,17,.8,.65,navy,MAT.metal);B(theme,120,4.4,92.64,16,.48,.07,gold,MAT.light);
    B(theme,120,4.2,144,12,8.4,6,cream,MAT.stone);B(theme,120,8.6,144,13,.42,7,navy,MAT.roof);
    for(const x of [114,120,126]){const h=x===120?12:9;theme.tube([x,0,143],[x,h,143],x===120?1.9:1.6,x===120?1.9:1.6,cream,MAT.stone,18);theme.tube([x,h,143],[x,h+4,143],2.15,.07,navy,MAT.roof,18);theme.tube([x,h+4,143],[x,h+5,143],.055,.055,gold,MAT.metal,8);B(theme,x+.55,h+4.65,143,1.05,.38,.055,rose,MAT.fabric);}
    B(theme,120,2.0,140.7,2.4,4,.10,navy,MAT.solid);
    for(const x of [116.4,123.6]){B(theme,x,5.4,140.7,1.1,2,.1,C('#557fa8'),MAT.glass);B(theme,x,5.4,140.62,.06,2.1,.07,gold,MAT.metal);}
    // Skyview Wheel: ring, spokes and fixed steel supports. Cabins travel around the ring.
    const wx=103,wz=111;
    for(const side of [-1,1]){
      const z=wz+side*1.0;theme.tube([wx-4.5,0,z],[wx,9.7,z],.29,.19,steel,MAT.metal,10);theme.tube([wx+4.5,0,z],[wx,9.7,z],.29,.19,steel,MAT.metal,10);
      for(let i=0;i<32;i++){const a=i*Math.PI/16,b=(i+1)*Math.PI/16,p=a=>[wx+8*Math.sin(a),9.7-8*Math.cos(a),z];theme.tube(p(a),p(b),.11,.11,steel,MAT.metal,6);}
    }
    theme.tube([wx,9.7,wz-1.7],[wx,9.7,wz+1.7],.43,.43,gold,MAT.metal,12);
    for(let i=0;i<8;i++){const a=i*Math.PI/4;theme.tube([wx,9.7,wz],[wx+8*Math.sin(a),9.7-8*Math.cos(a),wz],.075,.075,steel,MAT.metal,6);}
    // Comet coaster: two complete curved rails, elevated supports and cross-ties.
    for(let i=0;i<48;i++){const a=i*Math.PI/24,b=(i+1)*Math.PI/24,p=coasterPoint(a),q=coasterPoint(b);for(const side of [-1,1]){const pa=[p.x+side*.48*Math.cos(a),p.y,p.z+side*.48*Math.sin(a)],pb=[q.x+side*.48*Math.cos(b),q.y,q.z+side*.48*Math.sin(b)];theme.tube(pa,pb,.085,.085,rose,MAT.metal,6);}
      theme.tube([p.x-.55*Math.cos(a),p.y-.07,p.z-.55*Math.sin(a)],[p.x+.55*Math.cos(a),p.y-.07,p.z+.55*Math.sin(a)],.07,.07,steel,MAT.metal,6);if(i%4===0)theme.tube([p.x,0,p.z],[p.x,p.y-.14,p.z],.16,.11,steel,MAT.metal,8);}
    // Golden Carousel: rounded canopy and platform, lights and rotating horses.
    theme.tube([104,.02,137],[104,.46,137],5.7,5.7,cream,MAT.stone,32);
    theme.tube([104,.47,137],[104,.54,137],5.3,5.3,wood,MAT.bark,32);
    theme.tube([104,.5,137],[104,5.2,137],.38,.30,gold,MAT.metal,16);
    theme.tube([104,4.35,137],[104,6.55,137],5.8,.25,rose,MAT.roof,32);
    theme.ellipsoid(104,6.62,137,.34,.38,.34,gold,MAT.light,12,8);
    for(let i=0;i<24;i++){const a=i*Math.PI/12;theme.ellipsoid(104+5.56*Math.sin(a),4.35,137+5.56*Math.cos(a),.12,.12,.12,gold,MAT.light,8,5);}
    for(const x of [114,126])for(const z of [103,132])lamp(theme,x,z);
    for(const [x,z] of [[95,95],[145,95],[94,145],[146,145]])tree(theme,x,z,4);
    for(const r of adventureRides){B(theme,r.bx,.14,r.bz,3.1,.28,2.4,cream,MAT.stone);B(theme,r.bx,1.18,r.bz-.9,2.6,.65,.13,navy,MAT.metal);B(theme,r.bx,1.18,r.bz-.8,2.4,.40,.08,gold,MAT.light);}
    // The physical New Year sign faces the default spawn position (0,24).
    const glyph={
      '2':['11111','00001','00001','11111','10000','10000','11111'],
      '0':['11111','10001','10001','10001','10001','10001','11111'],
      '7':['11111','00001','00010','00100','01000','01000','01000'],
      'I':['111','010','010','010','010','010','111'],
      'S':['11111','10000','10000','11111','00001','00001','11111'],
      'C':['11111','10000','10000','10000','10000','10000','11111'],
      'O':['11111','10001','10001','10001','10001','10001','11111'],
      'M':['10001','11011','10101','10101','10001','10001','10001'],
      'N':['10001','11001','11001','10101','10011','10011','10001'],
      'G':['11111','10000','10000','10111','10001','10001','11111']};
    for(const x of [-9.1,9.1]){B(welcome,x,3.0,6,.35,6,.35,navy,MAT.metal);B(welcome,x,.16,6,.75,.32,.75,cream,MAT.stone);}
    B(welcome,0,6.4,6,18.6,3.0,.40,navy,MAT.metal);B(welcome,0,7.87,6,18.6,.10,.46,gold,MAT.light);B(welcome,0,4.93,6,18.6,.10,.46,gold,MAT.light);
    const phrase='2027 IS COMING',unitSize=.23,width=[...phrase].reduce((n,ch)=>n+(glyph[ch]?glyph[ch][0].length+1:3),0)*unitSize;let off=-width/2;
    for(const ch of phrase){if(!glyph[ch]){off+=unitSize*3;continue;}const map=glyph[ch];for(let row=0;row<7;row++)for(let col=0;col<map[row].length;col++)if(map[row][col]==='1')B(welcome,off+col*unitSize,6.4+(3-row)*unitSize,6.235,unitSize*.91,unitSize*.91,.07,gold,MAT.light);off+=(map[0].length+1)*unitSize;}
    leisureStatic=[{g:garden,x:-120,z:120,r:190},{g:theme,x:120,z:120,r:220},{g:welcome,x:0,z:6,r:150}];return leisureStatic;
  }
  function adventureMovingMeshes(){
    const wheel=new Geo(),coaster=new Geo(),carousel=new Geo(),gold=C('#f2c46c'),cream=C('#ebe3cb'),blue=C('#4067a3'),red=C('#be465c');
    wheel.box(0,-.45,0,1.5,.14,1.20,blue,MAT.metal);wheel.box(0,.72,0,1.62,.15,1.34,gold,MAT.metal);for(const x of [-.72,.72]){wheel.box(x,-.07,0,.13,.76,1.13,blue,MAT.metal);for(const z of [-.54,.54])wheel.tube([x,-.42,z],[x,.72,z],.055,.055,cream,MAT.metal,6);}
    wheel.box(0,-.10,-.46,1.15,.30,.24,cream,MAT.fabric);
    coaster.box(0,.12,0,1.08,.38,1.6,red,MAT.metal);coaster.box(0,.57,-.52,1.00,.58,.19,blue,MAT.fabric);coaster.box(0,.34,.50,1.12,.16,.15,gold,MAT.metal);
    carousel.ellipsoid(0,-.14,0,.36,.38,.72,cream,MAT.stone,12,8);carousel.ellipsoid(0,.22,.43,.20,.38,.21,cream,MAT.stone,12,8);carousel.ellipsoid(0,.50,.58,.18,.20,.32,cream,MAT.stone,12,8);for(const x of [-.19,.19])for(const z of [-.34,.36])carousel.tube([x,-.38,z],[x,-.82,z],.08,.055,cream,MAT.stone,7);carousel.box(0,.22,-.12,.52,.09,.49,red,MAT.fabric);carousel.tube([0,-.85,0],[0,3.2,0],.045,.045,gold,MAT.metal,8);
    return {wheel,coaster,carousel};
  }
  function drawLeisureWeb(p,cam,shadow){
    if(!gfx)return;
    if(leisureGpuOwner!==gfx){const fixed=leisureScene().map(o=>({...o,mesh:bufGeo(o.g)})),moving=adventureMovingMeshes();leisureGpu={fixed,moving:Object.fromEntries(Object.entries(moving).map(([k,g])=>[k,bufGeo(g)]))};leisureGpuOwner=gfx;}
    for(const o of leisureGpu.fixed)if(Math.hypot(o.x-cam.x,o.z-cam.z)<(shadow?130:o.r))drawObject(p,o.mesh,[0,0,0],0,[1,1,1]);
    for(const r of adventureRides){if(Math.hypot(r.x-cam.x,r.z-cam.z)>145)continue;const count=r.id==='coaster'?3:8;for(let i=0;i<count;i++){const seat=rideSeat(r.id,worldTime,i);drawObject(p,leisureGpu.moving[r.id],[seat.x,seat.y,seat.z],seat.yaw,[1,1,1],0,seat.pitch||0,0);}}
  }
  function drawLeisureSoftware(cam,pushRegionPoly,pushBox){
    // Far geometry is omitted and the simple renderer uses only front-facing triangles.
    for(const o of leisureScene()){
      if(Math.hypot(o.x-cam.x,o.z-cam.z)>Math.min(o.r,150))continue;const v=o.g.v,fx=cam.tx-cam.x,fy=cam.ty-cam.y,fz=cam.tz-cam.z;
      for(let i=0;i<v.length;i+=36){if(v[i+3]*fx+v[i+4]*fy+v[i+5]*fz>.6)continue;const a=[v[i],v[i+1],v[i+2]],b=[v[i+12],v[i+13],v[i+14]],c=[v[i+24],v[i+25],v[i+26]],floor=Math.max(a[1],b[1],c[1])<.15;
        pushRegionPoly([a,b,c],[v[i+6],v[i+7],v[i+8]],floor?480:0);}
    }
    for(const r of adventureRides){if(Math.hypot(r.x-cam.x,r.z-cam.z)>110)continue;for(let i=0;i<(r.id==='coaster'?3:8);i++){const p=rideSeat(r.id,worldTime,i),w=r.id==='wheel'?1.5:r.id==='coaster'?1.08:.65,d=r.id==='wheel'?1.2:1.45;pushBox(p.x,p.y-.25,p.z,w,.46,d,p.yaw,C('#ce6a63'),.1);pushBox(p.x,p.y+.35,p.z,w,.20,d*.64,p.yaw,C('#f1c26b'),.15);}}
  }
  function showNewYearWelcome(){
    let n=document.getElementById('newYearWelcome');if(!n){n=document.createElement('div');n.id='newYearWelcome';n.style.cssText='position:absolute;top:16%;left:50%;transform:translateX(-50%);z-index:12;pointer-events:none;text-align:center;width:min(82%,650px);padding:18px 12px;color:#ffe5a1;border:1px solid #f7c975;background:linear-gradient(130deg,#111e36ee,#293953e8);border-radius:18px;box-shadow:0 8px 40px #0008;font:900 clamp(22px,5vw,48px)/1.1 system-ui,sans-serif;letter-spacing:.06em;text-shadow:0 0 20px #e4ae58';const heading=document.createElement('div');heading.textContent='2027 IS COMING';const sub=document.createElement('div');sub.textContent='HAPPY NEW YEAR · HORIZON DRIVE';sub.style.cssText='font:600 11px system-ui,sans-serif;letter-spacing:.19em;margin-top:9px;color:#f2f5f9';n.append(heading,sub);document.getElementById('gameWrap').append(n);}
    n.style.display='block';setTimeout(()=>{n.style.display='none';},6500);
  }
  """)
    s=s.replace("Horizon Drive | Stability Update","Horizon Drive | Adventure Kingdom & 2027",1)
    return s
for rel in paths:
    f=root/rel;s=upgrade(f.read_text(encoding="utf-8"))
    for js in re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>',s,flags=re.S|re.I):
        if js.strip():
            with tempfile.NamedTemporaryFile(suffix=".js",mode="w",encoding="utf-8") as t:
                t.write(js);t.flush();subprocess.run(["node","--check",t.name],check=True)
    f.write_text(s,encoding="utf-8")
    print("Adventure update syntax passed:",rel)
sw=root/"web/sw.js";sw.write_text(sw.read_text().replace("horizon-drive-mobile-v4","horizon-drive-mobile-v5"),encoding="utf-8")
