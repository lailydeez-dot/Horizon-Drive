#!/usr/bin/env python3
"""Integrate the Living People NPC overhaul into all four Horizon Drive editions."""
import pathlib,re,subprocess,sys,tempfile
root=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "source")
module=(pathlib.Path(__file__).parent/"living_people_v8.js").read_text(encoding="utf-8")
paths=["web/index.html","web/pc.html","android/app/src/main/assets/game.html","ios/HorizonDrive/game.html"]
def upgrade(s):
    if "HORIZON_LIVING_PEOPLE_V8" in s:return s
    def rep(a,b):
        nonlocal s
        if a not in s:raise RuntimeError("Missing Living People anchor: "+a[:120])
        s=s.replace(a,b,1)
    def replace_span(start,end,new):
        nonlocal s
        a=s.index(start);b=s.index(end,a)
        s=s[:a]+new+s[b:]
    replace_span("    for(const p of people){\n      const dx=p.b[0]-p.a[0]","    for(const a of animals){","    for(const p of people)stepLivingPerson(p,dt);\n")
    replace_span("    let detailedNPCs=0;\n    for(const h of people)","    for(const a of animals){","    drawLivingPeopleSoftware(cam,env,pushRegionPoly);\n")
    replace_span("  function humanGeometry(style,phase){","  function animalGeometry(type,phase){","  function humanGeometry(style,phase){return livingHumanGeometry(style,phase,2,'walk');}\n")
    rep("    const humans=Array.from({length:6},(_,style)=>Array.from({length:8},(_,i)=>bufGeo(humanGeometry(style,i*Math.PI/4))));","    const npcCache=new Map();")
    rep("return {humans,fauna,boatSail:","return {npcCache,fauna,boatSail:")
    rep("drawObject(p,a.humans[2][0],[s.dx,walkGround(s.dx,s.dz),s.dz],s.yaw,[1,1,1]);","drawObject(p,npcGpuMesh(a,2,12,1),[s.dx,walkGround(s.dx,s.dz),s.dz],s.yaw,[1,1,1]);")
    replace_span("    for(const human of people){","    for(const animal of animals){","    drawLivingPeopleWeb(p,a,cam,near,shadow);\n")
    rep("initRegionData();initShops();initCityLife();initMegaShops();initLifePlus();","initRegionData();initShops();initCityLife();initMegaShops();initLivingPeople();initLifePlus();")
    rep("// ---------------- INIT & MAIN LOOP ----------------",module+"\n// ---------------- INIT & MAIN LOOP ----------------")
    s=s.replace("Horizon Drive | City Life 70","Horizon Drive | Living People",1)
    return s
for rel in paths:
    f=root/rel;s=upgrade(f.read_text(encoding="utf-8"))
    for js in re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>',s,flags=re.S|re.I):
        if js.strip():
            with tempfile.NamedTemporaryFile(suffix=".js",mode="w",encoding="utf-8") as t:
                t.write(js);t.flush();subprocess.run(["node","--check",t.name],check=True)
    f.write_text(s,encoding="utf-8")
    print("Living People syntax passed:",rel)
sw=root/"web/sw.js"
sw.write_text(sw.read_text().replace("horizon-drive-mobile-v7","horizon-drive-mobile-v8"),encoding="utf-8")
