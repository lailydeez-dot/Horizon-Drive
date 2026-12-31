// HORIZON_CITY_LIFE_V7
// Added shop types use existing walkable stores with their own stock and signs.
const megaStores=[
 ['bakery','Golden Crust Bakery','BAKERY','#bf8c56','market','city',-65,40,[['bread','Fresh bread',8,'food',30],['pastry','Butter pastry',12,'food',24]]],
 ['pharmacy','Wellcare Pharmacy','PHARMACY','#6ba49a','market','city',45,65,[['bandage','First aid kit',25,'wellness',30],['vitamins','Vitamin drink',14,'wellness',12]]],
 ['books','Chapter & Verse','BOOKS','#9a7760','market','city',-45,-65,[['novel','Mystery novel',22,'collectible',0],['guidebook','Travel guidebook',18,'collectible',0]]],
 ['electronics','Pixel Electronics','TECH','#556eae','market','city',65,-45,[['cameraKit','Camera accessory kit',60,'collectible',0],['headphones','Headphones',35,'collectible',0]]],
 ['sports','Summit Sports','SPORTS','#698b74','clothing','city',-100,-45,[['sportsDrink','Sports drink',12,'drink',42],['trainers','Running trainers',45,'collectible',0]]],
 ['florist','Bloom Florist','FLOWERS','#b87a9e','market','city',-100,65,[['flowers','Flower bouquet',15,'material',0],['seeds','Garden seeds',9,'material',0]]],
 ['pet','Happy Paws','PETS','#c39169','market','city',105,35,[['petFood','Pet food',8,'material',0],['petToy','Pet toy',18,'collectible',0]]],
 ['homeware','Oak & Home','HOMEWARE','#927e6e','market','city',105,-95,[['soap','Laundry soap',7,'material',0],['blanket','Soft blanket',26,'collectible',0]]],
 ['tea','Jade Tea House','TEA','#789579','cafe','city',-105,-105,[['teaLeaves','Tea leaves',5,'material',0],['icedTea','Iced tea',8,'drink',32]]],
 ['gift','Little Wonders','GIFTS','#947eb1','market','city',45,150,[['giftBox','Wrapped gift',20,'material',0],['postcard','Postcard',5,'material',0]]],
 ['auto','Motor Essentials','AUTO PARTS','#687c90','market','city',-150,45,[['wax','Car wax',12,'material',0],['toolKit','Travel tool kit',55,'collectible',0]]],
 ['produce','Fresh Harvest','PRODUCE','#7f9a51','market','city',150,-45,[['produce','Fresh vegetables',10,'material',0],['fruit','Fresh fruit',8,'food',22]]]
];
const megaStoreSpecs=new Map(megaStores.map(x=>[x[0],x]));
function registerMegaStores(){
  for(const [id,name,kind,color,base,town,x,z,stock] of megaStores){
    SHOP_TYPES[id]={...SHOP_TYPES[base],label:name,kind,color,base,itemIds:stock.map(g=>'mega_'+g[0])};
    for(const [key,label,price,effect,value] of stock)GOODS['mega_'+key]={name:label,price,type:effect==='collectible'?'collectible':effect==='material'?'material':'consumable',energy:effect==='food'?8:0,megaEffect:effect,megaValue:value,desc:effect==='material'?'Use in City Life activities.':effect==='collectible'?'Unlocks an activity or a useful tool.':('Restores '+value+' '+(effect==='food'?'food':effect==='drink'?'hydration':'wellness')+'.')};
  }
}
function initMegaShops(){for(const [id,name,kind,color,base,town,x,z] of megaStores){let shop=addShopSite('mega-'+id,town,id,x,z);if(!shop){for(const key of ['pine','coral','willow','northport','farm','beach','savanna','alpine','red']){const n=NODE[key];if(!n)continue;shop=addShopSite('mega-'+id,key,id,n.x+35,n.z-30);if(shop)break;}}if(shop)shop.name=name;}}
function megaShopPrice(g){return Math.max(1,Math.ceil(g.price*(megaBuff('coupon')?.8:1)));}
function megaPurchase(id,cost){const m=megaState();m.spending+=cost;m.loyalty+=Math.max(1,Math.floor(cost/5));m.bought[id]=(m.bought[id]||0)+1;if(megaBuff('coupon'))unlimitedEffects.mega_coupon=0;}
function megaUseProduct(id){const g=GOODS[id];if(!g?.megaEffect||g.type!=='consumable')return;const l=lifeState(),k={food:'hunger',drink:'thirst',wellness:'wellness'}[g.megaEffect];if(k)l[k]=Math.min(100,l[k]+g.megaValue);megaState().recycle++;}
const megaFeatures=[
 ['resale','Item resale','Sell spare items for half their original value.','Commerce'],
 ['loyalty','Shop loyalty','Earn points from every shop purchase and redeem them.','Commerce'],
 ['list','Shopping list','Save a checklist of goods to buy.','Commerce'],
 ['budget','Spending budget','Track weekly spending against a chosen limit.','Commerce'],
 ['gifts','Family gifts','Give flowers, postcards or gifts to relatives.','Commerce'],
 ['pantry','Home pantry','Store and retrieve supplies inside your apartment.','Home'],
 ['recipes','Recipe cooking','Use real inventory ingredients to cook meals.','Home'],
 ['tea','Tea brewing','Brew tea using purchased leaves.','Home'],
 ['garden','Kitchen garden','Plant, grow and harvest vegetables.','Home'],
 ['pet','Virtual pet','Adopt, feed and play with your own companion.','Home'],
 ['reading','Reading sessions','Read an owned book to gain XP.','Home'],
 ['meditation','Meditation','Rest quietly and restore wellness.','Home'],
 ['laundry','Laundry','Use soap to wash clothes and gain wellness.','Home'],
 ['picnic','Picnic','Enjoy purchased food in Central Gardens.','Home'],
 ['alarm','Personal timer','Set an in-game countdown alarm.','Home'],
 ['service','Service history','Log vehicle condition and maintenance.','Vehicles'],
 ['wash','Car wash','Clean and polish your vehicle using wax.','Vehicles'],
 ['paints','Paint presets','Save and apply your own vehicle paint colours.','Vehicles'],
 ['limiter','Speed limiter','Set an optional maximum driving speed.','Vehicles'],
 ['odometer','Vehicle odometer','Track distance separately for each owned car.','Vehicles'],
 ['steps','Walking tracker','Track walking distance and estimated steps.','Travel'],
 ['speed','Speed records','Record the fastest speed driven.','Vehicles'],
 ['trip','Multi-stop GPS','Plan a route with several destinations.','Travel'],
 ['notes','Map notes','Attach notes to locations and navigate back.','Travel'],
 ['stamps','Travel stamps','Visit regional towns to collect passport stamps.','Travel'],
 ['journal','Travel journal','Keep a personal in-game journal.','Travel'],
 ['goal','Savings goal','Track savings against a chosen target.','Commerce'],
 ['streak','Daily attendance','Build a consecutive daily attendance streak.','Progress'],
 ['errand','Neighbourhood errands','Collect parcels and deliver them to destinations.','Progress'],
 ['recycling','Recycling','Return used product packaging for credits.','Commerce'],
 ['quiz','City trivia','Answer questions about the game world.','Progress'],
 ['captions','Photo captions','Add captions to your saved photographs.','Travel'],
 ['parking','Precision parking','Drive to a target and stop accurately.','Vehicles'],
 ['basket','Shopping challenge','Complete a shopping basket and claim a reward.','Progress'],
 ['weekly','Weekly challenges','Complete activities and skill objectives for weekly rewards.','Progress']
];
const megaAbilities=[
 ['stride','Power Walk','foot',25,3,'Walk 35% faster for 15 seconds.'],
 ['agility','Agile Turning','foot',25,3,'Turn 60% faster for 15 seconds.'],
 ['softland','Soft Landing','outdoor',25,4,'Slow your descent from jumps for 10 seconds.'],
 ['stepup','Step Assist','outdoor',30,4,'Step up gentle height changes for 15 seconds.'],
 ['footstop','Instant Stop','foot',8,0,'Immediately stop your walking momentum.'],
 ['retreat','Backstep','outdoor',8,4,'Step backwards two metres if the route is clear.'],
 ['side','Sidestep','outdoor',8,4,'Step sideways two metres with collision checks.'],
 ['recover','Rapid Recovery','foot',45,0,'Double passive energy recovery for 20 seconds.'],
 ['foodsave','Food Saver','any',90,0,'Reduce food drain by 75% for 45 seconds.'],
 ['watersave','Water Saver','any',90,0,'Reduce hydration drain by 75% for 45 seconds.'],
 ['wellguard','Wellness Guard','any',90,0,'Prevent passive wellness loss for 30 seconds.'],
 ['eco','Eco Drive','car',55,0,'Reduce fuel consumption by 55% for 30 seconds.'],
 ['wetgrip','Rain Handling','car',40,0,'Reduce rain-related traction loss for 20 seconds.'],
 ['offroad','Rough Road Assist','car',45,0,'Improve off-road grip for 20 seconds.'],
 ['reverse','Reverse Assist','car',25,0,'Improve reversing acceleration for 15 seconds.'],
 ['tightturn','Tight Turning','car',30,0,'Increase low-speed steering response for 15 seconds.'],
 ['driftctrl','Drift Control','car',35,0,'Improve stability while drifting for 15 seconds.'],
 ['launch','Launch Assist','car',35,0,'Increase low-speed acceleration for 10 seconds.'],
 ['crashguard','Impact Cushion','car',60,0,'Reduce collision damage for 20 seconds.'],
 ['cruise','Cruise Hold','car',40,0,'Maintain current forward speed for 20 seconds; brake to cancel.'],
 ['brakeassist','Brake Assist','car',30,0,'Increase ordinary braking force for 15 seconds.'],
 ['parkmode','Parking Mode','car',20,0,'Limit speed to 12 km/h for 20 seconds.'],
 ['findclinic','Clinic Finder','any',15,0,'Set GPS to the hospital.'],
 ['findfood','Restaurant Finder','any',15,0,'Find the nearest restaurant.'],
 ['findfuel','Fuel Finder','any',15,0,'Set GPS to the fuel station.'],
 ['findstore','Shop Finder','any',15,0,'Find the closest walk-in shop.'],
 ['findhome','Home Route','any',15,0,'Navigate to your apartment.'],
 ['findtown','Town Explorer','any',25,0,'Navigate to the closest unvisited regional town.'],
 ['portrait','Portrait Pose','foot',12,0,'Switch to a close-up character camera.'],
 ['snapshot','Instant Photo','any',15,0,'Capture a photo for your gallery.'],
 ['checkin','Family Check-in','any',60,0,'Send a friendly message to your in-game mum.'],
 ['petbond','Pet Bond','any',45,0,'Give your adopted virtual pet attention.'],
 ['grow','Garden Boost','foot',60,0,'Advance a planted garden crop by 20 seconds at home.'],
 ['coupon','Shopping Voucher','any',120,0,'Save 20% on your next shop purchase within 45 seconds.'],
 ['kit','Travel Kit','any',180,0,'Replenish one water bottle and one snack pack.']
].map(([id,name,mode,cool,cost,desc])=>({id:'mega_'+id,name,mode,cool,cost,desc}));
let megaTask=null,megaErrand=null,megaParking=null,megaLastPos=null,megaTick=0,megaClock=0,megaCruise=0;
const megaWeek=()=>Math.floor((Date.now()+3*86400000)/604800000);
function megaState(){
  if(!save.mega||typeof save.mega!=='object')save.mega={};const m=save.mega;
  for(const k of ['bought','pantry','odometer','done','captions'])if(!m[k]||typeof m[k]!=='object'||Array.isArray(m[k]))m[k]={};
  for(const k of ['list','service','paints','trip','notes','stamps','journal'])if(!Array.isArray(m[k]))m[k]=[];
  for(const k of ['loyalty','recycle','walked','topSpeed','loyaltySpent','clock','wash','alarm'])if(!Number.isFinite(m[k]))m[k]=0;
  if(m.week!==megaWeek()){m.week=megaWeek();m.spending=0;m.weekly={tasks:0,skills:0,claimed:false};}
  if(!m.weekly)m.weekly={tasks:0,skills:0,claimed:false};
  if(!Number.isFinite(m.spending))m.spending=0;
  if(!Number.isFinite(m.budget))m.budget=500;
  if(!Number.isFinite(m.goal))m.goal=2000;
  if(!m.pet)m.pet={adopted:false,name:'Pippin',food:100,happy:100};
  if(!m.streak)m.streak={day:'',count:0,claimed:''};
  if(!m.basket)m.basket={day:'',claimed:false,baseline:{}};
  if(!m.quiz)m.quiz={index:0,score:0,claimed:false};
  if(!Number.isFinite(m.limiter))m.limiter=0;
  if(!m.garden)m.garden={planted:false,elapsed:0};
  return m;
}
function megaBuff(id){return unlimitedBuff('mega_'+id);}
function megaDone(id){const m=megaState();m.done[id]=(m.done[id]||0)+1;m.weekly.tasks++;persistSave();}
function megaReward(id,credits,xp,msg){megaDone(id);unlimitedReward(credits,xp,msg);}
function megaSafe(){return ['playing','phone'].includes(gameState)&&!amusementRide&&cityRide?.state!=='riding'&&!mealAnim;}
function megaHome(){return onFoot&&insideShop?.type==='home';}
function megaAt(id,range=10){const s=cityDestination(id);return !insideShop&&s&&Math.hypot(player.x-s.dx,player.z-s.dz)<=range;}
function megaHas(id,n=1){return shopOwned(id)>=n;}
function megaConsume(id,n=1){if(!megaHas(id,n))return false;inv()[id]=shopOwned(id)-n;return true;}
function megaAdd(id,n=1){inv()[id]=shopOwned(id)+n;}
function megaPin(s){if(!s)return false;setCityPin(s);return true;}
function megaFail(msg){unlimitedNotice(msg);return false;}
function megaReset(){megaTask=megaErrand=megaParking=megaLastPos=null;megaCruise=0;}
function megaSkill(id){
  const k=id.slice(5),m=megaState(),l=lifeState();
  if(['stride','agility','softland','stepup','recover','foodsave','watersave','wellguard','eco','wetgrip','offroad','reverse','tightturn','driftctrl','launch','crashguard','brakeassist','parkmode','coupon'].includes(k)){
    const sec={stride:15,agility:15,softland:10,stepup:15,recover:20,foodsave:45,watersave:45,wellguard:30,eco:30,wetgrip:20,offroad:20,reverse:15,tightturn:15,driftctrl:15,launch:10,crashguard:20,brakeassist:15,parkmode:20,coupon:45}[k];unlimitedEffects[id]=sec;
  }else switch(k){
    case 'footstop':player.vx=player.vz=player.speed=0;break;
    case 'retreat':case 'side':{if(megaTask||unlimitedTask)return megaFail('Finish the current task first.');const yaw=player.yaw+(k==='retreat'?Math.PI:Math.PI/2),base=walkGround(player.x,player.z);let x=player.x,z=player.z;
      for(let i=0;i<8;i++){const nx=x+Math.sin(yaw)*.25,nz=z+Math.cos(yaw)*.25;if(!footClear(nx,nz)||Math.abs(walkGround(nx,nz)-base)>.45)break;x=nx;z=nz;}if(Math.hypot(x-player.x,z-player.z)<.25)return megaFail('No clear space.');player.x=x;player.z=z;player.y=walkGround(x,z)+.7+footJump;player.vx=player.vz=0;smoothCamera=null;break;}
    case 'cruise':{const f=player.vx*Math.sin(player.yaw)+player.vz*Math.cos(player.yaw);if(f<4)return megaFail('Drive forward before using cruise hold.');megaCruise=Math.min(f,getProfile().maxSpeed);unlimitedEffects[id]=20;break;}
    case 'findclinic':if(!megaPin(cityDestination('hospital')))return false;break;
    case 'findfood':{const a=citySites.filter(s=>isRestaurant(s.id)).sort((a,b)=>Math.hypot(a.dx-player.x,a.dz-player.z)-Math.hypot(b.dx-player.x,b.dz-player.z));if(!megaPin(a[0]))return false;break;}
    case 'findfuel':if(!megaPin(cityDestination('fuel')))return false;break;
    case 'findstore':if(!megaPin(nearestShop().shop))return false;break;
    case 'findhome':if(!megaPin(cityDestination('apartments')))return false;break;
    case 'findtown':{const a=regionalRideDestinations().filter(s=>!m.stamps.includes(s.id)).sort((a,b)=>Math.hypot(a.dx-player.x,a.dz-player.z)-Math.hypot(b.dx-player.x,b.dz-player.z));if(!megaPin(a[0]))return megaFail('You have visited every town.');break;}
    case 'portrait':footView='portrait';smoothCamera=null;updateModeUI();break;
    case 'snapshot':takeLifePhoto();break;
    case 'checkin':if(!familyReply('mum','check'))return false;break;
    case 'petbond':if(!m.pet.adopted)return megaFail('Adopt a pet first.');m.pet.happy=Math.min(100,m.pet.happy+25);break;
    case 'grow':if(!megaHome()||!m.garden.planted)return megaFail('Plant a crop in your apartment first.');m.garden.elapsed=Math.min(60,m.garden.elapsed+20);break;
    case 'kit':megaAdd('water');megaAdd('snack');break;
    default:return false;
  }m.weekly.skills++;return true;
}
function megaSell(id){const g=GOODS[id];if(!g||!megaHas(id)||id===save.outfit||id===save.equipped||!['consumable','material','collectible','clothing'].includes(g.type))return megaFail('Item cannot be sold.');if(!insideShop||insideShop.dining||insideShop.type==='home')return megaFail('Visit a shop to sell.');megaConsume(id);megaReward('resale',Math.floor(g.price/2),0,'Item sold');return true;}
function megaRedeem(){const m=megaState();if(m.loyalty<30)return megaFail('You need 30 loyalty points.');m.loyalty-=30;m.loyaltySpent+=30;megaReward('loyalty',15,0,'Loyalty reward');return true;}
function megaList(id){const m=megaState();if(!GOODS[id])return false;if(m.list.includes(id))m.list=m.list.filter(x=>x!==id);else if(m.list.length<25)m.list.push(id);persistSave();return true;}
function megaGift(id,person){if(!familyPerson(person)||!['mega_flowers','mega_giftBox','mega_postcard'].includes(id)||!megaConsume(id))return megaFail('Buy a gift first.');const r=familyRecord(person);r.bond=Math.min(100,r.bond+8);familyWrite(person,familyPerson(person).name,'Thank you for the '+GOODS[id].name+'!');megaReward('gifts',0,8,'Gift sent');return true;}
function megaPantry(id,store){const m=megaState(),g=GOODS[id];if(!megaHome()||!g||!['material','consumable'].includes(g.type))return megaFail('Use the pantry at home.');if(store){if(!megaConsume(id))return false;m.pantry[id]=(m.pantry[id]||0)+1;}else{if(!(m.pantry[id]>0))return false;m.pantry[id]--;megaAdd(id);}persistSave();return true;}
function megaRecipe(kind){if(!megaHome()||!megaSafe()||megaTask)return megaFail('Cook in your apartment.');const r=kind==='salad'?['Garden salad',['mega_produce','mega_fruit'],65,25]:['Vegetable sandwich',['mega_bread','mega_produce'],80,15];if(!r[1].every(id=>megaHas(id)))return megaFail('Buy all recipe ingredients first.');if(!startMeal([r[0],0,r[2],r[3]],false))return false;r[1].forEach(id=>megaConsume(id));megaDone('recipes');return true;}
function megaPlant(){const m=megaState();if(!megaHome()||m.garden.planted||!megaConsume('mega_seeds'))return megaFail('At home, use one packet of seeds to plant.');m.garden={planted:true,elapsed:0};persistSave();return true;}
function megaHarvest(){const m=megaState();if(!megaHome()||!m.garden.planted||m.garden.elapsed<60)return megaFail('Crop is not ready.');m.garden={planted:false,elapsed:0};megaAdd('mega_produce',3);megaReward('garden',0,12,'Harvested three vegetables');return true;}
function megaPet(action){const m=megaState(),p=m.pet;if(action==='adopt'){if(p.adopted||save.credits<80||insideShop?.type!=='pet')return megaFail('Visit Happy Paws with $80 to adopt.');save.credits-=80;p.adopted=true;p.food=p.happy=100;}else{if(!p.adopted)return megaFail('Adopt a pet first.');if(action==='feed'){if(p.food>=99||!megaConsume('mega_petFood'))return megaFail('Pet food is needed or pet is full.');p.food=Math.min(100,p.food+40);}else if(action==='play'){if(p.happy>=99||!megaHas('mega_petToy'))return megaFail('Buy a toy or wait until your pet needs attention.');p.happy=Math.min(100,p.happy+30);}else return false;}megaDone('pet');return true;}
function megaStartTask(id){if(!megaSafe()||!onFoot||megaTask||megaErrand||megaParking||unlimitedTask||unlimitedTrial)return megaFail('Finish the current activity first.');const defs={tea:[5,'mega_teaLeaves'],reading:[15,null],meditation:[12,null],laundry:[10,'mega_soap'],picnic:[10,'mega_bread']},d=defs[id];if(!d)return false;
  if(id==='picnic'?insideShop||Math.hypot(player.x+120,player.z-120)>29:!megaHome())return megaFail(id==='picnic'?'Visit Central Gardens.':'Use this activity inside your home.');
  if(id==='reading'&&!megaHas('mega_novel')&&!megaHas('mega_guidebook'))return megaFail('Buy a book first.');
  if(d[1]&&!megaHas(d[1]))return megaFail('Buy the required item first.');
  megaTask={id,duration:d[0],item:d[1],x:player.x,z:player.z,elapsed:0,room:insideShop?.type||''};if(phoneOpen)closePhone();unlimitedNotice(id+' started. Stay nearby.');return true;
}
function megaFinishTask(){const a=megaTask;if(!a)return false;megaTask=null;if(a.item&&!megaConsume(a.item))return false;const l=lifeState();if(a.id==='tea')l.thirst=Math.min(100,l.thirst+40);if(a.id==='meditation'){l.wellness=Math.min(100,l.wellness+20);energy=Math.min(100,energy+15);}if(a.id==='laundry')l.wellness=Math.min(100,l.wellness+12);if(a.id==='picnic'){l.hunger=Math.min(100,l.hunger+35);l.wellness=Math.min(100,l.wellness+10);}megaReward(a.id,0,8,a.id+' complete');return true;}
function megaService(){if(onFoot||player.speed>1||(!megaAt('fuel')&&!megaAt('workshop')&&!megaAt('dealership')))return megaFail('Stop at a repair service.');if(save.credits<40)return megaFail('Service costs $40.');const m=megaState();save.credits-=40;player.hp=getProfile().hp;m.service.unshift({car:save.profileId,date:unlimitedDay(),km:Math.round((m.odometer[save.profileId]||0)/100)/10});m.service=m.service.slice(0,12);megaDone('service');return true;}
function megaWash(){if(onFoot||player.speed>1||!megaAt('fuel')||!megaConsume('mega_wax'))return megaFail('Stop at Metro Fuel with car wax.');megaState().wash=1;megaDone('wash');return true;}
function megaPaint(){const m=megaState();if(!/^#[0-9a-f]{6}$/i.test(save.paint)||m.paints.includes(save.paint)||m.paints.length>=10)return false;m.paints.push(save.paint);persistSave();return true;}
function megaSaveNote(text){const m=megaState();text=String(text||'').trim().slice(0,100);if(!text||insideShop||m.notes.length>=20)return false;m.notes.push({id:'note:'+Date.now(),name:text,dx:player.x,dz:player.z});persistSave();return true;}
function megaJournal(text){const m=megaState();text=String(text||'').trim().slice(0,200);if(!text)return false;m.journal.unshift({date:unlimitedDay(),text,place:getZone(player.x,player.z)});m.journal=m.journal.slice(0,30);persistSave();return true;}
function megaAttendance(){const m=megaState(),s=m.streak,today=unlimitedDay();if(s.day===today)return false;const yesterday=new Date(Date.now()-86400000).toISOString().slice(0,10);s.count=s.day===yesterday?s.count+1:1;s.day=today;megaReward('streak',Math.min(s.count*10,70),3,'Daily check-in');return true;}
function megaErrandStart(){if(!megaSafe()||megaErrand||megaTask||megaParking||insideShop)return false;const a=cityDestination('museum')||cityDestination('park'),b=cityDestination('apartments');megaErrand={stage:0,pick:a,drop:b};megaPin(a);return true;}
function megaInteract(){const a=megaErrand;if(!a||!onFoot||insideShop)return false;const s=a.stage===0?a.pick:a.drop;if(Math.hypot(player.x-s.dx,player.z-s.dz)>5)return false;if(a.stage===0){a.stage=1;megaPin(a.drop);unlimitedNotice('Parcel collected. Deliver it to the apartments.');}else{megaErrand=null;megaReward('errand',65,15,'Parcel delivered');}return true;}
function megaRecycle(){const m=megaState();if(m.recycle<1||!megaAt('park',20))return megaFail('Bring used packaging to Central Gardens.');const n=m.recycle;m.recycle=0;megaReward('recycling',n*3,5,'Packaging recycled');return true;}
const megaQuiz=[['How many rides are at Adventure Kingdom?', ['2','3','5'],1],['What is the name of the public park?',['Central Gardens','North Park','Palm Gardens'],0],['What app contains family contacts?',['Wallet','Taxi','Family'],2],['What is the free starter car?',['Atlas LX','Apex S Executive','Vortex R'],1],['Which shop sells books?',['Golden Crust','Chapter & Verse','Happy Paws'],1]];
function megaAnswer(i){const q=megaState().quiz;if(q.index>=megaQuiz.length)return false;if(i===megaQuiz[q.index][2])q.score++;q.index++;persistSave();if(q.index===megaQuiz.length&&!q.claimed){q.claimed=true;megaReward('quiz',q.score*10,q.score*3,'Quiz complete: '+q.score+'/'+megaQuiz.length);}return true;}
function megaParkingStart(){if(!megaSafe()||onFoot||insideShop||megaParking||megaTask||megaErrand||unlimitedTrial||activeMission)return false;megaParking={x:0,z:80,held:0};megaPin({id:'mega-park',name:'Precision parking target',dx:0,dz:80});return true;}
function megaBasket(){const m=megaState();if(m.basket.day===unlimitedDay())return;const ids=['mega_bread','mega_fruit','mega_teaLeaves'];m.basket={day:unlimitedDay(),claimed:false,baseline:Object.fromEntries(ids.map(id=>[id,m.bought[id]||0]))};persistSave();}
function megaClaimBasket(){megaBasket();const m=megaState(),b=m.basket;if(b.claimed||!Object.entries(b.baseline).every(([id,n])=>(m.bought[id]||0)>n))return false;b.claimed=true;megaReward('basket',90,15,'Shopping challenge complete');return true;}
function megaClaimWeekly(){const w=megaState().weekly;if(w.claimed||w.tasks<5||w.skills<10)return false;w.claimed=true;unlimitedReward(300,50,'Weekly challenge complete');return true;}
function megaCarColor(){const c=hexToRgb(save.paint),d=megaState().wash;return c.map(v=>Math.min(1,v*(1+d*.09)+d*.018));}
function stepMega(dt){
  const m=megaState();m.clock+=dt;megaClock+=dt;
  if(m.alarm>0){m.alarm=Math.max(0,m.alarm-dt);if(m.alarm===0){unlimitedNotice('Your in-game timer has finished!');persistSave();}}
  if(m.garden.planted)m.garden.elapsed=Math.min(60,m.garden.elapsed+dt);
  if(m.pet.adopted){m.pet.food=Math.max(0,m.pet.food-dt*.025);m.pet.happy=Math.max(0,m.pet.happy-dt*.012);}
  const mode=insideShop?'inside':cityRide?.state==='riding'?'passenger':onFoot?'foot':'car';
  if(megaLastPos&&megaLastPos.mode===mode){const d=Math.hypot(player.x-megaLastPos.x,player.z-megaLastPos.z);if(d<=Math.max(3,player.speed*dt*2+.2)){if(mode==='foot'||mode==='inside')m.walked+=d;else if(mode==='car'){m.odometer[save.profileId]=(m.odometer[save.profileId]||0)+d;m.wash=Math.max(0,m.wash-d*.0002);m.topSpeed=Math.max(m.topSpeed,player.speed*3.6);}}}
  megaLastPos={mode,x:player.x,z:player.z};
  if(megaTask){const a=megaTask;if(!onFoot||Math.hypot(player.x-a.x,player.z-a.z)>2.5||(insideShop?.type||'')!==a.room||amusementRide){megaTask=null;unlimitedNotice('Activity cancelled.');}else{a.elapsed+=dt;if(a.elapsed>=a.duration)megaFinishTask();}}
  if(megaParking){if(onFoot||insideShop||activeMission){megaParking=null;}else if(Math.hypot(player.x-megaParking.x,player.z-megaParking.z)<3&&player.speed<.6){megaParking.held+=dt;if(megaParking.held>=3){megaParking=null;megaReward('parking',45,15,'Precision parking complete');}}else megaParking.held=0;}
  if(m.tripActive&&m.trip.length&&!insideShop){const s=m.trip[0];if(Math.hypot(player.x-s.dx,player.z-s.dz)<18){m.trip.shift();if(m.trip.length){const q=m.trip[0];cityPin={id:q.id,name:q.name,x:q.dx,z:q.dz,color:'#88dfba'};}else{m.tripActive=false;megaReward('trip',0,20,'Road trip complete');}persistSave();}}
  if(megaClock>2){megaClock=0;if(!insideShop){for(const s of regionalRideDestinations()){if(!m.stamps.includes(s.id)&&Math.hypot(player.x-s.dx,player.z-s.dz)<110){m.stamps.push(s.id);megaReward('stamps',10,5,'Passport stamped: '+s.name);break;}}}}
  megaTick+=dt;if(megaTick>=15){megaTick=0;persistSave();}
}
function megaHud(){if(megaTask)return megaTask.id.toUpperCase()+' · '+Math.max(0,Math.ceil(megaTask.duration-megaTask.elapsed))+'s';if(megaParking)return 'PRECISION PARKING · Stop at GPS marker for 3 seconds';if(megaErrand)return megaErrand.stage?'DELIVER PARCEL · K at apartments':'PICK UP PARCEL · K at marker';return '';}
function renderMegaPage(page,title,line,btn,pageTo,body){
  const m=megaState(),id=page.split(':')[1],nav=x=>pageTo('mega:'+x),act=(name,fn)=>btn(name,()=>{fn();if(phoneOpen)renderPhone();},'metroPrimary');
  const input=(placeholder,value='',type='text')=>{const n=document.createElement('input');n.type=type;n.value=value;n.placeholder=placeholder;n.className='metroSelect';n.style.cssText='width:100%;font-size:16px';n.addEventListener('keydown',e=>e.stopPropagation());n.addEventListener('keyup',e=>e.stopPropagation());body.append(n);return n;};
  const select=(items)=>{const n=document.createElement('select');n.className='metroSelect';for(const [v,label] of items){const o=document.createElement('option');o.value=v;o.textContent=label;n.append(o);}body.append(n);return n;};
  const goods=()=>Object.entries(GOODS).filter(([k,g])=>g.type!=='range'&&g.type!=='ammo');
  const owned=()=>goods().filter(([k])=>megaHas(k));
  const places=()=>rideDestinations('taxi');
  if(!id){title.textContent='City Life 70';line('35 new features · 35 new abilities','metroPhoneHero');btn('New abilities',()=>pageTo('skills'),'metroPrimary');btn('New shop directory',()=>nav('shops'),'metroPrimary');for(const group of ['Commerce','Home','Vehicles','Travel','Progress']){line(group.toUpperCase(),'metroEyebrow');for(const f of megaFeatures.filter(f=>f[3]===group))btn(f[1],()=>nav(f[0]));}return;}
  if(id==='shops'){title.textContent='New shops';for(const s of shops.filter(s=>s.id.startsWith('mega-'))){line(s.name+' · '+NODE[s.town].name);btn('Navigate to '+s.name,()=>megaPin(s));for(const k of SHOP_TYPES[s.type].itemIds)line(GOODS[k].name+' · '+money(GOODS[k].price));}return;}
  const f=megaFeatures.find(f=>f[0]===id);title.textContent=f?.[1]||'City Life';line(f?.[2]||'','metroPhoneHero');
  switch(id){
    case 'resale':for(const [k,g] of owned())act('Sell '+g.name+' · '+money(Math.floor(g.price/2)),()=>megaSell(k));break;
    case 'loyalty':line(m.loyalty+' points · 30 points = $15');act('Redeem 30 points',megaRedeem);break;
    case 'list':{const s=select(goods().map(([k,g])=>[k,g.name]));act('Add / remove item',()=>megaList(s.value));for(const k of m.list)line((megaHas(k)?'✓ ':'□ ')+GOODS[k]?.name);break;}
    case 'budget':{line('Weekly spending '+money(m.spending)+' / '+money(m.budget)+(m.spending>m.budget?' · Over budget':''));const n=input('Weekly budget',m.budget,'number');act('Set budget',()=>{m.budget=clamp(Math.floor(Number(n.value)||500),10,100000);persistSave();});break;}
    case 'gifts':{const s=select(familyPeople.map(p=>[p.id,p.name]));for(const k of ['mega_flowers','mega_giftBox','mega_postcard'])act('Send '+GOODS[k].name+' · '+shopOwned(k)+' owned',()=>megaGift(k,s.value));break;}
    case 'pantry':for(const [k,g] of goods().filter(([k,g])=>['material','consumable'].includes(g.type)&&(megaHas(k)||m.pantry[k]>0))){line(g.name+' · Bag '+shopOwned(k)+' · Pantry '+(m.pantry[k]||0));act('Store one',()=>megaPantry(k,true));act('Retrieve one',()=>megaPantry(k,false));}break;
    case 'recipes':act('Vegetable sandwich · bread + vegetables',()=>megaRecipe('sandwich'));act('Garden salad · vegetables + fruit',()=>megaRecipe('salad'));break;
    case 'garden':line(m.garden.planted?'Crop '+Math.floor(m.garden.elapsed)+'/60 sec':'No crop planted');act('Plant seeds',megaPlant);act('Harvest vegetables',megaHarvest);break;
    case 'pet':line(m.pet.adopted?m.pet.name+' · Food '+Math.round(m.pet.food)+'% · Happiness '+Math.round(m.pet.happy)+'%':'Adopt a virtual pet at Happy Paws · $80');if(m.pet.adopted){const n=input('Pet name',m.pet.name);act('Rename pet',()=>{m.pet.name=n.value.trim().slice(0,20)||'Pippin';persistSave();});act('Feed pet',()=>megaPet('feed'));act('Play with pet',()=>megaPet('play'));}else act('Adopt pet',()=>megaPet('adopt'));break;
    case 'tea':case 'reading':case 'meditation':case 'laundry':case 'picnic':act('Start '+f[1].toLowerCase(),()=>megaStartTask(id));break;
    case 'alarm':line('Remaining '+Math.ceil(m.alarm)+'s');for(const n of [30,60,120])act('Set '+n+' second timer',()=>{m.alarm=n;persistSave();});act('Cancel timer',()=>{m.alarm=0;persistSave();});break;
    case 'service':line('Condition '+Math.round(player.hp/getProfile().hp*100)+'%');act('Service vehicle · $40',megaService);for(const s of m.service)line(s.car+' · '+s.date+' · '+s.km+' km');break;
    case 'wash':line('Polish '+Math.round(m.wash*100)+'%');act('Apply car wax at fuel station',megaWash);break;
    case 'paints':{const n=input('Paint colour',save.paint,'color');act('Apply colour',()=>{if(/^#[0-9a-f]{6}$/i.test(n.value)){save.paint=n.value;persistSave();}});act('Save current colour',megaPaint);for(const c of m.paints)act('Apply '+c,()=>{save.paint=c;persistSave();});break;}
    case 'limiter':line(m.limiter?m.limiter+' km/h':'Off');for(const n of [0,30,50,80,110])act(n?n+' km/h':'Off',()=>{m.limiter=n;persistSave();});break;
    case 'odometer':for(const p of PROFILES.filter(p=>ownedCar(p.id)))line(p.name+' · '+((m.odometer[p.id]||0)/1000).toFixed(2)+' km');break;
    case 'steps':line((m.walked/1000).toFixed(2)+' km · '+Math.floor(m.walked/.75)+' estimated steps');break;
    case 'speed':line('Personal best '+Math.round(m.topSpeed)+' km/h');break;
    case 'trip':{const s=select(places().map(p=>[p.id,p.name]));act('Add stop',()=>{const p=cityDestination(s.value);if(p&&m.trip.length<8){m.trip.push({id:p.id,name:p.name,dx:p.dx,dz:p.dz});persistSave();}});for(let i=0;i<m.trip.length;i++)line((i+1)+'. '+m.trip[i].name);act('Start road trip',()=>{if(m.trip.length){m.tripActive=true;persistSave();megaPin(m.trip[0]);}});act('Clear stops',()=>{m.trip=[];m.tripActive=false;persistSave();});break;}
    case 'notes':{const n=input('Write a location note');act('Save here',()=>megaSaveNote(n.value));for(const p of m.notes)btn('Navigate: '+p.name,()=>megaPin(p));break;}
    case 'stamps':line(m.stamps.length+' / '+regionalRideDestinations().length+' stamps');for(const p of regionalRideDestinations().filter(p=>m.stamps.includes(p.id)))line('✓ '+p.name);break;
    case 'journal':{const n=input('Write a journal entry');act('Save entry',()=>megaJournal(n.value));for(const e of m.journal.slice(0,12))line(e.date+' · '+e.place+' · '+e.text);break;}
    case 'goal':{line('Savings '+money(save.cityBank||0)+' / '+money(m.goal));const n=input('Savings goal',m.goal,'number');act('Set target',()=>{m.goal=clamp(Math.floor(Number(n.value)||2000),1,100000);persistSave();});break;}
    case 'streak':line(m.streak.count+' consecutive days · Last: '+(m.streak.day||'Never'));act('Check in today',megaAttendance);break;
    case 'errand':line(megaErrand?'Current stage '+(megaErrand.stage+1)+'/2':'Collect a parcel, then deliver it on foot.');act('Start errand',megaErrandStart);break;
    case 'recycling':line(m.recycle+' used packages');act('Recycle at Central Gardens',megaRecycle);break;
    case 'quiz':{const q=m.quiz;if(q.index>=megaQuiz.length)line('Final score '+q.score+'/'+megaQuiz.length);else{line(megaQuiz[q.index][0]);megaQuiz[q.index][1].forEach((a,i)=>act(a,()=>megaAnswer(i)));}break;}
    case 'captions':{for(const [i,p] of lifeState().photos.entries()){line(p.place+' · '+p.time);const k=p.place+'|'+p.time+'|'+(p.image||'').slice(-50),n=input('Photo caption',m.captions[k]||'');act('Save caption',()=>{m.captions[k]=n.value.trim().slice(0,80);const keys=Object.keys(m.captions);while(keys.length>24)delete m.captions[keys.shift()];persistSave();});}break;}
    case 'parking':act('Start parking challenge',megaParkingStart);break;
    case 'basket':megaBasket();for(const [k,n] of Object.entries(m.basket.baseline))line(((m.bought[k]||0)>n?'✓ ':'□ ')+GOODS[k].name);act(m.basket.claimed?'Reward claimed':'Claim $90',megaClaimBasket);break;
    case 'weekly':line('Activities '+Math.min(5,m.weekly.tasks)+'/5 · New skills '+Math.min(10,m.weekly.skills)+'/10');act(m.weekly.claimed?'Reward claimed':'Claim $300',megaClaimWeekly);break;
  }
  if(megaTask||megaErrand||megaParking){line(megaHud());act('Cancel activity',()=>{megaTask=megaErrand=megaParking=null;});}btn('All City Life features',()=>pageTo('mega'));
}
registerMegaStores();
