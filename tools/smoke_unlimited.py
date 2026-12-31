#!/usr/bin/env python3
"""Exercise every new ability and feature on both browser editions."""
import pathlib, shutil, subprocess, tempfile, sys, re
root=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "source")
chrome=next((shutil.which(c) for c in ("google-chrome","google-chrome-stable","chromium","chromium-browser") if shutil.which(c)),None)
if not chrome: raise RuntimeError("Chromium not found")
checks=r"""
  const assert=(v,name)=>{if(!v)throw Error(name);};
  try{
    setGameState('playing');onFoot=true;parkedCar=null;cityRide=null;player.x=0;player.z=24;player.y=walkGround(0,24)+.7;player.yaw=0;footJump=0;energy=100;save.credits=8000;
    const u=unlimitedState(),l=lifeState();u.cooldowns={};u.uses={};u.caches=[];u.photos=[];u.badges=[];u.counts={};u.daily={day:unlimitedDay(),activities:0,abilities:0,claimed:false};
    assert(unlimitedAbilities.length===15&&new Set(unlimitedAbilities.map(a=>a.id)).size===15&&unlimitedFeaturePages.length===11,'15 distinct abilities and 12 feature systems');
    openPhone('skills');assert(document.querySelector('#metroPhoneBody').textContent.includes('Turbo Boost'),'Skills phone app');
    assert(setUnlimitedQuick('sprint')&&useUnlimitedAbility('sprint')&&unlimitedBuff('sprint')&&energy===90,'Sprint boost activates and costs energy');
    assert(!useUnlimitedAbility('sprint'),'Cooldown blocks repeated use');
    stepUnlimited(12.1);assert(!unlimitedBuff('sprint'),'Sprint boost expires');
    player.yaw=0;const ox=player.x,oz=player.z;
    assert(useUnlimitedAbility('dash')&&Math.hypot(player.x-ox,player.z-oz)>2&&footClear(player.x,player.z),'Dash moves through clear space');
    assert(useUnlimitedAbility('jump')&&footJumpV===6.5,'High jump impulse');
    footJump=footJumpV=0;assert(useUnlimitedAbility('endurance')&&unlimitedBuff('endurance'),'Endurance buff');
    energy=20;assert(useUnlimitedAbility('breathe')&&energy===45,'Second Wind restores energy');
    l.wellness=20;assert(useUnlimitedAbility('aid')&&l.wellness===45,'First Aid restores wellness');
    l.thirst=20;assert(useUnlimitedAbility('hydrate')&&l.thirst===50,'Hydration reserve');
    l.hunger=20;assert(useUnlimitedAbility('snack')&&l.hunger===45,'Emergency snack');
    assert(unlimitedCaches().length===6,'Six safe cache locations');
    assert(useUnlimitedAbility('scan')&&cityPin.id.startsWith('cache:'),'Explorer scan marks cache');
    parkedCar={x:0,z:30,y:.7,yaw:0,wheelSpin:0};assert(useUnlimitedAbility('locate')&&cityPin.id==='mycar','Locate parked car');
    assert(!useUnlimitedAbility('turbo'),'Turbo requires vehicle');
    onFoot=false;parkedCar=null;cityFuel=50;player.speed=0;player.hp=getProfile().hp*.4;
    assert(useUnlimitedAbility('turbo')&&unlimitedBuff('turbo'),'Turbo boost');
    assert(useUnlimitedAbility('grip')&&unlimitedBuff('grip'),'Traction assist');
    player.vx=10;player.vz=0;player.speed=10;assert(useUnlimitedAbility('brake')&&Math.abs(player.speed-1.5)<.001,'Emergency braking');
    player.vx=player.vz=player.speed=0;const hp=player.hp;assert(useUnlimitedAbility('repair')&&player.hp>hp,'Roadside repair');
    assert(useUnlimitedAbility('fuel')&&cityFuel===70,'Reserve fuel');
    assert(Object.keys(u.uses).length===15&&unlimitedAchievements().find(a=>a[0]==='skilled')[2]===15,'All 15 abilities exercised');
    const cash=save.credits,bank=save.cityBank;
    assert(unlimitedTransfer('deposit',250)&&save.credits===cash-250&&save.cityBank===bank+250,'Deposit balances');
    assert(unlimitedTransfer('withdraw',250)&&save.credits===cash&&save.cityBank===bank&&u.ledger.length===2,'Withdrawal and ledger');
    assert(!unlimitedTransfer('deposit',-10)&&!unlimitedTransfer('withdraw',1e8),'Reject invalid transfers');
    const service=cityDestination('workshop')||cityDestination('dealership');
    player.x=service.dx;player.z=service.dz;const p0=getProfile(),tuningCash=save.credits;
    assert(unlimitedTune('engine')&&getProfile().accel>p0.accel&&save.credits===tuningCash-350,'Engine upgrade affects physics');
    assert(unlimitedTune('brakes')&&getProfile().brake>p0.brake&&unlimitedTune('tires')&&getProfile().grip>p0.grip,'Brake and tyre upgrades affect physics');
    const garden=cityDestination('park');
    assert(unlimitedFavorite(garden)&&!unlimitedFavorite(garden)&&u.favorites.length===1,'Saved GPS favorites, deduplicated');
    setCityPin(u.favorites[0]);assert(cityPin.id==='park','Favorite GPS destination');
    onFoot=true;const c=unlimitedCaches()[0];player.x=c.dx;player.z=c.dz;const cc=save.credits;
    assert(collectNearbyCache()&&u.caches.includes(c.id)&&save.credits===cc+c.reward&&!collectNearbyCache(),'One-time cache rewards');
    player.x=garden.dx;player.z=garden.dz;assert(checkPhotoChallenge()&&u.photos.includes('park')&&!checkPhotoChallenge(),'One-time landmark photo challenge');
    player.x=-120;player.z=104;player.y=walkGround(player.x,player.z)+.7;assert(startUnlimitedTask('fitness'),'Fitness challenge starts');
    for(let i=0;i<80&&unlimitedTask;i++){player.x=-120+((i%2)?1:0);player.speed=4;stepUnlimited(.25);}
    assert(!unlimitedTask&&u.counts.fitness===1,'Fitness progress uses movement');
    player.x=unlimitedFishSpot.dx;player.z=unlimitedFishSpot.dz;player.speed=0;
    assert(footClear(player.x,player.z,true)&&startUnlimitedTask('fishing'),'Fishing spot walkable and cast line');
    stepUnlimited(12.1);assert(!unlimitedTask&&u.fish===1,'Fishing yields catch');
    const sale=save.credits;assert(sellUnlimitedFish()&&u.fish===0&&save.credits===sale+14,'Fish exchange');
    const home=cityDestination('apartments');player.x=home.dx;player.z=home.dz;lifeState().home=true;assert(enterHome(),'Apartment accessible');
    player.x=unlimitedChores[0].x;player.z=unlimitedChores[0].z;
    assert(startUnlimitedTask('chores','bed'),'Start home chore');stepUnlimited(8.1);assert(!unlimitedTask&&u.counts.chores===1,'Home chore completes');leaveShop();
    onFoot=false;player.speed=0;activeMission=null;assert(startUnlimitedTrial('cityloop'),'Driving trial starts');
    for(const point of unlimitedTrials[0].points){player.x=point.x;player.z=point.z;stepUnlimited(1);}
    assert(!unlimitedTrial&&u.records.cityloop>0&&u.counts.trials===1,'Timed checkpoints and personal best');
    assert(u.daily.activities>=2&&u.daily.abilities>=3&&claimUnlimitedDaily()&&!claimUnlimitedDaily(),'Daily contract claimed only once');
    assert(claimUnlimitedBadge('skilled')&&!claimUnlimitedBadge('skilled'),'Milestone achievement claimed only once');
    openPhone('unlimited');assert(document.getElementById('metroPhoneBody').textContent.includes('Driving time trials'),'All activity systems reachable');
    for(const [id,name] of unlimitedFeaturePages){navigatePhone('unlimited:'+id);assert(document.getElementById('metroPhoneTitle').textContent===name,'App page '+id);}
    closePhone();persistSave();
    const saved=JSON.parse(localStorage.getItem(SAVE_KEY)).unlimited;assert(saved.badges.includes('skilled')&&saved.daily.claimed&&saved.ledger.length===2&&saved.favorites.length===1&&saved.records.cityloop&&Object.keys(saved.uses).length===15,'Expansion saves survive persistence');
    const out=document.createElement('pre');out.id='unlimitedSmoke';out.textContent='LIFE_UNLIMITED_PASS';document.body.append(out);
  }catch(e){const out=document.createElement('pre');out.id='unlimitedSmoke';out.textContent='LIFE_UNLIMITED_FAIL '+e.message+' '+e.stack;document.body.append(out);}
"""
for rel in ("web/index.html","web/pc.html"):
    s=(root/rel).read_text(encoding="utf-8")
    s=s.replace("setRendererMode(save.rendererPref || 'auto');","save.quality='low';setRendererMode('canvas2d');",1)
    i=s.rfind("  requestAnimationFrame(frame);")
    if i<0:raise RuntimeError("Frame marker missing "+rel)
    s=s[:i]+checks+s[i:].replace("  requestAnimationFrame(frame);","",1)
    with tempfile.TemporaryDirectory() as d:
        p=pathlib.Path(d)/"test.html";p.write_text(s,encoding="utf-8")
        cmd=[chrome,"--headless","--no-sandbox","--disable-gpu","--disable-dev-shm-usage","--no-first-run","--user-data-dir="+d+"/profile","--allow-file-access-from-files","--virtual-time-budget=3000","--dump-dom",p.as_uri()]
        result=subprocess.run(cmd,capture_output=True,text=True,timeout=150)
        m=re.search(r'<pre id="unlimitedSmoke">(.*?)</pre>',result.stdout,re.S)
        print(rel,m.group(1) if m else result.stderr[-1800:])
        if not m or m.group(1)!="LIFE_UNLIMITED_PASS":raise RuntimeError("Expansion test failed: "+rel)
