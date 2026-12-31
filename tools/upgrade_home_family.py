#!/usr/bin/env python3
"""Home & Family update, applied after Metro Horizons to every existing edition."""
import pathlib, re, sys, subprocess, tempfile
root=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "source")
paths=["web/index.html","web/pc.html","android/app/src/main/assets/game.html","ios/HorizonDrive/game.html"]
def upgrade(s):
    if "HOME_AND_FAMILY_V3" in s:return s
    def rep(a,b):
        nonlocal s
        if a not in s: raise RuntimeError("Missing anchor: "+a[:100])
        s=s.replace(a,b,1)
    def before(a,b):rep(a,b+"\n"+a)
    # Rounded cuboid surface. Six subdivided faces are projected onto a rounded
    # box, with analytic smooth edge normals; no underlying rectangular core.
    before("  function homeGeometry(){",r"""
  // HOME_AND_FAMILY_V3: original curved 3D furniture and material upgrades.
  function roundedHomeBox(g,x,y,z,w,h,d,col,mat,r=.09,steps=6,yaw=0){
    const half=[w/2,h/2,d/2],radius=Math.min(r,...half.map(v=>v*.92)),inner=half.map(v=>v-radius),co=Math.cos(yaw),si=Math.sin(yaw);
    const rotate=p=>[p[0]*co+p[2]*si,p[1],-p[0]*si+p[2]*co];
    const point=(axis,side,u,v)=>{
      const p=[0,0,0],a=(axis+1)%3,b=(axis+2)%3;p[axis]=side*half[axis];p[a]=u*half[a];p[b]=v*half[b];
      const q=p.map((n,i)=>clamp(n,-inner[i],inner[i])),normal=unit(p.map((n,i)=>n-q[i])),local=q.map((n,i)=>n+normal[i]*radius),pos=rotate(local),n=rotate(normal);
      return [[pos[0]+x,pos[1]+y,pos[2]+z],n,[u*.5+.5,v*.5+.5]];
    };
    const triangle=(a,b,c)=>{
      if(cross(sub(b[0],a[0]),sub(c[0],a[0])).reduce((sum,k,i)=>sum+k*a[1][i],0)<0){const t=b;b=c;c=t;}
      for(const p of [a,b,c])g.vert(p[0],p[1],col,mat,p[2]);
    };
    // Include tangent transition coordinates so large furniture retains broad flat faces.
    for(let axis=0;axis<3;axis++)for(const side of [-1,1]){
      const ticks=axis=>Array.from(new Set([-1,-inner[axis]/half[axis],...Array.from({length:steps+1},(_,i)=>-1+2*i/steps),inner[axis]/half[axis],1])).sort((a,b)=>a-b);
      const us=ticks((axis+1)%3),vs=ticks((axis+2)%3);
      for(let i=0;i<us.length-1;i++)for(let j=0;j<vs.length-1;j++){const a=point(axis,side,us[i],vs[j]),b=point(axis,side,us[i+1],vs[j]),c=point(axis,side,us[i+1],vs[j+1]),d=point(axis,side,us[i],vs[j+1]);triangle(a,b,c);triangle(a,c,d);}
    }
  }
  """)
    rep("    // Lounge rug, sectional couch, cushions, solid wood coffee table and a TV.",r"""
    const R=(x,y,z,w,h,d,c,m=MAT.fabric,r=.09,yaw=0)=>roundedHomeBox(g,x,y,z,w,h,d,C(c),m,r,4,yaw);
    // Lounge rug, sectional couch, cushions, solid wood coffee table and a TV.
    """)
    rep("B(-3.65,.26,1.05,1.48,.43,3.17,'#626e70',MAT.fabric);B(-4.28,.79,1.05,.32,1.08,3.18,soft,MAT.fabric);",
        "R(-3.65,.31,1.05,1.48,.43,3.17,'#596d69',MAT.fabric,.13);R(-4.23,.79,1.05,.39,1.08,3.18,'#85958e',MAT.fabric,.16);for(const z of [-.25,2.35])for(const x of [-4.12,-3.12])g.tube([x,.03,z],[x,.15,z],.045,.052,C('#453a32'),MAT.bark,10);")
    rep("for(const z of [0.02,1.05,2.08]){B(-3.58,.60,z,1.12,.20,.98,soft,MAT.fabric);B(-4.00,.98,z,.30,.54,.93,'#a4adab',MAT.fabric);}",
        "for(const z of [0.02,1.05,2.08]){R(-3.58,.61,z,1.12,.25,.98,'#a1aca3',MAT.fabric,.11);R(-3.99,.98,z,.38,.60,.94,'#aab7af',MAT.fabric,.14);}")
    rep("for(const z of [-.46,2.56])B(-3.60,.76,z,1.52,.50,.24,'#748081',MAT.fabric);B(-3.68,1.0,2.19,.42,.40,.25,'#c3a06f',MAT.fabric,.14);",
        "for(const z of [-.46,2.56])R(-3.60,.76,z,1.52,.50,.28,'#778d83',MAT.fabric,.13);R(-3.70,1.04,2.17,.42,.44,.31,'#c49a60',MAT.fabric,.13,.14);R(-3.88,.96,.18,.32,.43,.47,'#d2c9b6',MAT.fabric,.14,-.24);")
    rep("B(-1.65,.51,1.0,1.10,.13,1.65,wood,MAT.bark);for(const x of [-2.08,-1.23])for(const z of [.35,1.65])B(x,.25,z,.10,.48,.10,char,MAT.metal);",
        "R(-1.65,.51,1.0,1.10,.13,1.65,'#a48058',MAT.bark,.055);for(const x of [-2.08,-1.23])for(const z of [.35,1.65])g.tube([x+.03,.035,z],[x,.48,z],.043,.063,C('#51463b'),MAT.bark,12);")
    rep("B(3.75,.24,4.75,2.45,.44,2.75,wood,MAT.bark);B(3.75,.53,4.75,2.37,.24,2.65,'#efeadf',MAT.fabric);B(3.75,.73,5.99,2.45,1.34,.18,'#847a6c',MAT.fabric);",
        "R(3.75,.24,4.75,2.45,.44,2.75,'#8d7c66',MAT.fabric,.14);R(3.75,.53,4.75,2.37,.24,2.65,'#efeadf',MAT.fabric,.115);R(3.75,.93,5.99,2.45,1.42,.24,'#786b5d',MAT.fabric,.115);for(let i=0;i<5;i++)R(2.81+i*.47,.99,5.83,.44,1.15,.13,'#9b8c77',MAT.fabric,.06);")
    rep("B(3.75,.69,4.32,2.40,.14,1.72,'#b0c0c1',MAT.fabric);for(const x of [3.13,4.37])B(x,.72,5.58,1.03,.20,.53,linen,MAT.fabric);B(3.75,.78,3.67,2.42,.06,.38,'#708587',MAT.fabric);",
        "R(3.75,.70,4.32,2.40,.23,1.72,'#b5c7c1',MAT.fabric,.11);for(const x of [3.13,4.37]){R(x,.75,5.56,1.03,.26,.59,'#eee6d7',MAT.fabric,.125);R(x,.77,5.22,.71,.24,.47,'#d2c1a8',MAT.fabric,.115);}R(3.75,.82,3.67,2.42,.10,.40,'#667f78',MAT.fabric,.04);")
    rep("B(5.05,1.56,5.45,.46,.30,.46,'#efe0c0',MAT.light);",
        "g.tube([5.05,1.41,5.45],[5.05,1.72,5.45],.28,.19,C('#efe0c0'),MAT.fabric,24);g.ellipsoid(5.05,1.45,5.45,.12,.055,.12,C('#fff0cf'),MAT.light,12,7);")
    rep("B(4.66,.99,.55,1.37,.10,3.18,stone,MAT.stone);","R(4.66,.99,.55,1.37,.10,3.18,'#ddd5c8',MAT.stone,.038);")
    rep("B(4.73,1.11,-1.65,1.25,2.22,.83,'#aab6b5',MAT.metal);",
        "R(4.73,1.11,-1.65,1.25,2.22,.83,'#b6c1c0',MAT.metal,.045);R(4.105,.58,-1.65,.045,1.03,.77,'#9eaaaa',MAT.metal,.02);R(4.105,1.65,-1.65,.045,1.03,.77,'#b5bfbe',MAT.metal,.02);")
    rep("B(2.45,.78,-2.1,1.45,.11,2.1,wood,MAT.bark);for(const x of [1.86,3.03])for(const z of [-2.94,-1.24])B(x,.36,z,.095,.72,.095,char,MAT.metal);",
        "R(2.45,.78,-2.1,1.45,.11,2.1,'#a78563',MAT.bark,.047);for(const x of [1.86,3.03])for(const z of [-2.94,-1.24])g.tube([x,.035,z],[x,.73,z],.036,.052,C(char),MAT.metal,12);")
    rep("B(3.1,1.08,-3.48,1.36,.13,.72,'#e6e7e0',MAT.stone);",
        "R(3.1,1.08,-3.48,1.36,.13,.72,'#e6e7e0',MAT.stone,.04);g.ellipsoid(3.1,1.15,-3.46,.36,.11,.25,C('#e9eeea'),MAT.stone,24,12);g.ellipsoid(3.1,1.206,-3.46,.29,.045,.19,C('#a6b4b0'),MAT.glass,20,9);g.tube([3.1,1.16,-3.19],[3.1,1.42,-3.19],.027,.027,C(metal),MAT.metal,12);g.tube([3.1,1.42,-3.19],[3.1,1.42,-3.38],.027,.024,C(metal),MAT.metal,12);")
    before("    // Additional high-detail apartment furnishings, all on existing surfaces.",r"""
    // Drapery with real folds, rounded ceramics, soft furnishings and timber details.
    for(const x of [-5.18,-.65,1.82,5.23]){
      const width=.35,folds=14;
      for(let i=0;i<folds;i++){
        const xx=x-width/2+i*width/folds,xx2=x-width/2+(i+1)*width/folds;
        const z=6.11+.052*Math.sin(i*Math.PI*.58),z2=6.11+.052*Math.sin((i+1)*Math.PI*.58),col=C(i%3?'#c9c0ae':'#d3cab8');
        g.quad([xx,.22,z],[xx2,.22,z2],[xx2,3.06,z2],[xx,3.06,z],col,MAT.fabric);
        g.quad([xx2,.22,z2],[xx,.22,z],[xx,3.06,z],[xx2,3.06,z2],col,MAT.fabric);
      }
    }
    // Reading lamp and oval ceramic planter, actual geometry not sprites.
    g.tube([-4.77,.02,2.96],[-4.77,.08,2.96],.22,.22,C('#4e5453'),MAT.metal,20);
    g.tube([-4.77,.08,2.96],[-4.77,1.67,2.96],.026,.025,C('#a89b83'),MAT.metal,14);
    g.tube([-4.77,1.55,2.96],[-4.77,1.91,2.96],.27,.17,C('#ded0b1'),MAT.fabric,24);
    g.ellipsoid(-4.77,1.62,2.96,.10,.045,.10,C('#ffdfae'),MAT.light,12,6);
    // Framed fictional family portraits on the hallway console.
    for(const [x,shirt] of [[-4.40,'#819797'],[-3.95,'#d2ad88'],[-3.50,'#737d94']]){
      R(x,1.22,-6.10,.34,.43,.065,'#695744',MAT.bark,.023);
      B(x,1.22,-6.058,.27,.34,.012,'#e4d6bc');
      g.ellipsoid(x,1.26,-6.044,.072,.092,.012,C('#ac7958'),MAT.skin,12,7);
      g.ellipsoid(x,1.316,-6.042,.075,.039,.012,C('#332b28'),MAT.hair,12,6);
      g.ellipsoid(x,1.143,-6.04,.11,.083,.013,C(shirt),MAT.fabric,12,7);
    }
    // Rounded ceramic bowl, coffee cups and oven controls.
    g.tube([2.45,.835,-2.1],[2.45,.94,-2.1],.12,.24,C('#ebe1cc'),MAT.stone,24);
    for(const x of [2.1,2.8]){g.tube([x,.84,-1.78],[x,1.005,-1.78],.071,.079,C('#d5e3de'),MAT.stone,18);
      for(let i=0;i<9;i++){const a=i*Math.PI/8,b=(i+1)*Math.PI/8;g.tube([x+.075+Math.sin(a)*.05,.93+Math.cos(a)*.06,-1.78],[x+.075+Math.sin(b)*.05,.93+Math.cos(b)*.06,-1.78],.011,.011,C('#d5e3de'),MAT.stone,6);}}
    for(let k=0;k<4;k++)g.tube([3.94,.86,-.78+k*.19],[3.90,.86,-.78+k*.19],.038,.038,C('#b8c1bf'),MAT.metal,14);
    R(-3.13,.88,5.28,.32,.15,.27,'#b1a38e',MAT.fabric,.055);
    """)
    # UV material sampling in the software depth renderer. Reconstruct world
    # coordinates per pixel from perspective-correct camera-space positions.
    rep("function raster(A,B,C,col){","function raster(A,B,C,col,mat,normal){")
    rep("const rr=col[0],gg=col[1],bb=col[2];for(let y=ya;y<=yb;y++){",
        "const rr=col[0],gg=col[1],bb=col[2],textured=mat===MAT.bark||mat===MAT.fabric||mat===MAT.stone||mat===MAT.metal;for(let y=ya;y<=yb;y++){")
    rep("px[p]=rr;px[p+1]=gg;px[p+2]=bb;}}",
        r"""let shade=1;if(textured){
          const ux=(x+.5-w/2)/fov/iz,uy=(h/2-y-.5)/fov/iz,depth=1/iz;
          const wx=cam.x+ux*R[0]+uy*U[0]+depth*F[0],wy=cam.y+ux*R[1]+uy*U[1]+depth*F[1],wz=cam.z+ux*R[2]+uy*U[2]+depth*F[2];
          const grain=(Math.imul(Math.floor(wx*230),73856093)^Math.imul(Math.floor(wz*230+wy*190),19349663))>>>0;
          const n=((grain>>>7)&255)/255-.5;
          if(mat===MAT.bark){const v=Math.sin(wx*96+Math.sin(wz*4+wy*2)*1.8+Math.sin(wz*13)*.42);shade=1+.068*v+.045*n;}
          else if(mat===MAT.fabric){shade=1+.034*Math.sin(wx*155+wy*147)*Math.sin(wz*159+wy*151)+n*.052;}
          else if(mat===MAT.stone){shade=1+.027*Math.sin(wx*11+wz*7+Math.sin(wx*6-wz*4)*1.4)+n*.038;}
          else shade=1+.026*Math.sin(wy*230+wz*125)+n*.02;
        }px[p]=rr*shade;px[p+1]=gg*shade;px[p+2]=bb*shade;}}""")
    rep("normal=rot(v[i+3],v[i+4],v[i+5]),mat=v[i+9];","normal=rot(...unit([(v[i+3]+v[i+15]+v[i+27])/3,(v[i+4]+v[i+16]+v[i+28])/3,(v[i+5]+v[i+17]+v[i+29])/3])),mat=v[i+9];")
    rep("raster(clipped[0],clipped[j],clipped[j+1],col);","raster(clipped[0],clipped[j],clipped[j+1],col,mat,normal);")
    # Additional optional light controls, retained across sessions.
    rep("if(insideShop)return {day:.96,fog:insideShop.type==='home'?",
        "if(insideShop)return {day:insideShop.type==='home'&&!homeLightsOn()?.58:.96,fog:insideShop.type==='home'?")
    rep("let lighting=.62+.22*key+.08*height+.15*window+.05*front;",
        "let lighting=(homeLightsOn()?.62:.34)+.22*key+.08*height+.15*window+.05*front;")
    rep("if(mat===MAT.light)lighting=1.28;","if(mat===MAT.light)lighting=homeLightsOn()?1.28:.61;")
    # Add family app, retain emergency contacts. Local game only.
    rep("['Contacts','☎','contacts','#f68c8d']","['Contacts','☎','contacts','#f68c8d'],['Family','♥','family','#e6adca']")
    rep("title.textContent='Contacts';line('All calls are fictional, inside the game. No real calls are made.');",
        "title.textContent='Contacts';line('All calls are fictional, inside the game. No real calls are made.');btn('Family · Mum, Dad, siblings and relatives',()=>pageTo('family'),'metroPrimary');")
    before("    }else if(page==='contacts'){",r"""
    }else if(page==='family'||page.startsWith('family:')||page.startsWith('familycall:')){
      renderFamilyPage(page,title,line,btn,pageTo,body);
    """.rstrip())
    # The previous branch insertion included its own closing brace, but the next
    # anchor already starts with one. Only keep the original leading brace there.
    rep("      renderFamilyPage(page,title,line,btn,pageTo,body);\n    }else if(page==='contacts'){",
        "      renderFamilyPage(page,title,line,btn,pageTo,body);\n    }else if(page==='contacts'){")
    rep("btn('Navigate to apartment',()=>setCityPin(s));",
        "btn('Navigate to apartment',()=>setCityPin(s));btn(homeLightsOn()?'Switch home lights off':'Switch home lights on',()=>{save.homeLights=!homeLightsOn();persistSave();renderPhone();});")
    # The new family page has a shared persistent conversation model.
    before("  // ---------------- INIT & MAIN LOOP ----------------",r"""
  const familyPeople=[
    {id:'mum',name:'Mum',initial:'M',color:'#a95a79',hello:'Hi love, how are you getting on?',home:'That is good to hear. Make yourself something nice to eat and relax.',city:'Have a lovely time, and take care getting home.',check:'I am doing well, thanks for asking! Have you eaten?',visit:'A family dinner sounds lovely. Let us catch up soon.'},
    {id:'dad',name:'Dad',initial:'D',color:'#537b8e',hello:'Hey, how is everything going in the city?',home:'Glad you are home. Put your feet up for a bit.',city:'Enjoy the drive. Remember to look after the car.',check:'All good here. Keep working hard and enjoy yourself.',visit:'Sounds good. We should have a proper catch-up.'},
    {id:'bro',name:'Brother',initial:'B',color:'#587f68',hello:'Yo! What have you been up to?',home:'Nice. Put something on the TV and chill.',city:'That sounds sick. Found any cool cars yet?',check:'Yeah I am good! Just chilling.',visit:'We should grab a burger sometime.'},
    {id:'sis',name:'Sister',initial:'S',color:'#9273aa',hello:'Hey! How is life in Horizon City?',home:'Your apartment sounds cosy. Enjoy it!',city:'Take some nice photos while you are out!',check:'I am great, thanks. Hope you are having a good day.',visit:'Yes, we should catch up over food!'},
    {id:'aunt',name:'Auntie',initial:'A',color:'#a87c55',hello:'Hello! Lovely to hear from you.',home:'I hope you have made yourself comfortable.',city:'Enjoy exploring and travel safely.',check:'I am keeping well, thank you.',visit:'We should all get together for dinner sometime.'},
    {id:'cousin',name:'Cousin',initial:'C',color:'#557e9a',hello:'Hey! Long time no chat.',home:'Nice place to relax after driving around.',city:'Let me know what you discover around town.',check:'All good on my end!',visit:'Sounds fun, maybe a city trip sometime.'}
  ];
  let familyCall=null,familyCallToken=0;
  function homeLightsOn(){return save.homeLights!==false;}
  function familyStore(){if(!save.family||typeof save.family!=='object'||Array.isArray(save.family))save.family={};return save.family;}
  function familyRecord(id){const store=familyStore();if(!store[id]||typeof store[id]!=='object')store[id]={messages:[],calls:0,bond:50};const r=store[id];if(!Array.isArray(r.messages))r.messages=[];r.calls=Math.max(0,Number(r.calls)||0);r.bond=clamp(Number.isFinite(r.bond)?r.bond:50,0,100);return r;}
  function familyPerson(id){return familyPeople.find(p=>p.id===id);}
  function familyWrite(id,from,text){const r=familyRecord(id);r.messages.push({from,text:String(text).slice(0,240),at:document.getElementById('clockLabel')?.textContent||'12:00'});r.messages=r.messages.slice(-32);persistSave();}
  function familyConnect(id,token){if(token!==familyCallToken||familyCall?.id!==id)return false;const p=familyPerson(id),r=familyRecord(id);if(!p)return false;familyCall.state='connected';familyCall.started=Date.now();r.calls++;r.bond=Math.min(100,r.bond+1);familyWrite(id,p.name,p.hello);if(phoneOpen&&phonePage==='familycall:'+id)renderPhone();return true;}
  function familyStartCall(id){const p=familyPerson(id);if(!p)return false;const token=++familyCallToken;familyCall={id,state:'ringing',started:0};phonePage='familycall:'+id;renderPhone();setTimeout(()=>familyConnect(id,token),1100);return true;}
  function familyEndCall(){const id=familyCall?.id;familyCallToken++;familyCall=null;if(id){phonePage='family:'+id;renderPhone();}}
  function familyReply(id,kind,text){const p=familyPerson(id);if(!p)return false;
    const choices={home:'I am home now.',city:'I am exploring the city.',check:'How are you doing?',visit:'We should meet for dinner sometime.'};
    const sent=String(text||choices[kind]||'Hi!').trim().slice(0,160);if(!sent)return false;
    let reply=p[kind];if(!reply){if(/\b(home|apartment)\b/i.test(sent))reply=p.home;else if(/\b(car|city|drive|taxi|town)\b/i.test(sent))reply=p.city;else if(/\b(dinner|meet|visit|food)\b/i.test(sent))reply=p.visit;else if(/\b(how|well|okay)\b/i.test(sent))reply=p.check;else reply='Thanks for your message! It is nice hearing from you. '+p.check;}
    familyWrite(id,'You',sent);familyWrite(id,p.name,reply);const r=familyRecord(id);r.bond=Math.min(100,r.bond+2);persistSave();lifeMessage(p.name,reply);return true;
  }
  function renderFamilyPage(page,title,line,btn,pageTo,body){
    if(page==='family'){title.textContent='Family';line('Your in-game family','metroPhoneHero');line('Call or text fictional relatives. Conversations stay in your saved game.');
      for(const p of familyPeople){const r=familyRecord(p.id);const row=document.createElement('button');row.className='metroAppButton';row.style.cssText='display:flex;align-items:center;gap:10px;text-align:left';const avatar=document.createElement('span');avatar.textContent=p.initial;avatar.style.cssText='display:grid;place-items:center;border-radius:50%;background:'+p.color+';width:36px;height:36px;flex:none;color:white;font-weight:800';const label=document.createElement('span');label.textContent=p.name+(r.messages.length?' · '+r.messages[r.messages.length-1].text.slice(0,32):' · Available');row.append(avatar,label);row.onclick=()=>pageTo('family:'+p.id);body.append(row);}return;}
    const isCall=page.startsWith('familycall:'),id=page.split(':')[1],p=familyPerson(id);if(!p){pageTo('family');return;}const r=familyRecord(id);title.textContent=p.name;
    const avatar=line(p.initial,'metroPhoneHero');avatar.style.cssText='background:'+p.color+';width:58px;height:58px;border-radius:50%;display:grid;place-items:center;color:white;margin:4px auto;font-size:26px';
    if(isCall&&familyCall?.id===id){line(familyCall.state==='ringing'?'Calling '+p.name+'…':'Connected · simulated call','metroPhoneHero');btn('End call',familyEndCall);if(familyCall.state==='ringing')return;}
    else{line('Family contact · '+r.calls+' calls','metroPhoneHero');btn('Call '+p.name,()=>familyStartCall(id),'metroPrimary');}
    line('Relationship '+Math.round(r.bond)+'%');const transcript=document.createElement('div');transcript.style.cssText='display:flex;flex-direction:column;gap:6px;max-height:220px;overflow:auto;padding:4px 2px';
    if(!r.messages.length)line('Start a conversation below.');
    for(const m of r.messages.slice(-12)){const b=document.createElement('div');b.style.cssText='border-radius:13px;padding:8px 10px;font-size:12px;line-height:1.35;max-width:86%;white-space:pre-wrap;overflow-wrap:anywhere;align-self:'+(m.from==='You'?'flex-end;background:#256b79;color:#fff':'flex-start;background:#34404c;color:#eef5f5');b.textContent=m.from+' · '+m.at+'\n'+m.text;transcript.append(b);}body.append(transcript);transcript.scrollTop=transcript.scrollHeight;
    for(const [k,label] of [['home','I am home now'],['city','Tell them about the city'],['check','Ask how they are'],['visit','Suggest family dinner']])btn(label,()=>{familyReply(id,k);renderPhone();});
    const compose=document.createElement('input');compose.type='text';compose.maxLength=160;compose.placeholder='Write a game message…';compose.className='metroSelect';compose.style.cssText='width:100%;font-size:16px';compose.addEventListener('keydown',e=>{e.stopPropagation();if(e.key==='Enter'&&familyReply(id,'custom',compose.value)){e.preventDefault();renderPhone();}});compose.addEventListener('keyup',e=>e.stopPropagation());body.append(compose);btn('Send message',()=>{if(familyReply(id,'custom',compose.value))renderPhone();},'metroPrimary');
    if(r.messages.some(m=>m.from===p.name)&&'speechSynthesis' in window)btn('Read last reply aloud',()=>{const m=[...r.messages].reverse().find(m=>m.from===p.name);try{speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(m.text);u.lang='en-GB';speechSynthesis.speak(u);}catch(e){phoneNotice('Voice not available on this device.');}});
    btn('All family contacts',()=>{familyCallToken++;familyCall=null;pageTo('family');});
  }
  """)
    rep("function closePhone(){phoneOpen=false;","function closePhone(){familyCallToken++;familyCall=null;phoneOpen=false;")
    # Do not change gameplay save keys; bump offline cache.
    s=s.replace("Metro Horizons | Horizon Drive","Home & Family | Horizon Drive",1)
    return s

for rel in paths:
    f=root/rel
    s=upgrade(f.read_text(encoding="utf-8"))
    for js in re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>',s,flags=re.S|re.I):
        if js.strip():
            with tempfile.NamedTemporaryFile(suffix=".js",mode="w",encoding="utf-8") as t:
                t.write(js);t.flush();subprocess.run(["node","--check",t.name],check=True)
    f.write_text(s,encoding="utf-8")
    print("Home & Family syntax check passed:",rel)
sw=root/"web/sw.js"
if sw.exists():sw.write_text(re.sub(r"horizon-drive-mobile-v\d+","horizon-drive-mobile-v3",sw.read_text(),count=1))
