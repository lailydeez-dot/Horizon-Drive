#!/usr/bin/env python3
"""Run deterministic game-system checks in a temporary Canvas-only game page."""
import pathlib, shutil, subprocess, tempfile, sys
root=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "source")
chrome=next((shutil.which(c) for c in ("google-chrome","google-chrome-stable","chromium","chromium-browser") if shutil.which(c)),None)
if not chrome: raise RuntimeError("Chromium is required for the gameplay smoke test")
checks=r"""
  const assert=(v,name)=>{if(!v)throw new Error(name);};
  try{
    assert(WORLD_HALF===15360&&outerTowns.length===24,'Expanded world bounds and settlements');
    assert(outerTowns.every(t=>mainRoutes.some(r=>r.a===t[0]||r.b===t[0])),'New towns connected');
    assert(Number.isFinite(regionalRoadPath({x:NODE.whiteridge.x,z:NODE.whiteridge.z},{x:0,z:24}).length),'Long-distance road path');
    assert(['restaurant','bistro','sushi','diner','dealership','apartments'].every(id=>cityDestination(id)),'City facilities created');
    assert(ownedCar('luxury')&&getProfile().id==='luxury','New starter car');
    setGameState('playing');onFoot=true;
    const dealer=cityDestination('dealership');player.x=dealer.dx;player.z=dealer.dz;save.credits=8000;dealerPurchase('sport');
    assert(save.credits===5200&&ownedCar('sport')&&save.profileId==='sport'&&parkedCar,'Dealership purchase and vehicle collection');
    const r=cityDestination('bistro');player.x=r.dx;player.z=r.dz;assert(enterDining(r),'Restaurant entry');
    lifeState().hunger=10;lifeState().thirst=10;const cash=save.credits;const menu=diningMenu('bistro')[0];assert(startMeal(menu,true),'Meal order');
    stepMeal(2.5);assert(mealAnim&&lifeState().hunger>10&&lifeState().hunger<95,'Gradual eating');
    stepMeal(2.5);assert(!mealAnim&&save.credits===cash-menu[1]&&lifeState().hunger>=94,'Meal complete and fare charged');
    leaveShop();const home=cityDestination('apartments');player.x=home.dx;player.z=home.dz;lifeState().home=true;
    assert(enterHome()&&insideShop.type==='home','Apartment entry');assert(homeGeometry().v.length>10000,'Detailed furnishings');
    if(typeof familyPeople!=='undefined'){
      assert(familyPeople.length===6&&familyPerson('mum')&&familyPerson('bro')&&familyPerson('sis'),'Family contacts available');
      const mesh=homeGeometry();assert(mesh.v.length>200000&&mesh.v.every(Number.isFinite),'Rounded furniture geometry is valid');
      assert(homeLightsOn(),'Home lights default on');save.homeLights=false;assert(!homeLightsOn()&&getDayEnv().day<.9,'Home lighting toggles');save.homeLights=true;
      footView='first';renderHomeSoftware(getCamera(),getDayEnv());const pixels=homeRenderCtx.getImageData(0,0,homeRenderCanvas.width,homeRenderCanvas.height).data;
      const colors=new Set();for(let k=0;k<pixels.length;k+=76)colors.add((pixels[k]<<16)|(pixels[k+1]<<8)|pixels[k+2]);assert(colors.size>25,'Textured apartment renders with material variation');
      openPhone('family');assert(document.getElementById('metroPhoneBody').textContent.includes('Mum')&&document.getElementById('metroPhoneBody').textContent.includes('Brother'),'Family app list');
      assert(familyStartCall('mum')&&familyCall.state==='ringing','Phone starts ringing');assert(familyConnect('mum',familyCallToken)&&familyCall.state==='connected','Family call connects');
      assert(familyReply('mum','home')&&familyRecord('mum').messages.length===3&&familyRecord('mum').calls===1,'Family call and reply saved');
      familyEndCall();assert(!familyCall&&phonePage==='family:mum','Hang up call');assert(familyReply('sis','custom','How are you?')&&familyRecord('sis').messages.length===2,'Custom family message');assert(lifeState().messages[0].from==='Sister','Family reply added to inbox');
      closePhone();assert(!familyCall&&gameState==='playing','Closing phone resumes game');
      const persisted=JSON.parse(localStorage.getItem(SAVE_KEY));assert(persisted.family.mum.calls===1&&persisted.family.sis.messages.length===2,'Family history persists to save');
    }
    if(typeof effectiveQuality==='function'){
      const before=familyRecord('mum').messages.length;assert(!familyReply('mum','custom','')&&!familyReply('mum','custom','   ')&&familyRecord('mum').messages.length===before,'Reject empty and whitespace texts');
      openPhone('family');const calls=familyRecord('mum').calls;
      familyStartCall('mum');const oldToken=familyCallToken;document.getElementById('metroHome').click();
      assert(!familyCall&&!familyConnect('mum',oldToken)&&familyRecord('mum').calls===calls,'Home cancels a pending call');
      familyStartCall('mum');const closedToken=familyCallToken;closePhone();assert(!familyCall&&!familyConnect('mum',closedToken),'Closing phone cancels pending call');
      openPhone('family');familyStartCall('mum');const activeToken=familyCallToken;assert(familyConnect('mum',activeToken)&&!familyConnect('mum',activeToken),'No duplicate call connections');closePhone();
      const oldQuality=save.quality,oldAuto=save.autoGraphics;
      save.quality='high';save.autoGraphics=true;resetAdaptiveGraphics();
      for(let i=0;i<12;i++)recordGraphicsCost(200,10000+i*200);
      assert(effectiveQuality()==='medium'&&save.quality==='high','Adaptive graphics lower effective quality without changing preference');
      save.autoGraphics=false;assert(effectiveQuality()==='high','Manual graphics setting is respected');
      resetAdaptiveGraphics();save.quality=oldQuality;save.autoGraphics=oldAuto;resize();
      assert(homeGeometry(1).v.length<homeGeometry(4).v.length,'Simplified apartment mesh saves triangles');
      const regional=rideDestinations('taxi').filter(d=>d.regional);
      assert(regional.length>=24&&outerTowns.every(t=>regional.some(d=>d.id==='town:'+t[0]))&&!rideDestinations('bus').some(d=>d.regional),'Regional taxi destinations and local-only bus');
      assert(regional.every(d=>Number.isFinite(roadPath({x:0,z:24},{x:d.dx,z:d.dz}).length)),'Every regional taxi destination has a road route');
    }
    lifeState().hunger=5;player.x=3.25;player.z=.5;homeInteract();assert(mealAnim,'Home kitchen meal');stepMeal(5);assert(lifeState().hunger>=79,'Home meal restores needs');leaveShop();
    const ped=people.find(p=>p.town==='city');player.x=ped.x-.65;player.z=ped.z;player.yaw=Math.PI/2;resetAttack();attackAction();stepShopCombat(.22);
    assert(ped.reactionT>0||people.some(p=>p.reactionT>0),'Punch contact and NPC reaction');
    assert(humanGeometry(2,1).v.length>10000&&variantCarGeometry(carGeometry(),'suv').v.length>10000,'NPC and car geometry');
    if(typeof effectiveQuality==='function'){
      player.x=8.7;player.z=24;player.y=walkGround(player.x,player.z)+.7;save.credits=8000;onFoot=true;cityRide=null;
      openPhone('taxi');const far=cityDestination('town:whiteridge');
      assert(Array.from(document.querySelectorAll('#metroPhoneBody option')).some(o=>o.value===far.id),'Regional destination visible in taxi app');
      closePhone();requestCityRide(far.id,'bus');assert(!cityRide,'Regional bus request blocked');
      requestCityRide(far.id,'taxi');assert(cityRide&&cityRide.dest.id===far.id,'Regional taxi dispatched');
      let loops=0;while(cityRide.state==='approach'&&loops++<300)stepCityLife(.5);
      assert(cityRide.state==='waiting','Taxi reaches pickup');player.x=cityRide.x;player.z=cityRide.z;
      const paid=cityRide.fare,credits=save.credits;assert(boardCityRide()&&cityRide.state==='riding'&&save.credits===credits-paid,'Regional taxi boards and charges once');
      const ride=cityRide;loops=0;while(loops++<30000&&!drivePath(ride,1,32)){}
      assert(loops<30000&&Math.hypot(ride.x-far.dx,ride.z-far.dz)<30,'Taxi drives to regional town');leaveCityRide();assert(!cityRide&&Math.hypot(player.x-far.dx,player.z-far.dz)<30,'Regional taxi arrival');
    }
    const result=document.createElement('pre');result.id='horizonSmoke';result.textContent='HORIZON_SMOKE_PASS';document.body.append(result);
  }catch(e){const result=document.createElement('pre');result.id='horizonSmoke';result.textContent='HORIZON_SMOKE_FAIL '+e.message;document.body.append(result);}
"""
for rel in ("web/index.html","web/pc.html"):
    s=(root/rel).read_text()
    s=s.replace("setRendererMode(save.rendererPref || 'auto');","save.quality='low';setRendererMode('canvas2d');",1)
    i=s.rfind("  requestAnimationFrame(frame);")
    if i<0:raise RuntimeError("Missing frame marker "+rel)
    s=s[:i]+checks+s[i:].replace("  requestAnimationFrame(frame);","",1)
    with tempfile.TemporaryDirectory() as d:
        f=pathlib.Path(d)/"test.html";f.write_text(s,encoding="utf-8")
        cmd=[chrome,"--headless","--no-sandbox","--disable-gpu","--disable-dev-shm-usage","--no-first-run","--user-data-dir="+d+"/profile","--allow-file-access-from-files","--virtual-time-budget=3000","--dump-dom",f.as_uri()]
        p=subprocess.run(cmd,capture_output=True,text=True,timeout=120)
        import re
        result=re.search(r'<pre id="horizonSmoke">(.*?)</pre>',p.stdout,re.S)
        print(rel, result.group(1) if result else p.stderr[-1500:])
        if not result or result.group(1)!="HORIZON_SMOKE_PASS":raise RuntimeError("Game smoke test failed: "+rel)
