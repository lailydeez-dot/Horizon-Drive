#!/usr/bin/env python3
"""Regression tests for City Life 70. Every feature and ability is exercised."""
import pathlib,shutil,subprocess,tempfile,sys,re
root=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "source")
chrome=next((shutil.which(c) for c in ("google-chrome","google-chrome-stable","chromium","chromium-browser") if shutil.which(c)),None)
if not chrome:raise RuntimeError("Chromium missing")
checks=r"""
 const assert=(ok,msg)=>{if(!ok)throw Error(msg);};
 try{
  setGameState('playing');onFoot=true;cityRide=null;player.x=0;player.z=24;player.y=walkGround(0,24)+.7;player.yaw=0;player.speed=0;save.credits=20000;energy=100;
  const m=megaState(),u=unlimitedState(),l=lifeState();u.cooldowns={};u.uses={};
  assert(megaFeatures.length===35&&new Set(megaFeatures.map(f=>f[0])).size===35,'35 distinct feature pages');
  assert(megaAbilities.length===35&&new Set([...megaAbilities,...unlimitedAbilities].map(a=>a.id)).size===50,'35 new and 50 total skills');
  const stores=shops.filter(s=>s.id.startsWith('mega-'));
  assert(stores.length===12&&stores.every(s=>SHOP_TYPES[s.type].itemIds.length===2&&footClear(s.dx,s.dz,true)),'12 walkable shops, 24 products');
  for(const store of stores){const geo=shopExteriorGeometry(store.type);assert(geo.v.length>1000&&geo.v.every(Number.isFinite),'Storefront mesh '+store.type);}
  openPhone('mega');assert(document.getElementById('metroPhoneBody').textContent.includes('35 new features'),'City Life app');
  for(const [id,name] of megaFeatures){navigatePhone('mega:'+id);assert(document.getElementById('metroPhoneTitle').textContent===name,'Feature page '+id);}
  navigatePhone('mega:shops');assert(document.getElementById('metroPhoneBody').textContent.includes('Golden Crust Bakery'),'Shop directory');closePhone();
  // All purchases use real store interiors and balances.
  megaBasket();const beforeCash=save.credits;
  for(const s of stores){
    player.x=s.dx;player.z=s.dz;player.y=walkGround(player.x,player.z)+.7;assert(enterShop(s),'Enter '+s.name);openShopPanel('buy');
    for(const id of SHOP_TYPES[s.type].itemIds){const g=GOODS[id],cash=save.credits;assert(buyGood(id)&&shopOwned(id)>0&&save.credits===cash-g.price,'Purchase '+g.name);}
    setGameState('playing');if(s.type==='pet')assert(megaPet('adopt'),'Adopt virtual pet');leaveShop();
  }
  assert(m.spending===beforeCash-save.credits-80&&m.loyalty>=30,'Purchase ledger and loyalty');
  assert(megaClaimBasket()&&!megaClaimBasket(),'Basket challenge reward once');
  assert(megaRedeem(),'Loyalty reward');assert(megaList('mega_bread')&&m.list.includes('mega_bread')&&megaList('mega_bread')&&!m.list.includes('mega_bread'),'Shopping list');
  const bakery=stores.find(s=>s.type==='bakery');player.x=bakery.dx;player.z=bakery.dz;assert(enterShop(bakery),'Return to bakery');megaAdd('mega_bread');const resaleCash=save.credits;assert(megaSell('mega_bread')&&save.credits===resaleCash+4,'Resale');leaveShop();
  const bond=familyRecord('mum').bond;assert(megaGift('mega_flowers','mum')&&familyRecord('mum').bond>bond,'Family gifts');
  // Purchased consumables have game effects and generate recycling.
  l.thirst=10;const recycled=m.recycle;useGood('mega_icedTea');assert(l.thirst===42&&m.recycle===recycled+1,'Use purchased drink');
  const home=cityDestination('apartments');player.x=home.dx;player.z=home.dz;l.home=true;assert(enterHome(),'Apartment entry');
  assert(megaPantry('mega_produce',true)&&m.pantry.mega_produce===1&&megaPantry('mega_produce',false)&&megaHas('mega_produce'),'Pantry stores and retrieves');
  assert(megaRecipe('sandwich')&&mealAnim&&!megaHas('mega_bread')&&!megaHas('mega_produce'),'Recipe consumes ingredients');stepMeal(5.1);
  assert(megaPlant()&&m.garden.planted,'Plant garden');
  assert(useUnlimitedAbility('mega_grow')&&m.garden.elapsed===20,'Garden Boost');stepMega(40.1);assert(megaHarvest()&&shopOwned('mega_produce')===3,'Harvest vegetables');
  m.pet.food=30;m.pet.happy=30;assert(megaPet('feed')&&m.pet.food===70&&megaPet('play')&&m.pet.happy===60,'Pet care');
  assert(useUnlimitedAbility('mega_petbond')&&m.pet.happy===85,'Pet Bond');
  for(const id of ['tea','reading','meditation','laundry']){assert(megaStartTask(id),'Start '+id);stepMega(16);assert(!megaTask&&m.done[id]===1,'Complete '+id);}
  m.alarm=1;stepMega(1.1);assert(m.alarm===0,'Countdown timer');
  leaveShop();player.x=-120;player.z=104;megaAdd('mega_bread');assert(megaStartTask('picnic'),'Picnic at park');stepMega(10.1);assert(m.done.picnic===1,'Picnic complete');
  player.x=-120;player.z=90;assert(megaRecycle()&&m.recycle===0,'Recycling redemption');
  // On-foot abilities and all support skills use the shared cooldown mechanism.
  player.x=0;player.z=24;player.y=walkGround(0,24)+.7;player.yaw=0;energy=100;
  const footIds=['stride','agility','softland','stepup','footstop','retreat','side','recover','foodsave','watersave','wellguard','portrait','snapshot','checkin','kit','coupon'];
  for(const k of footIds){if(phoneOpen)closePhone();assert(useUnlimitedAbility('mega_'+k),'Use ability '+k);assert(abilityRemaining('mega_'+k)>0&&!useUnlimitedAbility('mega_'+k),'Cooldown '+k);}
  assert(footView==='portrait'&&photoPending,'Portrait and photo ability');photoPending=false;
  const guide=['findclinic','findfood','findfuel','findstore','findhome','findtown'];
  for(const k of guide){assert(useUnlimitedAbility('mega_'+k)&&cityPin,'GPS skill '+k);}
  assert(megaBuff('stride')&&megaBuff('agility')&&megaBuff('coupon'),'Active buffs');
  const cash=save.credits;player.x=bakery.dx;player.z=bakery.dz;assert(enterShop(bakery),'Voucher shop');openShopPanel('buy');assert(buyGood('mega_bread')&&save.credits===cash-Math.ceil(8*.8)&&!megaBuff('coupon'),'Coupon applied once');setGameState('playing');leaveShop();
  onFoot=false;player.x=0;player.z=24;player.y=walkGround(0,24)+.7;player.yaw=0;player.vx=0;player.vz=10;player.speed=10;
  for(const k of ['eco','wetgrip','offroad','reverse','tightturn','driftctrl','launch','crashguard','cruise','brakeassist','parkmode'])assert(useUnlimitedAbility('mega_'+k)&&megaBuff(k),'Vehicle skill '+k);
  assert(megaCruise>4&&megaAbilities.every(a=>u.uses[a.id]===1),'All 35 new abilities executed');
  // Check physical integration and gameplay statistics.
  m.limiter=30;keys.up=true;player.vz=20;player.speed=20;stepPhysics(.1);keys.up=false;assert(player.speed<=12/3.6+.1,'Parking mode speed cap');
  unlimitedEffects.mega_parkmode=0;stepPhysics(.1);assert(player.speed<=30/3.6+.2,'Persistent speed limiter');
  keys.down=true;stepPhysics(.1);keys.down=false;assert(!megaBuff('cruise'),'Brake cancels cruise');
  m.limiter=0;unlimitedEffects.mega_cruise=0;const car=save.profileId,dist0=m.odometer[car]||0;megaLastPos={mode:'car',x:0,z:24};player.x=0;player.z=26;player.speed=10;stepMega(.2);assert(m.odometer[car]>=dist0+2&&m.topSpeed>=36,'Odometer and speed record');
  const fuel=cityDestination('fuel');player.x=fuel.dx;player.z=fuel.dz;player.speed=0;player.hp=getProfile().hp*.5;
  assert(megaService()&&player.hp===getProfile().hp&&m.service.length===1,'Maintenance history');assert(megaWash()&&m.wash===1&&megaCarColor().every(Number.isFinite),'Car wash affects paint');
  assert(megaPaint()&&m.paints.includes(save.paint),'Save paint preset');
  assert(megaParkingStart(),'Start parking challenge');player.x=megaParking.x;player.z=megaParking.z;player.speed=0;stepMega(3.1);assert(!megaParking&&m.done.parking===1,'Precision parking completion');
  onFoot=true;player.x=0;player.z=24;player.speed=1;megaLastPos={mode:'foot',x:0,z:23};const walked=m.walked;stepMega(1);assert(m.walked>=walked+1,'Walking tracker');
  assert(megaSaveNote('My favourite place')&&m.notes[0].name==='My favourite place'&&megaJournal('A day in Horizon')&&m.journal.length===1,'Map notes and journal');
  m.trip=[cityDestination('park'),cityDestination('themepark')].map(s=>({id:s.id,name:s.name,dx:s.dx,dz:s.dz}));m.tripActive=true;
  for(const s of [...m.trip]){player.x=s.dx;player.z=s.dz;stepMega(.1);}assert(!m.tripActive&&m.done.trip===1,'Multi-stop route completed');
  const town=cityDestination('town:whiteridge');player.x=town.dx;player.z=town.dz;stepMega(2.1);assert(m.stamps.includes(town.id),'Regional passport stamp');
  player.x=0;player.z=24;assert(megaErrandStart(),'Start errand');player.x=megaErrand.pick.dx;player.z=megaErrand.pick.dz;assert(megaInteract()&&megaErrand.stage===1,'Parcel pickup');player.x=megaErrand.drop.dx;player.z=megaErrand.drop.dz;assert(megaInteract()&&!megaErrand&&m.done.errand===1,'Parcel delivery');
  assert(megaAttendance()&&!megaAttendance(),'Daily streak reward once');for(const q of megaQuiz)assert(megaAnswer(q[2]),'Quiz answer');assert(m.quiz.score===megaQuiz.length&&m.quiz.claimed,'Quiz score and reward');
  assert(megaClaimWeekly()&&!megaClaimWeekly(),'Weekly challenge reward once');
  openPhone('mega:budget');let input=document.querySelector('#metroPhoneBody input');input.value='350';[...document.querySelectorAll('#metroPhoneBody button')].find(b=>b.textContent==='Set budget').click();assert(m.budget===350,'Budget input');
  navigatePhone('mega:goal');input=document.querySelector('#metroPhoneBody input');input.value='5000';[...document.querySelectorAll('#metroPhoneBody button')].find(b=>b.textContent==='Set target').click();assert(m.goal===5000,'Savings goal input');
  l.photos=[{image:'data:image/jpeg;base64,abc',place:'Park',time:'12:00'}];navigatePhone('mega:captions');input=document.querySelector('#metroPhoneBody input');input.value='A sunny afternoon';[...document.querySelectorAll('#metroPhoneBody button')].find(b=>b.textContent==='Save caption').click();assert(Object.values(m.captions)[0]==='A sunny afternoon','Photo caption saved');
  closePhone();persistSave();const saved=JSON.parse(localStorage.getItem(SAVE_KEY)).mega;assert(saved.weekly.claimed&&saved.stamps.includes(town.id)&&saved.budget===350&&saved.goal===5000&&saved.pet.adopted&&saved.paints.length===1,'Save persistence');
  const result=document.createElement('pre');result.id='megaSmoke';result.textContent='CITY_LIFE_70_PASS';document.body.append(result);
 }catch(e){const result=document.createElement('pre');result.id='megaSmoke';result.textContent='CITY_LIFE_70_FAIL '+e.message+' '+e.stack;document.body.append(result);}
"""
for rel in ("web/index.html","web/pc.html"):
 s=(root/rel).read_text(encoding="utf-8").replace("setRendererMode(save.rendererPref || 'auto');","save.quality='low';setRendererMode('canvas2d');",1)
 i=s.rfind("  requestAnimationFrame(frame);")
 if i<0:raise RuntimeError("Missing frame anchor")
 s=s[:i]+checks+s[i:].replace("  requestAnimationFrame(frame);","",1)
 with tempfile.TemporaryDirectory() as d:
  p=pathlib.Path(d)/"test.html";p.write_text(s,encoding="utf-8")
  cmd=[chrome,"--headless","--no-sandbox","--disable-gpu","--disable-dev-shm-usage","--no-first-run","--user-data-dir="+d+"/profile","--allow-file-access-from-files","--virtual-time-budget=4000","--dump-dom",p.as_uri()]
  result=subprocess.run(cmd,capture_output=True,text=True,timeout=180)
  m=re.search(r'<pre id="megaSmoke">(.*?)</pre>',result.stdout,re.S)
  print(rel,m.group(1) if m else result.stderr[-2000:])
  if not m or m.group(1)!="CITY_LIFE_70_PASS":raise RuntimeError("City Life 70 failed: "+rel)
