#!/usr/bin/env python3
"""Horizon Drive: Metro Horizons update. Apply to every edition in the original archive."""
import pathlib, re, sys, subprocess
root=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "source")
paths=["web/index.html","web/pc.html","android/app/src/main/assets/game.html","ios/HorizonDrive/game.html"]
def upgrade(s):
    def rep(a,b):
        nonlocal s
        if a not in s: raise RuntimeError("Missing anchor: "+a[:120])
        s=s.replace(a,b,1)
    def before(a,b): rep(a,b+"\n"+a)
    if "METRO HORIZONS V2" in s: return s
    rep("const WORLD_HALF=7680","const WORLD_HALF=15360")
    s=s.replace("236 km²","944 km²").replace("15.36 km across (10.24 times the former area)","30.72 km across (4 times the previous expanded world area)")
    before("const destinations=Object.entries(NODE)",r"""
  // METRO HORIZONS V2: outer ring of 24 settlements, preserving the inner region.
  const outerTowns=[
    ['rainier','Rainier City',-10500,-5800,'forest',32,'silver'],
    ['whiteridge','White Ridge',-12600,-11600,'alpine',85,'snowcrest'],
    ['northstar','Northstar',-7600,-13200,'alpine',62,'cedar'],
    ['frostbay','Frost Bay',-2300,-13900,'coast',12,'cedar'],
    ['northernlights','Northern Lights',3700,-13200,'forest',35,'northcoast'],
    ['everest','Everest Heights',10400,-12300,'alpine',100,'aurora'],
    ['eastport','Eastport',13600,-7400,'port',15,'aurora'],
    ['oceanview','Oceanview',13400,-1000,'coast',9,'sunharbor'],
    ['newhorizon','New Horizon',10800,2400,'metro',18,'golden'],
    ['pacific','Pacific Heights',14100,5300,'highland',35,'golden'],
    ['sapphire','Sapphire Bay',12800,11300,'coast',9,'palmbay'],
    ['riviera','Riviera',7400,13600,'coast',12,'palmbay'],
    ['southpoint','Southpoint',2300,14200,'port',13,'southport'],
    ['greenfields','Greenfields',-2700,13000,'farm',14,'westshore'],
    ['amber','Amber Valley',-8200,13400,'country',24,'southgate'],
    ['sandstone','Sandstone',-13300,10800,'desert',35,'southgate'],
    ['westend','West End',-14300,4700,'country',20,'copper'],
    ['meridian','Meridian',-13000,-1000,'highland',38,'westhaven'],
    ['canyon','Canyon City',-9900,4200,'desert',40,'copper'],
    ['rosewood','Rosewood',-5700,10000,'forest',22,'meadow'],
    ['seacliff','Seacliff',6800,-9100,'coast',18,'aurora'],
    ['lakeside','Lakeside',-8200,-8900,'country',19,'snowcrest'],
    ['orchard','Orchard Park',10000,8200,'farm',20,'palmbay'],
    ['summit','Summit City',-3300,-10100,'highland',45,'cedar']
  ];
  for(const [id,name,x,z,theme,alt] of outerTowns) NODE[id]={name,x,z,town:true,theme,alt};
  """)
    before("const LAKES=",r"""
  const outerRoad=(a,b)=>{const A=NODE[a],B=NODE[b],dx=B.x-A.x,dz=B.z-A.z,L=Math.hypot(dx,dz)||1,side=Math.min(225,L*.055);ROUTE_SPECS.push([a,b,[[A.x+dx*.34-dz/L*side,A.z+dz*.34+dx/L*side],[A.x+dx*.68+dz/L*side,A.z+dz*.68-dx/L*side]],18]);};
  for(const row of outerTowns)outerRoad(row[6],row[0]);
  const ring=outerTowns.slice(0,18).map(r=>r[0]);
  for(let i=0;i<ring.length;i++)outerRoad(ring[i],ring[(i+1)%ring.length]);
  for(const [a,b] of [['canyon','westend'],['rosewood','amber'],['seacliff','everest'],['lakeside','whiteridge'],['orchard','sapphire'],['summit','northstar']])outerRoad(a,b);
  """)
    # Vehicle ownership, a free one-time replacement starter and actual body variants.
    before("const PAINTS =",r"""
  PROFILES.push(
    {id:'luxury',name:'Apex S Executive',desc:'Luxury sports saloon · complimentary starter',maxSpeed:71,accel:29,brake:37,turn:2.25,grip:8.1,driftGrip:2.4,hp:125,price:0,paint:'#263746'},
    {id:'super',name:'Vortex R',desc:'Low-slung supercar',maxSpeed:91,accel:38,brake:46,turn:2.65,grip:9.3,driftGrip:2.0,hp:105,price:6200,paint:'#b82d36'},
    {id:'suv',name:'Atlas LX',desc:'Tall luxury crossover',maxSpeed:60,accel:23,brake:35,turn:2.1,grip:8.5,driftGrip:2.5,hp:175,price:3900,paint:'#b7b9ba'},
    {id:'sport',name:'Phantom GT',desc:'Lightweight touring coupe',maxSpeed:80,accel:34,brake:41,turn:2.5,grip:8.6,driftGrip:2.0,hp:115,price:2800,paint:'#365c99'}
  );
  """)
    rep("profileId: 'gt', paint: '#176d9a'","profileId: 'luxury', paint: '#263746'")
    before("save.inventory={",r"""
  if(!save.metroHorizonsV2){save.profileId='luxury';save.paint='#263746';save.metroHorizonsV2=true;}
  save.ownedCars=Array.from(new Set(['gt','drift','cruiser','luxury',...(Array.isArray(save.ownedCars)?save.ownedCars:[])]));
  """)
    rep("div.onclick = () => { save.profileId = p.id; player.hp = p.hp; persistSave(); renderGarage(); };",
        "div.onclick = () => { if(p.price&&!ownedCar(p.id)){div.querySelector('span').textContent='Purchase at Apex Motors · '+money(p.price);return;} save.profileId = p.id; player.hp = p.hp; persistSave(); renderGarage(); };")
    rep("const body=carGeometry(),wheel=wheelGeometry(),car=bufGeo(mergeWheelCar(body,wheel)),trafficLOD=bufGeo(trafficGeometryLOD()),playerBody=bufGeo(body),playerWheel=bufGeo(wheel);",
        "const body=carGeometry(),wheel=wheelGeometry(),car=bufGeo(mergeWheelCar(body,wheel)),trafficLOD=bufGeo(trafficGeometryLOD()),playerBody=bufGeo(body),playerWheel=bufGeo(wheel); const carVariants={};for(const id of ['luxury','super','suv','sport']){const mesh=variantCarGeometry(body,id);carVariants[id]={body:bufGeo(mesh),full:bufGeo(mergeWheelCar(mesh,wheel))};}")
    rep("gfx={sky,shadow,main,post,car,trafficLOD,playerBody,playerWheel,","gfx={sky,shadow,main,post,car,trafficLOD,playerBody,playerWheel,carVariants,")
    rep("drawObject(p,gfx.car,[c.x,c.y-.686,c.z]","drawObject(p,gfx.carVariants[save.profileId]?.full||gfx.car,[c.x,c.y-.686,c.z]")
    rep("drawObject(p,gfx.playerBody,[player.x,","drawObject(p,gfx.carVariants[save.profileId]?.body||gfx.playerBody,[player.x,")
    rep("c.z,1.06,1.02,1.04,c.yaw,hexToRgb(save.paint)","c.z,1.06,vehicleHeight(),1.04,c.yaw,hexToRgb(save.paint)")
    rep("player.z, 1.06, 1.02, 1.04, player.yaw, pc","player.z, 1.06, vehicleHeight(), 1.04, player.yaw, pc")
    rep("c.y+.72,c.z-Math.cos(c.yaw)*.20,1.72,.44,2.12","c.y+.72*vehicleHeight(),c.z-Math.cos(c.yaw)*.20,1.72,.44*vehicleHeight(),2.12")
    rep("player.y + 0.72, player.z - cyaw * 0.20, 1.72, 0.44, 2.12","player.y + 0.72*vehicleHeight(), player.z - cyaw * 0.20, 1.72, 0.44*vehicleHeight(), 2.12")
    # More varied pedestrians, better face meshes and continuous reactions.
    rep("p.x=lerp(p.a[0],p.b[0],f);p.z=lerp(p.a[1],p.b[1],f);p.yaw=Math.atan2(dx*(forward?1:-1),dz*(forward?1:-1));p.walk=worldTime*p.rate*4+p.phase;",
        "p.x=lerp(p.a[0],p.b[0],f);p.z=lerp(p.a[1],p.b[1],f);p.yaw=Math.atan2(dx*(forward?1:-1),dz*(forward?1:-1));p.walk=worldTime*p.rate*4+p.phase; const nearPlayer=Math.hypot(p.x-player.x,p.z-player.z);if(onFoot&&!insideShop&&nearPlayer<2.0&&p.reactionT<=0){p.walk=0;p.yaw=Math.atan2(player.x-p.x,player.z-p.z);}")
    # p.reactionT may be undefined before any hit.
    s=s.replace("nearPlayer<2.0&&p.reactionT<=0","nearPlayer<2.0&&!(p.reactionT>0)")
    rep("if(p.reactionT>0){p.reactionT=Math.max(0,p.reactionT-dt);const push=Math.sin(Math.PI*(.9-p.reactionT)/.9)*.85;const x=p.x+p.reactionX*push,z=p.z+p.reactionZ*push;if(landAllowed(x,z)&&!nearStructures(x,z,.28)){p.x=x;p.z=z}}",
        "if(p.reactionT>0){p.reactionT=Math.max(0,p.reactionT-dt);const elapsed=2.5-p.reactionT, push=(1-Math.exp(-elapsed*4))*Math.min(2.1,p.reactionT*1.8);const x=p.x+p.reactionX*push,z=p.z+p.reactionZ*push;if(landAllowed(x,z)&&!nearStructures(x,z,.28)){p.x=x;p.z=z;}p.yaw=Math.atan2(p.reactionX,p.reactionZ);p.walk=worldTime*10+p.phase;}")
    rep("const punchDuration=.49;","const punchDuration=.56;")
    rep("if(!onFoot||gameState!=='playing'||punchTime>=0)return;","if(!onFoot||gameState!=='playing'||punchTime>=0||mealAnim||energy<2)return;")
    rep("const inReach=(x,z,r)=>{const dx=x-player.x,dz=z-player.z,d=Math.hypot(dx,dz);return d<r&&d>.12&&(dx*sy+dz*cy)/d>.25};",
        "const inReach=(x,z,r)=>{const dx=x-player.x,dz=z-player.z,d=Math.hypot(dx,dz);return d<r&&d>.12&&(dx*sy+dz*cy)/d>.52};")
    rep("if(inReach(p.x,p.z,1.45))","if(inReach(p.x,p.z,1.24))")
    rep("person.reactionT=.9;","person.reactionT=2.5;")
    rep("notifyWorld('Pedestrian stepped back',1.3)","notifyWorld('Punch landed · pedestrian backs away',1.5);hitFlash=.18")
    rep("const root=player.y-.7,gait=heroGait(run),breath=","const root=player.y-.7,gait=heroGait(run),breath=")
    rep("const lean=.019+run*.13+blend*.022+Math.max(0,attack)*.11,hipBob=[0,hipY,0]",
        "const lean=.019+run*.13+blend*.022+Math.max(0,attack)*.24,hipBob=[0,hipY,Math.max(0,attack)*.12]")
    rep("place(parts.torso,hipBob,lean,sway,0,jacket);","place(parts.torso,hipBob,lean,sway,(punchArm?1:-1)*attack*.32,jacket);")
    rep("lerp(-.52,-1.48,factor)","lerp(-.52,-1.63,factor)")
    rep("lerp(-1.58,-1.50,factor)","lerp(-1.76,-1.57,factor)")
    before("if(phoneOpen&&i===1&&!range)",r"""
      if(mealAnim&&i===1&&!range){const b=Math.pow(Math.max(0,Math.sin(mealAnim.elapsed*4.2)),2);upperPitch=-.68-b*.50;lowerPitch=-1.12-b*1.19;upperRoll=-.13;closed=false;}
      """)
    before("if(range&&i===1&&parts.rangeWeapon)",r"""
      if(mealAnim&&i===1&&parts.meal){const hand=add(elbow,rot([0,-.326,.042],lowerPitch,upperRoll*.55));place(parts.meal,hand,-.30,0);}
      """)
    rep("phone:phoneMesh(),rangeWeapon:","phone:phoneMesh(),meal:mealGeometry(),rangeWeapon:")
    rep("phone:bufGeo(h.phone),arm:","phone:bufGeo(h.phone),meal:bufGeo(h.meal),arm:")
    rep("g.ellipsoid(0,1.60+bob,.012,.115,.145,.115,skin,MAT.solid,12,7);",
        r"""g.ellipsoid(0,1.60+bob,.012,.115,.145,.115,skin,MAT.skin,20,12);
    const eye=C('#e3ded4'),iris=C(style%2?'#524637':'#2b3538'),lip=C('#895e52');
    for(const q of [-1,1]){g.ellipsoid(q*.113,1.588+bob,0,.021,.040,.025,skin,MAT.skin,10,7);g.ellipsoid(q*.042,1.625+bob,.112,.024,.012,.012,eye,MAT.skin,10,6);g.ellipsoid(q*.042,1.625+bob,.122,.010,.010,.004,iris,MAT.solid,9,6);g.box(q*.042,1.647+bob,.111,.043,.008,.008,hair,MAT.hair);}
    g.ellipsoid(0,1.594+bob,.125,.022,.037,.025,skin,MAT.skin,12,8);
    g.ellipsoid(0,1.554+bob,.107,.044,.009,.012,lip,MAT.skin,12,6);
    g.box(0,1.22+bob,.131,.012,.25,.013,shirt.map(v=>v*.65),MAT.fabric);
    for(const q of [-1,1])g.box(q*.10,1.28+bob,.126,.073,.014,.015,shirt.map(v=>v*.76),MAT.fabric);""")
    rep("g.ellipsoid(0,1.683+bob,-.012,.119,.075,.119,hair,MAT.solid,10,6);",
        "g.ellipsoid(0,1.683+bob,-.012,.119,.075,.119,hair,MAT.hair,18,10);")
    rep("drawObject(p,a.humans[human.style][pose],[human.x,y+.015,human.z],human.yaw,[1,1,1])",
        "drawObject(p,a.humans[human.style][pose],[human.x,y+.015,human.z],human.yaw,[1,1,1],0,human.reactionT>2.2?-.22:0,human.reactionT>2.2?.10:0)")
    a=s.index("    for(const h of people){if(Math.hypot(h.x-cam.x")
    b=s.index("\n",a)
    s=s[:a]+r"""    let detailedNPCs=0;
    for(const h of people){const distance=Math.hypot(h.x-cam.x,h.z-cam.z);if(distance>100||waterInfo(h.x,h.z))continue;
      const y=originalCity(h.x,h.z)?Math.max(.16,groundY(h.x,h.z)):groundY(h.x,h.z),co=Math.cos(h.yaw),si=Math.sin(h.yaw);
      if(distance<16&&detailedNPCs<2){detailedNPCs++;const pose=((Math.floor(h.walk*1.4)%8)+8)%8,key=h.style+':'+pose;let mesh=npcSoftwareMeshes.get(key);if(!mesh){mesh=humanGeometry(h.style,pose*Math.PI/4);npcSoftwareMeshes.set(key,mesh);}const v=mesh.v;
        for(let k=0;k<v.length;k+=36){const verts=[];for(let j=0;j<3;j++){const i=k+j*12;verts.push([h.x+v[i]*co+v[i+2]*si,y+v[i+1],h.z-v[i]*si+v[i+2]*co]);}pushRegionPoly(verts,[v[k+6],v[k+7],v[k+8]],0);}
      }else{const skin=C(['#b58a69','#d7ad8d','#79523e','#c09975','#94644e','#d1a78a'][h.style]),shirt=C(['#6b879b','#a77a55','#788066','#63596e','#e0d1b6','#a54e42'][h.style]);
        const stride=Math.sin(h.walk)*.19;const part=(x,Y,z,w,H,d,c)=>pushBox(h.x+x*co+z*si,y+Y,h.z-x*si+z*co,w,H,d,h.yaw,c);part(0,1.17,0,.40,.55,.23,shirt);part(0,1.60,0,.22,.28,.22,skin);part(0,1.72,-.01,.23,.09,.22,[.16,.12,.10]);for(const q of [-1,1]){part(q*.10,.43,q*stride,.13,.76,.14,[.24,.27,.30]);part(q*.10,.07,q*stride+.06,.15,.12,.23,[.10,.11,.12]);part(q*.25,1.12,-q*stride*.8,.11,.39,.12,shirt);part(q*.25,.86,-q*stride,.09,.18,.10,skin);}}
    }"""+s[b:]
    # Restaurant storefronts, visitable dining room, visible meal props and time-based eating.
    before("let cityRide=null",r"""
  siteSpecs.push(
    ['bistro','Olive & Ember','BISTRO','#e7b080','Full-service dining · grilled food',-45,145],
    ['sushi','Sakura Sushi','SUSHI','#f2a3ad','Japanese restaurant · sushi and ramen',145,-45],
    ['diner','Midnight Diner','DINER','#f4c86f','American diner · breakfast and burgers',-25,-145]
  );
  """)
    rep("if(insideShop.type==='home')homeInteract();return;","if(insideShop.type==='home')homeInteract();else if(insideShop.dining)diningInteract();return;")
    rep("openPhone('service:'+s.id);","if(isRestaurant(s.id)&&onFoot){enterDining(s);return;}openPhone('service:'+s.id);")
    rep("if(insideShop.type==='home'){homeInteract();return;}","if(insideShop.type==='home'){homeInteract();return;}if(insideShop.dining){diningInteract();return;}")
    rep("if(lifeAction(id,action))return;","if(action==='dinein'&&isRestaurant(id)){closePhone();enterDining(s);return;}if(action==='dealership'){phonePage='autos';renderPhone();return;}if(lifeAction(id,action))return;")
    rep("}else if(page==='taxi'||page==='bus'){","}else if(page==='autos'){title.textContent='Apex Motors';line('Vehicle showroom · '+money(save.credits),'metroPhoneHero');const near=cityNear()?.id==='dealership';for(const p of PROFILES.filter(p=>p.price!==undefined)){line(p.name+' · '+p.desc+' · '+Math.round(p.maxSpeed*3.6)+' km/h');btn((ownedCar(p.id)?(save.profileId===p.id?'Selected: ':'Select '):'Buy '+money(p.price)+' · ')+p.name,()=>dealerPurchase(p.id),'metroPrimary');}if(!near){const site=cityDestination('dealership');if(site)btn('Navigate to Apex Motors',()=>setCityPin(site));}line('Visit the dealership on foot to buy or collect a car.');\n    }else if(page==='dine'){title.textContent=insideShop?.name||'Restaurant';line('Sit down for a freshly prepared meal','metroPhoneHero');if(!insideShop?.dining){line('Visit a restaurant first.');}else{for(const m of diningMenu(insideShop.id)){line(m[0]+' · Food +'+m[2]+'% · Hydration +'+m[3]+'%');btn('Order '+m[0]+' · '+money(m[1]),()=>startMeal(m,true),'metroPrimary');}btn('Back to restaurant',closePhone);}\n    }else if(page==='taxi'||page==='bus'){")
    rep("['Food','🍔','food','#ffc28e']","['Food','🍔','food','#ffc28e'],['Autos','🚗','autos','#91baff']")
    rep("function stepLifePlus(dt){const l=lifeState();","function stepLifePlus(dt){stepMeal(dt);hitFlash=Math.max(0,hitFlash-dt);const l=lifeState();")
    rep("case 'kitchen':l.hunger=100;l.thirst=100;energy=Math.min(100,energy+20);notifyWorld('Made a meal and drank water. Needs restored.',4);break;",
        "case 'kitchen':startMeal(['Home-cooked dinner',0,75,45],false);return;")
    rep("if(insideShop?.type==='home'){const a=homeNearby();text=a?'K · '+a.label:'SUITE 501 · Walk around your home';}",
        "if(insideShop?.type==='home'){const a=homeNearby();text=a?'K · '+a.label:'SUITE 501 · Walk around your home';}if(insideShop?.dining)text='RESTAURANT · Interact to order · Entrance to leave';if(mealAnim)text='EATING · '+mealAnim.name+' · '+Math.ceil(5-mealAnim.elapsed)+' s';")
    # More believable cafe and home furniture, detail meshes, warm accents.
    before("shopSign(g,-2.85,2.95,6.30",r"""
    if(type==='cafe'){for(const z of [-2.5,1.3]){g.tube([2.8,.85,z],[2.8,.88,z],.27,.27,C('#f1e9db'),MAT.stone,20);g.ellipsoid(2.8,.91,z,.18,.05,.17,C('#b17846'),MAT.solid,12,6);g.tube([3.23,.84,z-.24],[3.23,1.02,z-.24],.075,.085,C('#8fbfc2'),MAT.glass,12);g.box(2.8,.86,z+.36,.20,.018,.22,C('#d8d1c6'),MAT.fabric);}
      for(const z of [-2.5,1.3]){g.tube([2.8,2.56,z],[2.8,3.25,z],.035,.035,dark,MAT.metal,8);g.tube([2.8,2.33,z],[2.8,2.58,z],.33,.15,C('#e8c68c'),MAT.light,18);}}
    """)
    before("// Framed art, plant and warm pendant / downlights.",r"""
    // Additional high-detail apartment furnishings, all on existing surfaces.
    for(let i=0;i<14;i++){const x=-5.25+i*.77;B(x,3.06,6.22,.13,.31,.13,'#e3ded3',MAT.fabric);}
    for(const [x,z] of [[-3.7,.08],[-3.7,1.85]]){g.ellipsoid(x,.71,z,.30,.16,.33,C('#c1a88f'),MAT.fabric,18,9);}
    B(-1.68,.75,.76,.43,.045,.28,'#b1b8b3',MAT.stone);B(-1.68,.79,.76,.22,.045,.14,'#394c58',MAT.metal);
    B(-1.63,.77,1.42,.31,.032,.24,'#374044',MAT.solid);B(-1.63,.798,1.42,.28,.023,.21,'#c6ad84',MAT.fabric);
    for(let k=0;k<3;k++){B(-3.85,.91+k*.075,5.1,.43-k*.03,.07,.36,k%2?'#6c7c83':'#b99e7d',MAT.fabric);}
    B(4.32,1.09,.2,.34,.09,.31,'#9e7152',MAT.bark);g.ellipsoid(4.32,1.19,.2,.13,.08,.13,C('#a66035'),MAT.stone,16,9);
    for(let k=0;k<4;k++)g.ellipsoid(4.28+k*.07,1.23,.18,.065,.06,.065,C(k%2?'#9f392b':'#d6aa48'),MAT.solid,12,6);
    g.tube([4.65,1.05,.88],[4.65,1.23,.88],.09,.085,C('#ece5d5'),MAT.stone,14);
    B(4.73,.21,-1.65,1.22,.035,.81,'#687b7b',MAT.metal);B(4.03,1.69,-1.79,.06,.30,.18,'#24363b',MAT.glass);
    for(let k=0;k<6;k++){B(3.18+k*.12,1.17,-3.45,.075,.16,.09,k%2?'#bbc7b5':'#dee0d6',MAT.stone);}
    for(let z=-5.8;z<=5.8;z+=.46)B(-5.45,.18,z,.055,.10,.42,'#9a8066',MAT.bark);
    B(.07,2.36,3.67,.05,.12,1.75,'#d0bfaa',MAT.bark);
    """)
    # Shared code, inserted before initialisation (all dependencies already declared).
    before("// ---------------- INIT & MAIN LOOP ----------------",r"""
  // METRO HORIZONS V2 - owned vehicles, dining and animation.
  let mealAnim=null,hitFlash=0;
  const npcSoftwareMeshes=new Map();
  function ownedCar(id){return ['gt','drift','cruiser','luxury'].includes(id)||(save.ownedCars||[]).includes(id);}
  function vehicleHeight(){return ({luxury:1.14,super:.78,suv:1.48,sport:.91})[save.profileId]||1.02;}
  function variantCarGeometry(body,id){
    const g=new Geo();g.v=body.v.slice();const heights={luxury:1.18,super:.72,suv:1.70,sport:.89};const h=heights[id]||1;
    for(let k=0;k<g.v.length;k+=12){const y=g.v[k+1];if(y>1.0){g.v[k+1]=1+(y-1)*h;g.v[k+2]+=id==='luxury'?(y-1)*.17:id==='suv'?(y-1)*-.22:0;}}
    const trim=C('#252d33'),chrome=C('#acb2b5');if(id==='luxury'||id==='suv'){g.box(0,.73,2.34,1.03,.37,.09,trim,MAT.metal);for(let i=-5;i<=5;i++)g.box(i*.084,.73,2.395,.024,.32,.025,chrome,MAT.metal);}
    if(id==='super'||id==='sport'){g.box(0,.98,-2.03,1.8,.075,.29,trim,MAT.metal);for(const x of [-.55,.55])g.box(x,.89,-2.03,.06,.19,.09,trim,MAT.metal);}
    return g;
  }
  function dealerPurchase(id){const p=PROFILES.find(p=>p.id===id),s=cityDestination('dealership');if(!p||!s)return;
    if(!onFoot||cityNear()?.id!=='dealership'){phoneNotice('Get out and visit Apex Motors first.');return;}
    if(!ownedCar(id)){if(save.credits<p.price){phoneNotice('Not enough cash for this car.');return;}save.credits-=p.price;save.ownedCars=[...(save.ownedCars||[]),id];}
    save.profileId=id;save.paint=p.paint||save.paint;player.hp=p.hp;cityFuel=100;save.cityFuel=100;
    const road=cityRoadPoint(s.dx,s.dz);parkedCar={x:road.x,z:road.z,y:groundY(road.x,road.z)+.7,yaw:road.axis==='v'?0:Math.PI/2,wheelSpin:0};persistSave();closePhone();notifyWorld(p.name+' ready on the road outside. Press E beside it.',5);
  }
  function isRestaurant(id){return ['restaurant','bistro','sushi','diner'].includes(id);}
  function diningMenu(id){if(id==='sushi')return [['Salmon sushi platter',24,70,20],['Ramen bowl',16,65,35],['Green tea',4,5,50]];if(id==='bistro')return [['Grilled steak',32,85,15],['Pasta primavera',19,72,20],['Sparkling water',4,0,55]];if(id==='diner')return [['Double cheeseburger',15,70,15],['Pancake breakfast',13,55,25],['Milkshake',7,20,40]];return [['Fish and chips',18,75,15],['Roast chicken',22,80,20],['Orange juice',5,8,50]];}
  function enterDining(s){if(!onFoot||insideShop||cityNear()?.id!==s.id){notifyWorld('Walk to the restaurant entrance first.',3);return false;}
    outdoorPose={x:player.x,z:player.z,y:player.y,yaw:player.yaw,camYaw:footCameraYaw,footView,pitch:footPitch};
    insideShop={...s,type:'cafe',dining:true,targets:[]};player.x=0;player.z=-4.55;player.y=.7;player.yaw=0;player.vx=player.vz=player.speed=0;
    footCameraYaw=0;footView='third';footPitch=.025;footBlend=footRunBlend=footJump=footJumpV=0;resetAttack();smoothCamera=null;shadowStamp=-1;updateModeUI();
    notifyWorld('Welcome to '+s.name+' · Interact to order from the menu.',5);return true;
  }
  function diningInteract(){if(mealAnim){notifyWorld('Finish eating first.',2);return;}if(Math.hypot(player.x,player.z+5.7)<1.1){leaveShop();return;}openPhone('dine');}
  function mealGeometry(){const g=new Geo();g.ellipsoid(0,0,0,.057,.027,.05,C('#c59056'),MAT.stone,16,9);g.ellipsoid(0,.018,0,.058,.009,.05,C('#608644'),MAT.leaf,12,6);g.ellipsoid(0,.034,0,.057,.024,.05,C('#dbb076'),MAT.stone,16,9);return g;}
  function startMeal(m,paid){if(mealAnim||!onFoot){phoneNotice('Finish your current action first.');return false;}if(paid&&save.credits<m[1]){phoneNotice('Not enough cash.');return false;}
    if(paid)save.credits-=m[1];mealAnim={name:m[0],elapsed:0,food:m[2],water:m[3]};persistSave();closePhone();footView='third';smoothCamera=null;updateModeUI();notifyWorld('Eating '+m[0]+'…',5);return true;
  }
  function stepMeal(dt){if(!mealAnim)return;const m=mealAnim,elapsed=Math.min(dt,5-m.elapsed),l=lifeState();m.elapsed+=elapsed;l.hunger=clamp(l.hunger+m.food*elapsed/5,0,100);l.thirst=clamp(l.thirst+m.water*elapsed/5,0,100);if(m.elapsed>=4.999){energy=Math.min(100,energy+20);l.wellness=Math.min(100,l.wellness+5);l.meals=(l.meals||0)+1;mealAnim=null;persistSave();notifyWorld('Meal finished · food '+Math.ceil(l.hunger)+'% · water '+Math.ceil(l.thirst)+'%',4);}}
  for(const id of ['restaurant','bistro','sushi','diner']){serviceButtons[id]=[];lifeServiceButtons[id]=[['dinein','Enter restaurant & view menu'],['foodapp','Order a delivery instead']];}
  lifeServiceButtons.dealership=[['dealership','Browse cars · Buy and collect']];
  """)
    # Avoid moving while holding food, avoid carryover if game reset.
    rep("function resetLifePlus(){","function resetLifePlus(){mealAnim=null;")
    # The original helper declares speed differently in each edition, so replace the common part.
    s=s.replace("(run?4.6:1.65)*((punchTime>=0","(mealAnim?0:(run?4.6:1.65))*((punchTime>=0",1)
    # Headline and update version.
    s=s.replace("<title>Horizon Drive", "<title>Metro Horizons | Horizon Drive",1)
    return s

for rel in paths:
    f=root/rel
    original=f.read_text(encoding="utf-8")
    try: upgraded=upgrade(original)
    except Exception as e: raise RuntimeError(rel+": "+str(e)) from e
    f.write_text(upgraded,encoding="utf-8")
    # Validate every inline JavaScript block prior to publication.
    for i,js in enumerate(re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>',upgraded,flags=re.S|re.I)):
        if js.strip():
            import tempfile
            with tempfile.NamedTemporaryFile(suffix=".js",mode="w",encoding="utf-8") as t:
                t.write(js);t.flush();subprocess.run(["node","--check",t.name],check=True)
    print("Upgraded and syntax checked",rel,len(upgraded))
sw=root/"web/sw.js"
if sw.exists(): sw.write_text(sw.read_text().replace("horizon-drive-mobile-v1","horizon-drive-mobile-v2"),encoding="utf-8")
