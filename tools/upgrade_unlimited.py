#!/usr/bin/env python3
"""Horizon Drive: Life Unlimited, 12 feature systems and 15 usable abilities."""
import pathlib,re,subprocess,sys,tempfile
root=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "source")
paths=["web/index.html","web/pc.html","android/app/src/main/assets/game.html","ios/HorizonDrive/game.html"]
def upgrade(s):
    if "HORIZON_LIFE_UNLIMITED_V6" in s:return s
    def rep(a,b):
        nonlocal s
        if a not in s:raise RuntimeError("Missing Life Unlimited anchor: "+a[:120])
        s=s.replace(a,b,1)
    rep("function getProfile() { return PROFILES.find(p => p.id === save.profileId) || PROFILES[0]; }","function getProfile() { const p=PROFILES.find(p=>p.id===save.profileId)||PROFILES[0];const t=save.unlimited?.tuning?.[p.id];if(!t)return p;const level=k=>Math.max(0,Math.min(3,Number(t[k])||0));return {...p,maxSpeed:p.maxSpeed*(1+level('engine')*.055),accel:p.accel*(1+level('engine')*.10),brake:p.brake*(1+level('brakes')*.15),grip:p.grip*(1+level('tires')*.12)}; }")
    rep("const run=keys.sprint&&energy>1, speed=(mealAnim?0:(run?4.6:1.65))","const run=keys.sprint&&energy>1, speed=(mealAnim?0:(run?4.6*(unlimitedBuff('sprint')?1.5:1):1.65))")
    rep("keys.sprint&&player.speed>3?-dt*5.5:dt*3.5","keys.sprint&&player.speed>3?-dt*5.5*(unlimitedBuff('endurance')?.35:1):dt*3.5")
    rep("if (keys.up) fwd += prof.accel * wetFactor * dt;","if (keys.up) fwd += prof.accel * wetFactor * dt * (unlimitedBuff('turbo')?1.35:1);")
    rep("fwd = clamp(fwd, -prof.maxSpeed * 0.42, prof.maxSpeed);","fwd = clamp(fwd, -prof.maxSpeed * 0.42, prof.maxSpeed*(unlimitedBuff('turbo')?1.22:1));")
    rep("const grip = (keys.drift ? prof.driftGrip : prof.grip) * wetFactor;","const grip = (keys.drift ? prof.driftGrip : prof.grip) * wetFactor * (unlimitedBuff('grip')?1.6:1);")
    rep("function stepLifePlus(dt){stepMeal(dt);","function stepLifePlus(dt){stepUnlimited(dt);stepMeal(dt);")
    rep("function resetLifePlus(){","function resetLifePlus(){resetUnlimitedRuntime();")
    rep("function safeRespawn() {","function safeRespawn() {\n    resetUnlimitedRuntime();")
    rep("function lifeInteract(){return collectLifeFood()||lifeJobInteract()||lifeEventInteract();}","function lifeInteract(){return collectLifeFood()||lifeJobInteract()||lifeEventInteract()||collectNearbyCache();}")
    rep("l.photos=l.photos.slice(0,8);persistSave();photoFlash=1;","l.photos=l.photos.slice(0,8);checkPhotoChallenge();persistSave();photoFlash=1;")
    rep("['Passport','🏆','progress','#e9c86e']","['Passport','🏆','progress','#e9c86e'],['Skills','⚡','skills','#e7bc78'],['Activities','🧭','unlimited','#7be0b3']")
    rep("    }else if(page==='parks'||page==='fashion'){","    }else if(page==='skills'||page==='unlimited'||page.startsWith('unlimited:')){renderUnlimitedPage(page,title,line,btn,pageTo,body);\n    }else if(page==='parks'||page==='fashion'){")
    rep("if(!e.repeat&&e.code==='KeyT'){openPhone();e.preventDefault();return}","if(!e.repeat&&e.code==='KeyT'){openPhone();e.preventDefault();return}\n    if(!e.repeat&&e.code==='KeyX'&&!phoneOpen&&gameState==='playing'){useUnlimitedAbility(unlimitedState().quick);e.preventDefault();return;}")
    rep('id="metroPhoneBtn">PHONE [T]</button>','id="metroPhoneBtn">PHONE [T]</button>\n        <button class="btn" id="unlimitedQuickBtn" title="Use selected skill (X)">SKILL [X]</button>')
    rep("document.getElementById('metroPhoneBtn').onclick=()=>openPhone();","document.getElementById('metroPhoneBtn').onclick=()=>openPhone();document.getElementById('unlimitedQuickBtn').onclick=()=>useUnlimitedAbility(unlimitedState().quick);")
    rep("    hint.textContent=text;hint.classList.toggle('hidden',!text||gameState==='title');","    const task=unlimitedHUD();if(task&&!amusementRide&&!mealAnim)text=task;else if(!insideShop&&onFoot&&!amusementRide&&cityRide?.state!=='riding'&&unlimitedCaches().some(c=>!unlimitedState().caches.includes(c.id)&&Math.hypot(player.x-c.dx,player.z-c.dz)<2.8))text='DISCOVERY CACHE · K to collect';\n    hint.textContent=text;hint.classList.toggle('hidden',!text||gameState==='title');\n    const q=document.getElementById('unlimitedQuickBtn'),a=unlimitedAbility(unlimitedState().quick);if(q&&a){const left=abilityRemaining(a.id);q.textContent=left>0?'SKILL '+Math.ceil(left)+'s':'SKILL: '+a.name;q.disabled=gameState!=='playing'||left>0;}")
    rep("    if(cityPin)badge(cityPin.x,walkGround(cityPin.x,cityPin.z)+2.5,cityPin.z,'GPS · '+cityPin.name,'#61e8ff',160);","    if(cityPin)badge(cityPin.x,walkGround(cityPin.x,cityPin.z)+2.5,cityPin.z,'GPS · '+cityPin.name,'#61e8ff',160);\n    for(const c of unlimitedCaches())if(!unlimitedState().caches.includes(c.id)&&Math.hypot(player.x-c.dx,player.z-c.dz)<45)badge(c.dx,walkGround(c.dx,c.dz)+1.5,c.dz,'DISCOVERY CACHE · K','#fbe193',45);")
    rep("// ---------------- INIT & MAIN LOOP ----------------",r"""
  // HORIZON_LIFE_UNLIMITED_V6
  // All balances, skills, rewards and services below are fictional game mechanics.
  const unlimitedAbilities=[
    {id:'sprint',name:'Sprint Burst',mode:'foot',cool:30,cost:10,desc:'50% faster sprinting for 12 seconds.'},
    {id:'dash',name:'Quick Dash',mode:'outdoor',cool:8,cost:5,desc:'Dash forward up to 3 metres, with collision checks.'},
    {id:'jump',name:'High Jump',mode:'outdoor',cool:9,cost:5,desc:'A stronger jump from the ground.'},
    {id:'endurance',name:'Endurance',mode:'foot',cool:55,cost:5,desc:'65% less sprint energy drain for 25 seconds.'},
    {id:'breathe',name:'Second Wind',mode:'foot',cool:45,cost:0,desc:'Restore 25 energy.'},
    {id:'aid',name:'First Aid',mode:'foot',cool:90,cost:0,desc:'Restore 25 wellness.'},
    {id:'hydrate',name:'Hydration Reserve',mode:'any',cool:90,cost:0,desc:'Restore 30 hydration.'},
    {id:'snack',name:'Emergency Snack',mode:'any',cool:90,cost:0,desc:'Restore 25 food.'},
    {id:'scan',name:'Explorer Scan',mode:'outdoor',cool:18,cost:0,desc:'Mark the nearest uncollected discovery cache.'},
    {id:'locate',name:'Car Finder',mode:'outdoor',cool:10,cost:0,desc:'Mark your parked vehicle on GPS.'},
    {id:'turbo',name:'Turbo Boost',mode:'car',cool:45,cost:0,desc:'35% stronger acceleration and 22% higher top speed for 8 seconds.'},
    {id:'grip',name:'Traction Assist',mode:'car',cool:35,cost:0,desc:'60% more lateral grip for 15 seconds.'},
    {id:'brake',name:'Emergency Brake',mode:'car',cool:12,cost:0,desc:'Instantly reduce speed by 85%.'},
    {id:'repair',name:'Roadside Repair',mode:'car',cool:120,cost:0,desc:'Restore 35% vehicle condition while stopped.'},
    {id:'fuel',name:'Reserve Fuel',mode:'car',cool:120,cost:0,desc:'Add 20% fuel while stopped.'}
  ];
  const unlimitedFeaturePages=[
    ['daily','Daily contracts','Complete activities and claim daily rewards.'],
    ['badges','Achievements','Unlock persistent milestone badges.'],
    ['bank','Digital bank','Transfer game money and review transactions.'],
    ['tuning','Performance garage','Upgrade the engine, brakes and tyres.'],
    ['favorites','Saved places','Save GPS destinations and custom waypoints.'],
    ['caches','Discovery caches','Find six hidden city and regional rewards.'],
    ['fitness','Fitness challenge','Complete a real walking or running distance goal.'],
    ['fishing','Garden fishing','Catch fish at the pond and exchange your catch.'],
    ['chores','Home chores','Complete household tasks in your apartment.'],
    ['trials','Driving time trials','Drive through timed checkpoints and beat your records.'],
    ['photos','Photo hunt','Photograph six landmarks for rewards.']
  ]; // Skills & quick-slot is the twelfth feature system.
  const unlimitedFishSpot={id:'fishspot',name:'Central Gardens fishing spot',dx:-140,dz:132.4,color:'#89d9eb'};
  const unlimitedChores=[{id:'bed',name:'Make the bed',x:2.28,z:4.3},{id:'kitchen',name:'Clean kitchen',x:3.25,z:.5},{id:'lounge',name:'Tidy lounge',x:-2.55,z:3.18}];
  const unlimitedTrials=[
    {id:'cityloop',name:'City Loop',time:70,reward:130,points:[{x:0,z:40},{x:0,z:-80},{x:80,z:-80},{x:80,z:80},{x:0,z:80}]},
    {id:'harbor',name:'Harbour Run',time:65,reward:160,points:[{x:80,z:80},{x:160,z:80},{x:160,z:-80},{x:80,z:-80},{x:0,z:-80}]},
    {id:'west',name:'Westside Sprint',time:55,reward:120,points:[{x:-80,z:80},{x:-160,z:80},{x:-160,z:-80},{x:-80,z:-80}]}
  ];
  let unlimitedTask=null,unlimitedTrial=null,unlimitedEffects={},unlimitedCacheLocations=null;
  function unlimitedDay(){return new Date().toISOString().slice(0,10);}
  function unlimitedState(){
    if(!save.unlimited||typeof save.unlimited!=='object'||Array.isArray(save.unlimited))save.unlimited={};
    const u=save.unlimited;
    for(const k of ['cooldowns','uses','tuning','records','counts'])if(!u[k]||typeof u[k]!=='object'||Array.isArray(u[k]))u[k]={};
    for(const k of ['favorites','caches','photos','badges','ledger'])if(!Array.isArray(u[k]))u[k]=[];
    if(!unlimitedAbility(u.quick))u.quick='sprint';
    u.fish=Math.max(0,Math.floor(Number(u.fish)||0));
    if(!u.daily||u.daily.day!==unlimitedDay())u.daily={day:unlimitedDay(),activities:0,abilities:0,claimed:false};
    return u;
  }
  function unlimitedAbility(id){return unlimitedAbilities.find(a=>a.id===id);}
  function unlimitedBuff(id){return !!(unlimitedEffects[id]>0);}
  function abilityRemaining(id){return Math.max(0,((Number(unlimitedState().cooldowns[id])||0)-Date.now())/1000);}
  function unlimitedNotice(msg){notifyWorld(msg,4);if(phoneOpen)phoneNotice(msg);}
  function resetUnlimitedRuntime(){unlimitedTask=null;unlimitedTrial=null;unlimitedEffects={};}
  function unlimitedRecord(k,n=1){const u=unlimitedState();u.counts[k]=(Number(u.counts[k])||0)+n;if(k!=='ability')u.daily.activities++;persistSave();}
  function unlimitedReward(cash,xp,msg){save.credits+=cash;lifeXP(xp);persistSave();unlimitedNotice(msg+' · '+money(cash)+' · '+xp+' XP');}
  function setUnlimitedQuick(id){if(!unlimitedAbility(id))return false;unlimitedState().quick=id;persistSave();if(phoneOpen)renderPhone();return true;}
  function useUnlimitedAbility(id){
    const a=unlimitedAbility(id);if(!a)return false;
    if(!['playing','phone'].includes(gameState)||amusementRide||cityRide?.state==='riding'||mealAnim){unlimitedNotice('Finish your current activity first.');return false;}
    if(abilityRemaining(id)>0){unlimitedNotice(a.name+' is recharging.');return false;}
    if((a.mode==='foot'||a.mode==='outdoor')&&!onFoot||a.mode==='car'&&onFoot||a.mode==='outdoor'&&insideShop){unlimitedNotice(a.mode==='car'?'Get into your vehicle first.':'Use this ability on foot '+(a.mode==='outdoor'?'outdoors.':'.'));return false;}
    if(energy<a.cost){unlimitedNotice('Not enough energy.');return false;}
    if(unlimitedTask&&unlimitedTask.type!=='fitness'&&['dash','jump','sprint'].includes(id)){unlimitedNotice('Finish this activity before using movement skills.');return false;}
    const l=lifeState(),u=unlimitedState();
    switch(id){
      case 'sprint':unlimitedEffects.sprint=12;break;
      case 'endurance':unlimitedEffects.endurance=25;break;
      case 'dash':{let x=player.x,z=player.z;const sy=Math.sin(player.yaw),cy=Math.cos(player.yaw),base=walkGround(x,z);for(let i=0;i<12;i++){const nx=x+sy*.25,nz=z+cy*.25;if(!footClear(nx,nz)||Math.abs(walkGround(nx,nz)-base)>.45)break;x=nx;z=nz;}if(Math.hypot(x-player.x,z-player.z)<.45){unlimitedNotice('Not enough clear space to dash.');return false;}player.x=x;player.z=z;player.y=walkGround(x,z)+.7+footJump;player.vx=player.vz=0;smoothCamera=null;break;}
      case 'jump':if(footJump>.01){unlimitedNotice('Land before jumping again.');return false;}footJump=.001;footJumpV=6.5;break;
      case 'breathe':if(energy>=99){unlimitedNotice('Energy is already full.');return false;}energy=Math.min(100,energy+25);break;
      case 'aid':if(l.wellness>=99){unlimitedNotice('Wellness is already full.');return false;}l.wellness=Math.min(100,l.wellness+25);break;
      case 'hydrate':if(l.thirst>=99){unlimitedNotice('Hydration is already full.');return false;}l.thirst=Math.min(100,l.thirst+30);break;
      case 'snack':if(l.hunger>=99){unlimitedNotice('You are already full.');return false;}l.hunger=Math.min(100,l.hunger+25);break;
      case 'scan':{const c=unlimitedCaches().filter(c=>!u.caches.includes(c.id)).sort((a,b)=>Math.hypot(a.dx-player.x,a.dz-player.z)-Math.hypot(b.dx-player.x,b.dz-player.z))[0];if(!c){unlimitedNotice('All caches collected!');return false;}setCityPin(c);break;}
      case 'locate':if(!parkedCar){unlimitedNotice('No parked car to locate.');return false;}setCityPin({id:'mycar',name:'My parked car',dx:parkedCar.x,dz:parkedCar.z,color:'#9ad6ff'});break;
      case 'turbo':if(cityFuel<=1){unlimitedNotice('Refuel your vehicle first.');return false;}unlimitedEffects.turbo=8;break;
      case 'grip':unlimitedEffects.grip=15;break;
      case 'brake':if(player.speed<1){unlimitedNotice('Vehicle is already stopped.');return false;}player.vx*=.15;player.vz*=.15;player.speed=Math.hypot(player.vx,player.vz);break;
      case 'repair':if(player.speed>1||player.hp>=getProfile().hp-1){unlimitedNotice('Stop a damaged car before repairing.');return false;}player.hp=Math.min(getProfile().hp,player.hp+getProfile().hp*.35);break;
      case 'fuel':if(player.speed>1||cityFuel>=99){unlimitedNotice('Stop your car and use the reserve when fuel is low.');return false;}cityFuel=Math.min(100,cityFuel+20);save.cityFuel=cityFuel;break;
      default:return false;
    }
    energy=Math.max(0,energy-a.cost);u.cooldowns[id]=Date.now()+a.cool*1000;u.uses[id]=(Number(u.uses[id])||0)+1;u.counts.ability=(Number(u.counts.ability)||0)+1;u.daily.abilities++;persistSave();if(phoneOpen)closePhone();unlimitedNotice(a.name+' activated!');return true;
  }
  function claimUnlimitedDaily(){const d=unlimitedState().daily;if(d.claimed||d.activities<2||d.abilities<3){unlimitedNotice(d.claimed?'Daily reward already claimed.':'Complete 2 activities and use 3 abilities first.');return false;}d.claimed=true;unlimitedReward(180,35,'Daily contract complete');return true;}
  function unlimitedAchievements(){const u=unlimitedState();return [
    ['explorer','Treasure Hunter',u.caches.length,6,100],['photographer','City Photographer',u.photos.length,6,100],
    ['athlete','Fitness Fan',Number(u.counts.fitness)||0,3,75],['angler','Master Angler',Number(u.counts.fishing)||0,5,90],
    ['homemaker','Home Sweet Home',Number(u.counts.chores)||0,3,75],['driver','Checkpoint Champion',Number(u.counts.trials)||0,3,120],
    ['skilled','Skill Master',Object.keys(u.uses).filter(k=>u.uses[k]>0).length,15,150]
  ];}
  function claimUnlimitedBadge(id){const u=unlimitedState(),a=unlimitedAchievements().find(a=>a[0]===id);if(!a||a[2]<a[3]||u.badges.includes(id))return false;u.badges.push(id);unlimitedReward(a[4],20,a[1]+' badge unlocked');return true;}
  function unlimitedTransfer(kind,amount){const u=unlimitedState(),n=Math.floor(Number(amount));if(!Number.isFinite(n)||n<1||n>100000||!['deposit','withdraw'].includes(kind)){unlimitedNotice('Invalid transfer amount.');return false;}save.cityBank=Math.max(0,Number(save.cityBank)||0);if((kind==='deposit'?save.credits:save.cityBank)<n){unlimitedNotice('Insufficient game funds.');return false;}const d=kind==='deposit'?n:-n;save.credits-=d;save.cityBank+=d;u.ledger.unshift({kind,amount:n,date:unlimitedDay()});u.ledger=u.ledger.slice(0,24);persistSave();unlimitedNotice('Transfer complete: '+money(n));return true;}
  function unlimitedTune(part){const u=unlimitedState(),p=getProfile();if(!['engine','brakes','tires'].includes(part))return false;if(insideShop||amusementRide||cityRide?.state==='riding'||!['workshop','dealership','fuel'].includes(cityNear()?.id)){unlimitedNotice('Visit the workshop, dealership or fuel station.');return false;}const t=u.tuning[p.id]||(u.tuning[p.id]={}),level=Math.max(0,Math.min(3,Number(t[part])||0)),price=350*(level+1);if(level>=3||save.credits<price){unlimitedNotice(level>=3?'Already fully upgraded.':'Insufficient cash.');return false;}save.credits-=price;t[part]=level+1;persistSave();unlimitedNotice(p.name+' '+part+' upgraded to level '+(level+1));return true;}
  function unlimitedFavorite(s){const u=unlimitedState();if(!s||!Number.isFinite(s.dx)||!Number.isFinite(s.dz)||u.favorites.length>=20||u.favorites.some(f=>f.id===s.id))return false;u.favorites.push({id:String(s.id),name:String(s.name).slice(0,60),dx:s.dx,dz:s.dz,color:'#9ee0cb'});persistSave();return true;}
  function unlimitedCaches(){if(unlimitedCacheLocations)return unlimitedCacheLocations;if(insideShop)return [];const ids=['park','themepark','museum','waterfront','town:whiteridge','town:sapphire'];return unlimitedCacheLocations=ids.map((id,i)=>{const s=cityDestination(id);if(!s)return null;const x=s.dx,z=s.dz;let p=null;for(const [dx,dz] of [[0,0],[3,0],[-3,0],[0,3],[0,-3],[6,0],[-6,0],[0,6],[0,-6]])if(footClear(x+dx,z+dz,true)){p={dx:x+dx,dz:z+dz};break;}if(!p)return null;return {id:'cache:'+id,name:s.name+' cache',...p,color:'#fbe193',reward:55+i*15};}).filter(Boolean);}
  function collectNearbyCache(){if(!onFoot||insideShop||cityRide?.state==='riding'||amusementRide)return false;const u=unlimitedState(),c=unlimitedCaches().find(c=>!u.caches.includes(c.id)&&Math.hypot(player.x-c.dx,player.z-c.dz)<2.8);if(!c)return false;u.caches.push(c.id);unlimitedRecord('caches');if(cityPin?.id===c.id)cityPin=null;unlimitedReward(c.reward,15,'Discovery cache found');return true;}
  function unlimitedPhotoTargets(){return ['park','themepark','museum','apartments','waterfront','town:whiteridge'].map(id=>cityDestination(id)).filter(Boolean);}
  function checkPhotoChallenge(){if(insideShop)return false;const u=unlimitedState(),s=unlimitedPhotoTargets().find(s=>!u.photos.includes(s.id)&&Math.hypot(player.x-s.dx,player.z-s.dz)<26);if(!s)return false;u.photos.push(s.id);unlimitedRecord('photos');unlimitedReward(45,10,'Photo hunt: '+s.name);return true;}
  function startUnlimitedTask(type,detail){
    if(unlimitedTask||unlimitedTrial||mealAnim||amusementRide||cityRide?.state==='riding'||!onFoot){unlimitedNotice('Finish your current activity and get out of the car.');return false;}
    const base={x:player.x,z:player.z,elapsed:0,progress:0};
    if(type==='fitness'){if(insideShop||Math.hypot(player.x+120,player.z-120)>29){unlimitedNotice('Visit Central Gardens on foot first.');return false;}unlimitedTask={...base,type,name:'Park fitness',target:60,duration:90};}
    else if(type==='fishing'){if(insideShop||Math.hypot(player.x-unlimitedFishSpot.dx,player.z-unlimitedFishSpot.dz)>3.8){unlimitedNotice('Walk to the garden pond fishing spot.');return false;}unlimitedTask={...base,type,name:'Fishing',duration:12};}
    else if(type==='chores'){const c=unlimitedChores.find(c=>c.id===detail);if(!c||insideShop?.type!=='home'||Math.hypot(player.x-c.x,player.z-c.z)>2.5){unlimitedNotice('Walk to the correct room in your apartment.');return false;}unlimitedTask={...base,type,name:c.name,duration:8};}
    else return false;
    if(phoneOpen)closePhone();unlimitedNotice(unlimitedTask.name+' started.');return true;
  }
  function cancelUnlimitedTask(){unlimitedTask=null;unlimitedTrial=null;unlimitedNotice('Activity cancelled.');return true;}
  function startUnlimitedTrial(id){const t=unlimitedTrials.find(t=>t.id===id);if(!t||onFoot||insideShop||unlimitedTask||unlimitedTrial||activeMission||amusementRide){unlimitedNotice('Get in your car and finish other activities first.');return false;}unlimitedTrial={spec:t,index:0,elapsed:0};setCityPin({id:'trial:'+id,name:t.name+' start',dx:t.points[0].x,dz:t.points[0].z,color:'#ffd375'});return true;}
  function stepUnlimited(dt){
    for(const id of Object.keys(unlimitedEffects))unlimitedEffects[id]=Math.max(0,unlimitedEffects[id]-dt);
    const u=unlimitedState(),a=unlimitedTask;
    if(a){
      const wrong=!onFoot||amusementRide||cityRide?.state==='riding'||(a.type==='chores'?insideShop?.type!=='home':!!insideShop);
      const dist=Math.hypot(player.x-a.x,player.z-a.z);
      if(wrong||(a.type==='fitness'?Math.hypot(player.x+120,player.z-120)>32:dist>2.5)){unlimitedTask=null;unlimitedNotice('Activity cancelled: left the activity area.');}
      else{
        a.elapsed+=dt;if(a.type==='fitness'){a.progress+=Math.min(dist,Math.max(0,player.speed*dt+.02));a.x=player.x;a.z=player.z;}
        if((a.type==='fitness'&&a.progress>=a.target)||(a.type!=='fitness'&&a.elapsed>=a.duration)){
          unlimitedTask=null;unlimitedRecord(a.type);
          if(a.type==='fitness'){lifeState().wellness=Math.min(100,lifeState().wellness+20);unlimitedReward(35,25,'Fitness challenge complete');}
          else if(a.type==='fishing'){u.fish++;lifeXP(10);persistSave();unlimitedNotice('Fish caught! Total catch: '+u.fish);}
          else{lifeState().wellness=Math.min(100,lifeState().wellness+10);unlimitedReward(20,12,a.name+' complete');}
        }else if(a.type==='fitness'&&a.elapsed>a.duration){unlimitedTask=null;unlimitedNotice('Fitness time expired. Try again.');}
      }
    }
    const r=unlimitedTrial;if(r){if(onFoot||insideShop||amusementRide||activeMission){unlimitedTrial=null;unlimitedNotice('Time trial cancelled: left the car.');return;}
      if(r.index>0)r.elapsed+=dt;const p=r.spec.points[r.index];
      if(r.elapsed>r.spec.time){unlimitedTrial=null;unlimitedNotice('Time trial expired.');return;}
      if(p&&Math.hypot(player.x-p.x,player.z-p.z)<9){
        r.index++;if(r.index===r.spec.points.length){const sec=Math.max(.1,r.elapsed),best=Number(u.records[r.spec.id])||Infinity;u.records[r.spec.id]=Math.min(sec,best);unlimitedTrial=null;unlimitedRecord('trials');if(cityPin?.id==='trial:'+r.spec.id)cityPin=null;unlimitedReward(r.spec.reward,30,r.spec.name+' complete in '+sec.toFixed(1)+'s');}
        else{const q=r.spec.points[r.index];cityPin={id:'trial:'+r.spec.id,name:r.spec.name+' checkpoint '+r.index,x:q.x,z:q.z,color:'#ffd375'};}
      }
    }
  }
  function sellUnlimitedFish(){const u=unlimitedState();if(!u.fish)return false;const cash=u.fish*14;u.fish=0;unlimitedReward(cash,0,'Catch exchanged');return true;}
  function unlimitedHUD(){const a=unlimitedTask,r=unlimitedTrial;if(a)return a.name.toUpperCase()+' · '+(a.type==='fitness'?Math.floor(a.progress)+' / '+a.target+' m · '+Math.ceil(a.duration-a.elapsed)+'s':Math.max(0,Math.ceil(a.duration-a.elapsed))+'s · stay nearby');if(r)return r.spec.name.toUpperCase()+' · '+(r.index===0?'Drive to start':r.index+'/'+(r.spec.points.length-1)+' · '+Math.ceil(r.spec.time-r.elapsed)+'s');return '';}
  function renderUnlimitedPage(page,title,line,btn,pageTo,body){
    const u=unlimitedState(),sub=page.split(':')[1],nav=s=>pageTo('unlimited:'+s),refresh=fn=>()=>{fn();if(phoneOpen)renderPhone();};
    if(page==='skills'){
      title.textContent='Skills';line('15 abilities · select a quick slot','metroPhoneHero');line('Use SKILL on your HUD or X on keyboard. Abilities have cooldowns and some require a car or open space.');
      for(const a of unlimitedAbilities){const left=abilityRemaining(a.id);line(a.name+' · '+a.desc+' · '+a.cool+'s cooldown'+(a.cost?' · '+a.cost+' energy':''));btn(left?'Recharging '+Math.ceil(left)+'s — '+a.name:'Use '+a.name,()=>useUnlimitedAbility(a.id),'metroPrimary');btn((u.quick===a.id?'✓ Quick slot: ':'Set quick slot: ')+a.name,()=>setUnlimitedQuick(a.id));}return;
    }
    if(page==='unlimited'||!sub){title.textContent='Life Unlimited';line('12 systems · 15 skills','metroPhoneHero');btn('Skills & quick slot',()=>pageTo('skills'),'metroPrimary');for(const [id,name,desc] of unlimitedFeaturePages){line(desc);btn(name,()=>nav(id));}return;}
    const info=unlimitedFeaturePages.find(f=>f[0]===sub);title.textContent=info?.[1]||'Activities';line(info?.[2]||'Choose an activity','metroPhoneHero');
    if(sub==='daily'){const d=u.daily;line('UTC day '+d.day+' · '+Math.min(2,d.activities)+'/2 activities · '+Math.min(3,d.abilities)+'/3 abilities');line('Reward $180 + 35 XP');btn(d.claimed?'Reward claimed':'Claim daily reward',refresh(claimUnlimitedDaily),'metroPrimary');}
    else if(sub==='badges'){for(const a of unlimitedAchievements()){line(a[1]+' · '+Math.min(a[2],a[3])+'/'+a[3]);btn(u.badges.includes(a[0])?'✓ Claimed':'Claim · '+money(a[4]),refresh(()=>claimUnlimitedBadge(a[0])));}}
    else if(sub==='bank'){line('Cash '+money(save.credits)+' · Savings '+money(save.cityBank||0));for(const n of [50,250,1000]){btn('Deposit '+money(n),refresh(()=>unlimitedTransfer('deposit',n)));btn('Withdraw '+money(n),refresh(()=>unlimitedTransfer('withdraw',n)));}line('Last transactions');for(const t of u.ledger.slice(0,8))line(t.date+' · '+t.kind+' '+money(t.amount));}
    else if(sub==='tuning'){const p=getProfile(),t=u.tuning[p.id]||{};line(p.name+' · '+Math.round(p.maxSpeed*3.6)+' km/h');for(const [k,n] of [['engine','Engine'],['brakes','Brakes'],['tires','Tyres']]){const lv=Number(t[k])||0;btn(n+' level '+lv+'/3'+(lv<3?' · '+money((lv+1)*350):' · Max'),refresh(()=>unlimitedTune(k)),'metroPrimary');}const w=cityDestination('workshop');if(w)btn('Find workshop',()=>setCityPin(w));}
    else if(sub==='favorites'){const sel=document.createElement('select');sel.className='metroSelect';for(const s of rideDestinations('taxi')){const opt=document.createElement('option');opt.value=s.id;opt.textContent=s.name;sel.append(opt);}body.append(sel);btn('Save selected place',refresh(()=>unlimitedFavorite(cityDestination(sel.value))));if(!insideShop)btn('Save my current location',refresh(()=>unlimitedFavorite({id:'waypoint:'+Math.round(player.x)+':'+Math.round(player.z),name:'Waypoint '+Math.round(player.x)+', '+Math.round(player.z),dx:player.x,dz:player.z})));for(const f of u.favorites){btn('Navigate: '+f.name,()=>setCityPin(f));btn('Remove '+f.name,refresh(()=>{u.favorites=u.favorites.filter(x=>x.id!==f.id);persistSave();}));}}
    else if(sub==='caches'){line(u.caches.length+' / '+unlimitedCaches().length+' caches collected. Walk to the gold marker and press Interact.');for(const c of unlimitedCaches()){line((u.caches.includes(c.id)?'✓ ':'')+c.name+' · '+money(c.reward));if(!u.caches.includes(c.id))btn('Mark '+c.name,()=>setCityPin(c));}}
    else if(sub==='fitness'){line('Walk or run 60 metres in Central Gardens in 90 seconds.');btn('Start fitness challenge',()=>startUnlimitedTask('fitness'),'metroPrimary');const s=cityDestination('park');if(s)btn('Find Central Gardens',()=>setCityPin(s));}
    else if(sub==='fishing'){line('Catch: '+u.fish+' · Stand by the pond for 12 seconds.');btn('Find fishing spot',()=>setCityPin(unlimitedFishSpot));btn('Cast line',()=>startUnlimitedTask('fishing'),'metroPrimary');btn('Exchange catch · $14 each',refresh(sellUnlimitedFish));}
    else if(sub==='chores'){line('Walk to the matching room and stay nearby for 8 seconds.');for(const c of unlimitedChores)btn(c.name,()=>startUnlimitedTask('chores',c.id));const h=cityDestination('apartments');if(h)btn('Navigate home',()=>setCityPin(h));}
    else if(sub==='trials'){line('Drive to the start marker, then pass each checkpoint.');for(const t of unlimitedTrials){line(t.name+' · '+t.time+'s · '+money(t.reward)+(u.records[t.id]?' · Best '+Number(u.records[t.id]).toFixed(1)+'s':''));btn('Start '+t.name,()=>startUnlimitedTrial(t.id),'metroPrimary');}}
    else if(sub==='photos'){line(u.photos.length+' / '+unlimitedPhotoTargets().length+' landmarks photographed. Take a photo within 26 m of a landmark.');for(const s of unlimitedPhotoTargets()){line((u.photos.includes(s.id)?'✓ ':'')+s.name);if(!u.photos.includes(s.id))btn('Find '+s.name,()=>setCityPin(s));}btn('Take photo',takeLifePhoto,'metroPrimary');}
    if(unlimitedTask||unlimitedTrial){line(unlimitedHUD());btn('Cancel activity',refresh(cancelUnlimitedTask));}btn('All activities',()=>pageTo('unlimited'));
  }
  """+"// ---------------- INIT & MAIN LOOP ----------------")
    # The user sees the exact expansion name on every edition.
    s=s.replace("Horizon Drive | Adventure Kingdom & 2027","Horizon Drive | Life Unlimited",1)
    return s
for rel in paths:
    f=root/rel
    s=upgrade(f.read_text(encoding="utf-8"))
    for js in re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>',s,flags=re.S|re.I):
        if js.strip():
            with tempfile.NamedTemporaryFile(suffix=".js",mode="w",encoding="utf-8") as t:
                t.write(js);t.flush();subprocess.run(["node","--check",t.name],check=True)
    f.write_text(s,encoding="utf-8")
    print("Life Unlimited syntax passed:",rel)
sw=root/"web/sw.js"
sw.write_text(sw.read_text().replace("horizon-drive-mobile-v5","horizon-drive-mobile-v6"),encoding="utf-8")
