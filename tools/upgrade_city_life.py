#!/usr/bin/env python3
"""Integrate the City Life 70 module into all four game editions."""
import pathlib,re,sys,subprocess,tempfile
root=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "source")
module=(pathlib.Path(__file__).parent/"city_life_v7.js").read_text(encoding="utf-8")
paths=["web/index.html","web/pc.html","android/app/src/main/assets/game.html","ios/HorizonDrive/game.html"]
def upgrade(s):
    if "HORIZON_CITY_LIFE_V7" in s:return s
    def rep(a,b):
        nonlocal s
        if a not in s:raise RuntimeError("Missing City Life anchor: "+a[:120])
        s=s.replace(a,b,1)
    rep("initRegionData();initShops();initCityLife();initLifePlus();","initRegionData();initShops();initCityLife();initMegaShops();initLifePlus();")
    # Shop stock, discounts, loyalty, item effects and accurate displayed prices.
    rep("if(save.credits<g.price){shopMessage='Not enough credits", "const price=megaShopPrice(g);if(save.credits<price){shopMessage='Not enough credits")
    rep("save.credits-=g.price;inv()[id]=shopOwned(id)+(g.qty||1);","save.credits-=price;inv()[id]=shopOwned(id)+(g.qty||1);megaPurchase(id,price);")
    rep("shopMessage='Used '+g.name+' · energy '+Math.round(energy)+'%'","megaUseProduct(id);shopMessage='Used '+g.name+' · energy '+Math.round(energy)+'%'")
    rep("unique&&owned?'OWNED':'$'+g.price","unique&&owned?'OWNED':'$'+megaShopPrice(g)")
    rep("active||g.type==='collectible')","active||g.type==='collectible'||g.type==='material')")
    # New shop models use the appropriate existing furniture layout with new colours.
    rep("shopSign(g,0,3.12,4.72,8.1,.71,0,SHOP_TYPES[type].sign);","if(SHOP_TYPES[type].base)megaShopSign(g,SHOP_TYPES[type].kind);else shopSign(g,0,3.12,4.72,8.1,.71,0,SHOP_TYPES[type].sign);")
    rep("function roomBlocks(type){","function roomBlocks(type){type=SHOP_TYPES[type]?.base||type;")
    rep("const g=new Geo(),col=C(SHOP_TYPES[type].color),wall=C('#d4d2c6'),floor=C(type==='gym'?'#555d5f':'#9e9c8c'),dark=C('#35413f'),wood=C('#927a60');","const g=new Geo(),col=C(SHOP_TYPES[type].color),wall=C('#d4d2c6'),floor=C(type==='gym'?'#555d5f':'#9e9c8c'),dark=C('#35413f'),wood=C('#927a60');type=SHOP_TYPES[type].base||type;")
    # Share interior meshes for store variants rather than allocating 12 duplicates.
    rep("outer[t]=shopExteriorGeometry(t);inner[t]=shopInteriorGeometry(t)","outer[t]=shopExteriorGeometry(t);inner[t]=SHOP_TYPES[t].base?inner[SHOP_TYPES[t].base]:shopInteriorGeometry(t)")
    rep("outer[t]=bufGeo(cpu.outer[t]);inner[t]=bufGeo(cpu.inner[t])","outer[t]=bufGeo(cpu.outer[t]);inner[t]=SHOP_TYPES[t].base?inner[SHOP_TYPES[t].base]:bufGeo(cpu.inner[t])")
    # Preserve the original 15 ability tests and allow 35 additional actions via same cooldowns.
    rep("function unlimitedAbility(id){return unlimitedAbilities.find(a=>a.id===id);}","function unlimitedAbility(id){return unlimitedAbilities.find(a=>a.id===id)||megaAbilities.find(a=>a.id===id);}")
    rep("default:return false;\n    }\n    energy=Math.max(0,energy-a.cost);","default:if(!id.startsWith('mega_')||!megaSkill(id))return false;\n    }\n    energy=Math.max(0,energy-a.cost);")
    rep("for(const a of unlimitedAbilities){const left=abilityRemaining(a.id);","for(const a of [...unlimitedAbilities,...megaAbilities]){const left=abilityRemaining(a.id);")
    s=s.replace("15 abilities · select a quick slot","50 abilities · select a quick slot",1).replace("12 systems · 15 skills","12 original systems · 50 total skills",1)
    rep("Object.keys(u.uses).filter(k=>u.uses[k]>0).length,15,150","unlimitedAbilities.filter(a=>u.uses[a.id]>0).length,15,150")
    rep("function resetUnlimitedRuntime(){unlimitedTask=null;","function resetUnlimitedRuntime(){megaReset();unlimitedTask=null;")
    rep("function startUnlimitedTask(type,detail){","function startUnlimitedTask(type,detail){\n    if(megaTask||megaErrand||megaParking)return megaFail('Finish your City Life activity first.');")
    rep("function startUnlimitedTrial(id){","function startUnlimitedTrial(id){if(megaTask||megaErrand||megaParking)return megaFail('Finish your City Life activity first.');")
    # Actual movement and vehicle-physics modifiers.
    rep("1.65))*((punchTime>=0","1.65*(megaBuff('stride')?1.35:1)))*((punchTime>=0")
    rep("const turnRate=run?11.0:13.0;","const turnRate=(run?11.0:13.0)*(megaBuff('agility')?1.6:1);")
    rep("footJumpV-=9.81*dt;","footJumpV-=9.81*dt*(megaBuff('softland')&&footJumpV<0?.50:1);")
    rep("Math.abs(walkGround(x,z)-base)<.50;","Math.abs(walkGround(x,z)-base)<(megaBuff('stepup')?.82:.50);")
    rep(":dt*3.5),0,100)",":dt*3.5*(megaBuff('recover')?2:1)),0,100)")
    rep("const roadGrip=onRoad(player.x,player.z)?1:.73;","const roadGrip=onRoad(player.x,player.z)?1:megaBuff('offroad')?.96:.73;")
    rep("const wetFactor = (isRaining ? 0.76 : 1.0)*roadGrip;","const wetFactor = (isRaining ? (megaBuff('wetgrip')?.96:.76) : 1.0)*roadGrip;")
    rep("dt * (unlimitedBuff('turbo')?1.35:1);","dt * (unlimitedBuff('turbo')?1.35:1)*(megaBuff('launch')&&Math.abs(fwd)<14?1.5:1);")
    rep("(fwd > 1 ? prof.brake : prof.accel * 0.65) * dt","(fwd > 1 ? prof.brake*(megaBuff('brakeassist')?1.45:1) : prof.accel * 0.65*(megaBuff('reverse')?1.45:1)) * dt")
    rep("if (!keys.up && !keys.down) fwd *= Math.pow(0.45, dt);","if(keys.down||keys.drift)unlimitedEffects.mega_cruise=0;if (!keys.up && !keys.down) fwd=megaBuff('cruise')?lerp(fwd,megaCruise,Math.min(1,dt*3)):fwd*Math.pow(0.45,dt);")
    rep("fwd = clamp(fwd, -prof.maxSpeed * 0.42, prof.maxSpeed*(unlimitedBuff('turbo')?1.22:1));","const cap=Math.min(prof.maxSpeed*(unlimitedBuff('turbo')?1.22:1),megaBuff('parkmode')?12/3.6:Infinity,megaState().limiter>0?megaState().limiter/3.6:Infinity);fwd=clamp(fwd,-Math.min(prof.maxSpeed*.42,cap),cap);")
    rep("const speedFactor = clamp(Math.abs(fwd) / 14, 0, 1);","const speedFactor = clamp(Math.abs(fwd) / (megaBuff('tightturn')?8:14), 0, 1);")
    rep("(unlimitedBuff('grip')?1.6:1);","(unlimitedBuff('grip')?1.6:1)*(keys.drift&&megaBuff('driftctrl')?1.5:1);")
    rep("impact * (lifeState().carInsurance?.14:.28)","impact * (lifeState().carInsurance?.14:.28)*(megaBuff('crashguard')?.35:1)")
    rep("player.hp - 4","player.hp - 4*(megaBuff('crashguard')?.35:1)")
    rep("cityFuel-dist*.009","cityFuel-dist*.009*(megaBuff('eco')?.45:1)")
    rep("dt*(onFoot&&keys.sprint?.16:.055)","dt*(onFoot&&keys.sprint?.16:.055)*(megaBuff('foodsave')?.25:1)")
    rep("dt*(onFoot&&keys.sprint?.23:.075)","dt*(onFoot&&keys.sprint?.23:.075)*(megaBuff('watersave')?.25:1)")
    rep("dt*(l.hunger<20||l.thirst<20?.10:.008)","dt*(l.hunger<20||l.thirst<20?.10:.008)*(megaBuff('wellguard')?0:1)")
    rep("function stepLifePlus(dt){stepUnlimited(dt);","function stepLifePlus(dt){stepUnlimited(dt);stepMega(dt);")
    s=s.replace("hexToRgb(save.paint)","megaCarColor()")
    # Errand delivery takes priority over entering the apartment.
    rep("if(amusementRide){finishAmusementRide(false);return;}if(insideShop){if(insideShop.type==='home')","if(amusementRide){finishAmusementRide(false);return;}if(megaInteract())return;if(insideShop){if(insideShop.type==='home')")
    rep("['Skills','⚡','skills','#e7bc78']","['Skills','⚡','skills','#e7bc78'],['City Life 70','🌆','mega','#9bbfef']")
    rep("    }else if(page==='skills'||page==='unlimited'","    }else if(page==='mega'||page.startsWith('mega:')){renderMegaPage(page,title,line,btn,pageTo,body);\n    }else if(page==='skills'||page==='unlimited'")
    rep("    hint.textContent=text;hint.classList.toggle","    if(megaHud()&&!amusementRide&&!mealAnim)text=megaHud();\n    hint.textContent=text;hint.classList.toggle")
    # Small 5x7 physical lettering for new exterior signs.
    sign=r"""
function megaShopSign(g,label){
  const letters={A:[14,17,17,31,17,17,17],B:[30,17,17,30,17,17,30],C:[14,17,16,16,16,17,14],D:[30,17,17,17,17,17,30],E:[31,16,16,30,16,16,31],F:[31,16,16,30,16,16,16],G:[14,17,16,23,17,17,15],H:[17,17,17,31,17,17,17],I:[14,4,4,4,4,4,14],J:[7,2,2,2,18,18,12],K:[17,18,20,24,20,18,17],L:[16,16,16,16,16,16,31],M:[17,27,21,21,17,17,17],N:[17,25,21,19,17,17,17],O:[14,17,17,17,17,17,14],P:[30,17,17,30,16,16,16],Q:[14,17,17,17,21,18,13],R:[30,17,17,30,20,18,17],S:[15,16,16,14,1,1,30],T:[31,4,4,4,4,4,4],U:[17,17,17,17,17,17,14],V:[17,17,17,17,10,10,4],W:[17,17,17,21,21,27,17],X:[17,17,10,4,10,17,17],Y:[17,17,10,4,4,4,4],Z:[31,1,2,4,8,16,31]};
  const text=label.toUpperCase(),u=Math.min(.075,7.8/(text.length*6)),offset=-text.length*6*u/2,col=C('#fff0c9');
  for(let i=0;i<text.length;i++){const glyph=letters[text[i]];if(!glyph)continue;for(let y=0;y<7;y++)for(let x=0;x<5;x++)if(glyph[y]&(1<<(4-x)))g.box(offset+(i*6+x)*u,3.12+(3-y)*u,4.72,u*.93,u*.93,.035,col,MAT.light);}
}
"""
    rep("// ---------------- INIT & MAIN LOOP ----------------",sign+"\n"+module+"\n// ---------------- INIT & MAIN LOOP ----------------")
    s=s.replace("Horizon Drive | Life Unlimited","Horizon Drive | City Life 70",1)
    return s
for rel in paths:
    f=root/rel;s=upgrade(f.read_text(encoding="utf-8"))
    for js in re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>',s,flags=re.S|re.I):
        if js.strip():
            with tempfile.NamedTemporaryFile(suffix=".js",mode="w",encoding="utf-8") as t:
                t.write(js);t.flush();subprocess.run(["node","--check",t.name],check=True)
    f.write_text(s,encoding="utf-8")
    print("City Life 70 syntax passed:",rel)
sw=root/"web/sw.js";sw.write_text(sw.read_text().replace("horizon-drive-mobile-v6","horizon-drive-mobile-v7"),encoding="utf-8")
