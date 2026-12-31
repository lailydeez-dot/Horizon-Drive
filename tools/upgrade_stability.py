#!/usr/bin/env python3
"""Horizon Drive stability update, applied after Home & Family."""
import pathlib,re,sys,subprocess,tempfile
root=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "source")
paths=["web/index.html","web/pc.html","android/app/src/main/assets/game.html","ios/HorizonDrive/game.html"]
def upgrade(s):
    if "HORIZON_STABILITY_V4" in s:return s
    def rep(a,b):
        nonlocal s
        if a not in s:raise RuntimeError("Missing anchor: "+a[:110])
        s=s.replace(a,b,1)
    # All navigation paths share the same cancellation guard; stale timers cannot connect twice.
    rep("const pageTo=p=>{phonePage=p;renderPhone()};","const pageTo=p=>{navigatePhone(p);};")
    rep("document.getElementById('metroHome').onclick=()=>{phonePage='home';renderPhone()};","document.getElementById('metroHome').onclick=()=>navigatePhone('home');")
    rep("phoneOpen=true;phonePage=page;setGameState('phone');","phoneOpen=true;if(familyCall&&page!=='familycall:'+familyCall.id)cancelFamilyCall();phonePage=page;setGameState('phone');")
    rep("function closePhone(){familyCallToken++;familyCall=null;","function closePhone(){cancelFamilyCall();")
    rep("const title=document.getElementById('metroPhoneTitle');const page=phonePage;","const title=document.getElementById('metroPhoneTitle');const page=phonePage;if(familyCall&&page!=='familycall:'+familyCall.id)cancelFamilyCall();")
    rep("if(token!==familyCallToken||familyCall?.id!==id)return false;","if(token!==familyCallToken||familyCall?.id!==id||familyCall.state!=='ringing'||!phoneOpen||phonePage!=='familycall:'+id)return false;")
    rep("function familyEndCall(){const id=familyCall?.id;familyCallToken++;familyCall=null;","function familyEndCall(){const id=familyCall?.id;cancelFamilyCall();")
    rep("const sent=String(text||choices[kind]||'Hi!').trim().slice(0,160);if(!sent)return false;","const sent=String(kind==='custom'?(text??''):(choices[kind]??'')).trim().slice(0,160);if(!sent){phoneNotice('Write a message first.');return false;}")
    rep("if(s!=='phone'&&phoneOpen){phoneOpen=false;","if(s!=='phone'&&phoneOpen){cancelFamilyCall();phoneOpen=false;")
    # Prevent an old family conversation from appearing after a save reset.
    rep("function resetLifePlus(){mealAnim=null;","function resetLifePlus(){cancelFamilyCall();mealAnim=null;")
    # Regional taxi list is separate from municipal services and bus routes.
    rep("function cityDestination(id){return cityDestinations().find(s=>s.id===id)}",
        """function regionalRideDestinations(){return TOWNS.map(n=>({id:'town:'+n.id,name:n.name,dx:n.x,dz:n.z,desc:'Regional town',color:'#a5d8ee',regional:true}));}
  function rideDestinations(type='taxi'){const local=cityDestinations();return type==='bus'?local:[...local,...regionalRideDestinations()];}
  function cityDestination(id){return cityDestinations().find(s=>s.id===id)||regionalRideDestinations().find(s=>s.id===id);}""")
    rep("const dest=cityDestination(id);if(!dest)return;","const dest=cityDestination(id);if(!dest)return false;if(type==='bus'&&dest.regional){phoneNotice('City shuttles stay in Horizon City. Choose a taxi for regional travel.');return false;}")
    rep("const fare=rideFare(dest,type);if(save.credits<fare)","const fare=rideFare(dest,type);if(!Number.isFinite(fare)){phoneNotice('No road connection is available.');return false;}if(save.credits<fare)")
    rep("for(const d of cityDestinations()){const o=document.createElement('option');","for(const d of rideDestinations(type)){const o=document.createElement('option');")
    rep("estimate.textContent='Estimated fare '+money(rideFare(d,type))+' · '+Math.round(roadPath(outdoorPose||player,{x:d.dx,z:d.dz}).length)+' m by road';",
        "const length=roadPath(outdoorPose||player,{x:d.dx,z:d.dz}).length,fare=rideFare(d,type);estimate.textContent=Number.isFinite(length)&&Number.isFinite(fare)?'Estimated fare '+money(fare)+' · '+(length>=1000?(length/1000).toFixed(1)+' km':Math.round(length)+' m')+' by road':'No road connection available';")
    rep("for(const s of cityDestinations()){const row=phoneBtn","for(const s of rideDestinations('taxi')){const row=phoneBtn")
    # Return to the original destination precisely when a safe path exists. Preserve apartment handling.
    # Adaptive graphics: never overwrite the saved graphics preference. Renderers consult the
    # effective quality while the user chooses the upper limit.
    s=s.replace("save.quality===","effectiveQuality()===").replace("save.quality!==","effectiveQuality()!==").replace("q=save.quality,ultra","q=effectiveQuality(),ultra")
    rep("const setQualityLabel=()=>qualityBtn.textContent='QUALITY: '+save.quality.toUpperCase();",
        "const setQualityLabel=()=>{qualityBtn.textContent='QUALITY: '+effectiveQuality().toUpperCase()+(save.autoGraphics!==false&&effectiveQuality()!==save.quality?' (AUTO)':'');};")
    rep("save.quality=list[(list.indexOf(save.quality)+1)%list.length];","save.quality=list[(list.indexOf(save.quality)+1)%list.length];resetAdaptiveGraphics();")
    rep("save.quality = document.getElementById('qualitySel').value;","save.quality = document.getElementById('qualitySel').value;resetAdaptiveGraphics();")
    rep("title.textContent='Player status';line('Energy '","title.textContent='Player status';line('Graphics: '+effectiveQuality().toUpperCase()+' · '+(save.autoGraphics!==false?'Adaptive':'Manual'));btn(save.autoGraphics!==false?'Disable automatic graphics':'Enable automatic graphics',()=>{save.autoGraphics=save.autoGraphics===false;resetAdaptiveGraphics();persistSave();resize();setQualityLabel();renderPhone();});line('Energy '")
    # Allocate one persistent image per apartment buffer size rather than every frame.
    rep("let homeRenderCanvas=null,homeRenderCtx=null,homeDepth=null;","let homeRenderCanvas=null,homeRenderCtx=null,homeDepth=null,homeImage=null;")
    rep("homeDepth=new Float32Array(w*h);}","homeDepth=new Float32Array(w*h);homeImage=null;}")
    rep("const image=homeRenderCtx.createImageData(w,h),px=image.data,","const image=homeImage||(homeImage=homeRenderCtx.createImageData(w,h)),px=image.data,")
    rep("textured=mat===MAT.bark||mat===MAT.fabric||mat===MAT.stone||mat===MAT.metal;","textured=effectiveQuality()!=='low'&&(mat===MAT.bark||mat===MAT.fabric||mat===MAT.stone||mat===MAT.metal);")
    if "Math.sqrt(420000/(W*H))" in s:
        rep("Math.sqrt(420000/(W*H))","Math.sqrt((effectiveQuality()==='low'?65000:effectiveQuality()==='medium'?140000:effectiveQuality()==='high'?260000:420000)/(W*H))")
    else:
        rep("effectiveQuality()==='low'?110000:effectiveQuality()==='medium'?180000:effectiveQuality()==='high'?280000:420000","effectiveQuality()==='low'?65000:effectiveQuality()==='medium'?140000:effectiveQuality()==='high'?260000:420000")
    rep("function homeGeometry(){","function homeGeometry(detail=4){")
    rep("C(c),m,r,4,yaw);","C(c),m,r,detail,yaw);")
    rep("let homeRenderCanvas=null,homeRenderCtx=null,homeDepth=null,homeImage=null;","let homeRenderCanvas=null,homeRenderCtx=null,homeDepth=null,homeImage=null,homeLowMesh=null;")
    rep("draw(getShopCPU().inner.home);","draw(effectiveQuality()==='low'?(homeLowMesh||(homeLowMesh=homeGeometry(1))):getShopCPU().inner.home);")
    # Reduce software mesh cache growth on lower settings. The terrain is regenerated on demand.
    rep("if(softwareGeoCache.size>160)softwareGeoCache.delete(softwareGeoCache.keys().next().value)","while(softwareGeoCache.size>(effectiveQuality()==='low'?60:effectiveQuality()==='medium'?100:160))softwareGeoCache.delete(softwareGeoCache.keys().next().value)")
    rep("if(regionMeshCache.size>100){","const cacheLimit=effectiveQuality()==='low'?48:effectiveQuality()==='medium'?75:100;if(regionMeshCache.size>cacheLimit){")
    rep("while(regionMeshCache.size>85&&old.length)","while(regionMeshCache.size>Math.floor(cacheLimit*.85)&&old.length)")
    # Skip needless PC world rendering while a full-screen menu is open; mobile already throttles.
    if "let lastT = performance.now();" in s:
        rep("let lastT = performance.now();","let lastT = performance.now(),pcLastState='',pcLastHUD=-Infinity;")
        rep("function frame(now) {\n    const dt","function frame(now) {\n    requestAnimationFrame(frame);\n    const dt")
        rep("lastT = now;\n\n    if (gameState", "lastT = now;\n    if(document.hidden)return;const changed=gameState!==pcLastState;pcLastState=gameState;if(gameState!=='playing'&&gameState!=='title'&&!changed)return;\n\n    if (gameState")
        rep("    drawMinimap();\n    updateHUD();updateCityHUD();lifeHud();\n    requestAnimationFrame(frame);","    if(changed||now-pcLastHUD>85){drawMinimap();updateHUD();updateCityHUD();lifeHud();pcLastHUD=now;}")
    rep("    if (activeRenderer === 'webgl' && gfx) renderCinematic(cam, env);\n    else renderSoftware(cam, env);","    const graphicsStart=performance.now();if (activeRenderer === 'webgl' && gfx) renderCinematic(cam, env);\n    else renderSoftware(cam, env);\n    if(gameState==='playing')recordGraphicsCost(performance.now()-graphicsStart,now);")
    # Function declarations are available to early renderer setup, var defaults are safe.
    marker="// ---------------- INIT & MAIN LOOP ----------------"
    rep(marker,r"""
  // HORIZON_STABILITY_V4
  function cancelFamilyCall(){familyCallToken++;familyCall=null;}
  function navigatePhone(page){if(familyCall&&page!=='familycall:'+familyCall.id)cancelFamilyCall();phonePage=page;renderPhone();}
  var adaptiveDrop=0,adaptiveSlow=0,adaptiveFast=0,adaptiveLast=-Infinity;
  function effectiveQuality(){
    const list=['low','medium','high','ultra'],index=Math.max(0,list.indexOf(save.quality));
    return list[Math.max(0,index-(save.autoGraphics===false?0:(adaptiveDrop||0)))];
  }
  function resetAdaptiveGraphics(){adaptiveDrop=adaptiveSlow=adaptiveFast=0;adaptiveLast=-Infinity;}
  function recordGraphicsCost(ms,now){
    if(save.autoGraphics===false||!Number.isFinite(ms))return;
    const mobile=typeof mobileLastDraw!=='undefined',target=mobile?1000/([30,45,60].includes(save.mobileFps)?save.mobileFps:30):1000/60;
    if(ms>target*1.15){adaptiveSlow++;adaptiveFast=0;}else if(ms<target*.48){adaptiveFast++;adaptiveSlow=Math.max(0,adaptiveSlow-1);}else{adaptiveSlow=Math.max(0,adaptiveSlow-1);adaptiveFast=0;}
    const maxDrop=Math.max(0,['low','medium','high','ultra'].indexOf(save.quality));
    if(adaptiveSlow>=12&&now-adaptiveLast>2500&&adaptiveDrop<maxDrop){adaptiveDrop++;adaptiveSlow=adaptiveFast=0;adaptiveLast=now;resize();setQualityLabel();}
    else if(adaptiveFast>=180&&adaptiveDrop>0&&now-adaptiveLast>15000){adaptiveDrop--;adaptiveSlow=adaptiveFast=0;adaptiveLast=now;resize();setQualityLabel();}
  }
  """+marker)
    s=s.replace("Home & Family | Horizon Drive","Horizon Drive | Stability Update",1)
    return s
for rel in paths:
    f=root/rel;s=upgrade(f.read_text(encoding="utf-8"))
    for js in re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>',s,flags=re.S|re.I):
        if js.strip():
            with tempfile.NamedTemporaryFile(suffix=".js",mode="w",encoding="utf-8") as t:
                t.write(js);t.flush();subprocess.run(["node","--check",t.name],check=True)
    f.write_text(s,encoding="utf-8")
    print("Stability update syntax passed:",rel)
# Offline fallback distinguishes the PC page from the mobile entry point.
sw=root/"web/sw.js"
sw.write_text("""const CACHE='horizon-drive-mobile-v4';
const FILES=['./index.html','./pc.html','./manifest.webmanifest','./icon-192.png','./icon-512.png'];
self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('horizon-drive-mobile-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  const url=new URL(e.request.url),scope=new URL(self.registration.scope);
  if(e.request.method!=='GET'||url.origin!==scope.origin||!url.pathname.startsWith(scope.pathname))return;
  if(e.request.mode==='navigate'){
    const path=url.pathname.slice(scope.pathname.length);
    const entry=path==='pc.html'?'./pc.html':(path===''||path==='index.html'?'./index.html':null);
    if(!entry)return;
    e.respondWith(fetch(e.request).then(response=>response.ok?response:Promise.reject(new Error('Navigation failed'))).catch(()=>caches.open(CACHE).then(c=>c.match(entry))));
    return;
  }
  e.respondWith(caches.open(CACHE).then(c=>c.match(e.request)).then(hit=>hit||fetch(e.request)));
});
""",encoding="utf-8")
# PC can register the same worker for offline launches; do not duplicate the mobile registration.
pc=root/"web/pc.html"
s=pc.read_text(encoding="utf-8")
if "navigator.serviceWorker.register" not in s:
    s=s.replace("</body>","<script>if('serviceWorker' in navigator && (location.protocol==='https:'||location.hostname==='localhost'||location.hostname==='127.0.0.1'))window.addEventListener('load',()=>navigator.serviceWorker.register('./sw.js').catch(()=>{}));</script>\n</body>",1)
    pc.write_text(s,encoding="utf-8")
gradle=root/"android/app/build.gradle"
s=gradle.read_text(encoding="utf-8")
s=s.replace("versionCode 1","versionCode ((System.getenv('GITHUB_RUN_NUMBER') ?: '1').toInteger() + 1)",1).replace("versionName '1.0'","versionName '1.4'",1)
gradle.write_text(s,encoding="utf-8")
