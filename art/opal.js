/* The palace of the setup guide. It draws into #opal: data-at = the step that is going on (0 to 5), data-title, data-sub. Sends and stores nothing. */
(function(){
var el=document.getElementById("opal"); if(!el) return;
var at=+el.dataset.at||0, title=el.dataset.title||"", sub=el.dataset.sub||"", key=el.dataset.scene==="key", feast=at===5||el.dataset.feast==="1", big=at===0||feast;
var still=document.documentElement.hasAttribute("data-reduce-motion")||matchMedia("(prefers-reduced-motion: reduce)").matches;
var seed=11; function rnd(){ seed=(seed*16807)%2147483647; return seed/2147483647; }
function esc(t){ var d=document.createElement("i"); d.textContent=t; return d.innerHTML; }

/* ---- a stonemason's kit. Light comes from the upper left */
function R(x,y,w,h,f,o){ return '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+(f||"url(#stone)")+'"'+(o!=null?' opacity="'+o+'"':"")+'/>'; }
function P(d,f,o){ return '<path d="'+d+'" fill="'+f+'"'+(o!=null?' opacity="'+o+'"':"")+'/>'; }
function L(d,c,w,o,dash){ return '<path d="'+d+'" fill="none" stroke="'+c+'" stroke-width="'+w+'"'+(o!=null?' opacity="'+o+'"':"")+(dash?' stroke-dasharray="'+dash+'"':"")+'/>'; }
function f1(n){ return +n.toFixed(1); }
function arch(x,y,w,h){ return "M"+f1(x)+" "+f1(y+h)+"V"+f1(y+w/2)+"a"+w/2+" "+w/2+" 0 0 1 "+w+" 0V"+f1(y+h)+"Z"; }
function wall(x,y,w,h){ return R(x,y,w,h)+R(x,y,w,h,"url(#turn)"); }
function course(x,y,w){ return R(x,y+1.6,w,2.4,"url(#under)",.7)+R(x-.7,y,w+1.4,1.6,"url(#lip)"); }
function ball(c,y,r){ return L("M"+c+" "+y+"v-5","#eef2f5",1)+'<circle cx="'+c+'" cy="'+(y-6)+'" r="'+(r||1.5)+'" fill="#fff"/>'; }
/* a row of small round arches that carries a parapet or an eave */
function corbels(x,y,w,s){ s=s||3.6; var n=Math.round(w/s),k,d=""; s=w/n; for(k=0;k<n;k++) d+=arch(x+k*s+s*.2,y,+(s*.6).toFixed(2),3.4); return P(d,"#4d5a67",.5); }
function eave(x,y,w,o){ return R(x,y+2,w,8,"url(#under)")+corbels(x,y+2.4,w)+R(x-o,y,w+2*o,2.2,"url(#lip)"); }
function battlement(x,y,w,round){ var f=round?"url(#cyl)":"url(#lip)"; return R(x,y+3.4,w,3.4,f)+L("M"+x+" "+(y+2)+"H"+(x+w),"#eef2f5",4,1,(w/(2*Math.round(w/6)-1)).toFixed(2)); }
/* a round tower: c = its middle, r = half its width; then the heights of foot, corbels, gallery, eave and tip */
function tower(c,r,foot,corb,gal,ev,tip,holes){ var q=r+3.4,e=q+1.6,o=R(c-r,corb,2*r,foot-corb,"url(#cyl)");
  o+=P("M"+(c-r)+" "+(foot-8)+"L"+(c-r-1.6)+" "+foot+"H"+(c+r+1.6)+"L"+(c+r)+" "+(foot-8)+"Z","url(#cyl)");
  o+=R(c-r,corb,2*r,9,"url(#under)")+P("M"+(c-r)+" "+(corb+1)+"L"+(c-q)+" "+gal+"H"+(c+q)+"L"+(c+r)+" "+(corb+1)+"Z","url(#cyl)")+corbels(c-q+.6,gal-.2,2*q-1.2,3.4)+R(c-q,ev,2*q,gal-ev,"url(#cyl)")+R(c-q-.6,gal-1.4,2*q+1.2,1.6,"url(#lip)");
  if(holes) o+=P(holes,"url(#deep)",.9);
  return o+R(c-q,ev,2*q,5,"url(#under)")+cone(c,e,ev,tip); }
function cone(c,e,ev,tip){ var h=ev-tip,d="M"+f1(c-e)+" "+ev+"Q"+f1(c-e*.5)+" "+f1(ev-h*.42)+" "+c+" "+tip+"Q"+f1(c+e*.5)+" "+f1(ev-h*.42)+" "+f1(c+e)+" "+ev+"Q"+c+" "+(ev-1.6)+" "+f1(c-e)+" "+ev+"Z",l="",k,w;
  for(k=.14;k<.8;k+=.15){ w=e*(1-k)*(1-k*.16); l+="M"+f1(c-w)+" "+f1(ev-h*k)+"q"+f1(w)+" -1.4 "+f1(2*w)+" 0"; }
  return P(d,"url(#spire)")+P(d,"url(#opal1)",.13)+L(l,"#fff",.35,.22)+L("M"+f1(c-e)+" "+(ev+.4)+"Q"+c+" "+(ev-1.2)+" "+f1(c+e)+" "+(ev+.4),"#f6f8fa",1.3)+ball(c,tip+1.5,e>12?1.6:1.2); }
/* a small turret that grows out of a wall */
function turret(c,r,low,gal,ev,tip){ return P("M"+(c-r)+" "+gal+"Q"+(c-r*.7)+" "+f1((low+gal)/2)+" "+c+" "+low+"Q"+(c+r*.7)+" "+f1((low+gal)/2)+" "+(c+r)+" "+gal+"Z","url(#cyl)")+R(c-r,ev,2*r,gal-ev,"url(#cyl)")+R(c-r-.6,gal-.8,2*r+1.2,1.4,"url(#lip)")+R(c-r,ev,2*r,4,"url(#under)")+cone(c,r+2,ev,tip); }
function slate(x,w,ridge,ev){ var l="",k; for(k=ridge+7;k<ev-2;k+=7) l+="M"+x+" "+k+"h"+w; return R(x,ridge,w,ev-ridge,"url(#slate)")+R(x,ridge,w,ev-ridge,"url(#opal1)",.1)+L(l,"#fff",.35,.18)+R(x,ridge-1.4,w,1.8,"url(#lip)"); }

/* ---- the stone at its heart */
function gem(x,y,r){ function p(a,c){return (x+a*r).toFixed(2)+" "+(y+c*r).toFixed(2);}
  return '<g><path d="M'+p(0,-1.15)+'L'+p(.8,-.45)+'L'+p(.8,.35)+'L'+p(0,1.2)+'L'+p(-.8,.35)+'L'+p(-.8,-.45)+'Z" fill="url(#opal1)"/><path d="M'+p(0,-1.15)+'L'+p(.8,-.45)+'L'+p(0,-.1)+'Z" fill="#fff" opacity=".6"/><path d="M'+p(0,-1.15)+'L'+p(-.8,-.45)+'L'+p(0,-.1)+'Z" fill="#8ff0dd" opacity=".55"/>'
  +'<path d="M'+p(.8,-.45)+'L'+p(.8,.35)+'L'+p(0,-.1)+'Z" fill="#ffb3dc" opacity=".6"/><path d="M'+p(-.8,-.45)+'L'+p(-.8,.35)+'L'+p(0,-.1)+'Z" fill="#7db8ff" opacity=".55"/><path d="M'+p(.8,.35)+'L'+p(0,1.2)+'L'+p(0,-.1)+'Z" fill="#b79bff" opacity=".6"/><path d="M'+p(-.8,.35)+'L'+p(0,1.2)+'L'+p(0,-.1)+'Z" fill="#6fe0d0" opacity=".45"/>'
  +'<path d="M'+p(0,-1.15)+'L'+p(.8,-.45)+'L'+p(.8,.35)+'L'+p(0,1.2)+'L'+p(-.8,.35)+'L'+p(-.8,-.45)+'Z" fill="none" stroke="#fff" stroke-width="'+(r*.035+.25).toFixed(2)+'" opacity=".85"/></g>'; }
/* ---- the rock it stands on: facets like the stone at its heart. a = its upper edge from left to right */
function rock(a,n){ var s=seed,o="",k,m,p,q; seed=n;
  function t(v,l){ l=Math.max(0,Math.min(1,l+(rnd()-.5)*.16)); var u="rgb("+[0,1,2].map(function(j){return Math.round([104,118,133][j]+[92,88,84][j]*l);})+")"; o+='<path d="M'+v.map(function(z){return f1(z[0])+" "+f1(z[1]);}).join("L")+'Z" fill="'+u+'" stroke="'+u+'" stroke-width=".5"/>'; }
  for(k=0;k<a.length-1;k++){ p=a[k]; q=a[k+1]; m=[p[0]+(q[0]-p[0])*(.35+rnd()*.3),232]; if(q[1]<p[1]){ t([p,q,m],.92); t([p,m,[p[0],232]],.62); t([q,[q[0],232],m],.4); } else { t([p,q,m],.24); t([p,m,[p[0],232]],.5); t([q,[q[0],232],m],.08); } }
  seed=s; return o+P(edge(a)+"V232H"+a[0][0]+"Z","url(#mist)")+L(edge(a),"#fff",.6,.75); }
function edge(a){ return a.map(function(v,k){return (k?"L":"M")+v[0]+" "+v[1];}).join(""); }
var RL=[[198,232],[214,220],[238,210],[257,218],[286,212],[314,218]], RR=[[366,218],[387,209],[409,218],[440,208],[464,221],[482,232]],
    WL=[[76,232],[90,224],[112,211],[131,218],[154,206],[190,217],[215,212],[238,210]], WR=[[440,208],[470,213],[489,218],[525,205],[549,217],[572,211],[592,223],[608,232]];
if(at>4){ RL=RL.slice(2); RR=RR.slice(0,4); }

/* ---- the windows: [middle, top, width of a light, height, lights side by side] */
var HW=[[312,141,4.6,17,2],[340,138,4.6,20,2],[368,141,4.6,17,2],[340,100,4,16,3],[306,184,4.4,14,1],[374,184,4.4,14,1],[278.5,142,4.2,15,2],[401.5,142,4.2,15,2],[278.5,183,4,12,1],[401.5,183,4,12,1],[249,182,4,11,1],[254,146,4,11,1],[249.5,114,4,11,1],[433,182,4,11,1],[427.5,142,4,11,1],[432,104,4,11,1],[278.5,106,3.6,7.5,1,1],[401.5,106,3.6,7.5,1,1]],
    WW=[[185,169,4,12,2],[203,169,4,12,2],[221,169,4,12,2],[185,194,3.8,9,1],[203,194,3.8,9,1],[221,194,3.8,9,1],[194,142,3.4,7,1,1],[214,142,3.4,7,1,1],[149,184,4,11,1],[154,152,4,11,1],[459,162,4,13,2],[476,162,4,13,2],[493,162,4,13,2],[459,191,3.8,10,1],[476,191,3.8,10,1],[493,191,3.8,10,1],[467,132,3.4,7,1,1],[485,132,3.4,7,1,1],[522,176,4.2,13,2],[522,138,4.2,14,2],[522,88,3.6,8,1]];
function lights(w){ var s=w[2]+1.5,x=w[0]-(w[4]*s-1.5)/2,a=[],k,m; for(k=0;k<w[4];k++){ m=w[4]===3&&k===1?3:0; a.push([x+k*s,w[1]-m,w[2],w[3]+m]); } return a; }
function frame(w){ var a=lights(w),x=a[0][0],W=w[4]*(w[2]+1.5)-1.5,y=w[1]+w[3],d=a.map(function(l){return arch(l[0]-1.3,l[1]-1.3,l[2]+2.6,l[3]+1.3);}).join(""),o="";
  if(w[5]) o=P("M"+f1(x-3)+" "+(y+2.4)+"V"+(w[1]-.5)+"L"+w[0]+" "+(w[1]-6)+"L"+f1(x+W+3)+" "+(w[1]-.5)+"V"+(y+2.4)+"Z","#e9eef2")+L("M"+f1(x-4)+" "+w[1]+"L"+w[0]+" "+(w[1]-6.4)+"L"+f1(x+W+4)+" "+w[1],"#5d6b79",1.3);
  if(w[4]===2) o+=L("M"+f1(x-2)+" "+f1(w[1]+W/2-1)+"a"+f1(W/2+2)+" "+f1(W/2+2.4)+" 0 0 1 "+f1(W+4)+" 0","#a3b0bc",.6,.9);
  return o+P(d,"#f7f9fa")+(w[5]?"":R(f1(x-2.4),y,f1(W+4.8),1.4,"url(#lip)")+R(f1(x-1.8),y+1.4,f1(W+3.6),1.6,"url(#under)",.6)); }
function pane(w,lit){ return lights(w).map(function(l){ return P(arch(l[0],l[1],l[2],l[3]),lit?"url(#lamp)":"url(#glass)")+L("M"+f1(l[0])+" "+f1(l[1]+l[3]*.52)+"h"+l[2],lit?"#fffdf6":"#dfe6ec",.45,.8); }).join(""); }
function frames(a){ return a.map(frame).join(""); }
function panes(a,lit,anim){ return a.map(function(w,i){ return '<g'+(anim?' class="on" style="animation-delay:'+(.6+i*.09).toFixed(2)+'s"':"")+'>'+pane(w,lit)+'</g>'; }).join(""); }
function pick(a,x,y){ return a.filter(function(w){ return w[0]>=x&&w[0]<=y; }); }

/* ---- the parts: the plan (outlines and stars), and what is built from it */
var step=0;
function b(s){ return '<g class="b" style="animation-delay:'+(.2+.16*step++).toFixed(2)+'s">'+s+'</g>'; }
function tline(c,r,foot,corb,gal,ev,tip){ var q=r+3.4,e=q+1.6; return "M"+(c-r)+" "+foot+"V"+corb+"L"+(c-q)+" "+gal+"V"+ev+"H"+(c-e)+"Q"+f1(c-e*.5)+" "+f1(ev-(ev-tip)*.42)+" "+c+" "+tip+"Q"+f1(c+e*.5)+" "+f1(ev-(ev-tip)*.42)+" "+(c+e)+" "+ev+"H"+(c+q)+"V"+gal+"L"+(c+r)+" "+corb+"V"+foot+"Z"; }
function gable(){ return "M292 216V128L340 56L388 128V216Z"; }
var sil=["M198 232L238 211H440L482 232Z",
  "M250 216V84H430V216Z"+tline(252,12.5,216,98,91,78,25)+tline(430,13.5,216,82,75,62,9)+gable()+"M283 128L292 84L301 128ZM379 128L388 84L397 128Z","",
  "M78 232L116 213H240V232ZM440 232V212H574L606 232ZM166 216V132H242V216ZM440 216V122H508V216ZM506 216V112H502V98H512V84H508L522 48L536 84H532V98H542V112H538V216ZM106 216V190H140V216ZM538 216V188H573V216Z"+tline(152,13,216,136,129,117,68)];
var parts=[
 {plan:edge(RL)+"H366"+edge(RR).replace("M","L")+"M340 180.8L352 191.3V203.3L340 216L328 203.3V191.3Z",stars:RL.concat(RR,[[340,180.8],[352,191.3],[328,191.3],[340,216]]),
  build:function(){ var o="",k; for(k=0;k<5;k++) o+=R(316-k*2.6,216+k*3.2,48+k*5.2,3.4,"#cfd7de")+R(316-k*2.6,216+k*3.2,48+k*5.2,1.1,"#fff"); return b(o)+b(rock(RL,31)+rock(RR,57)); }},
 {plan:tline(252,12.5,216,98,91,78,25)+tline(430,13.5,216,82,75,62,9)+"M292 216V150M388 216V150M301 114.5L340 56L379 114.5M264.5 84H321.3M358.7 84H416.5M264.5 128H285M395 128H416.5M299 128H381M292 168H388"+[292,388].map(function(c){return "M"+(c-7)+" 138V114H"+(c-9)+"L"+c+" 84L"+(c+9)+" 114H"+(c+7)+"V138L"+c+" 150Z";}).join("")+"M325 216V186A15 15 0 0 1 355 186V216",stars:[[252,25],[233.5,78],[270.5,78],[430,9],[410.5,62],[449.5,62],[340,56],[292,84],[388,84],[292,150],[388,150],[325,216],[355,216],[340,171]],
  build:function(){
    /* the long house behind, with its steep roof */
    var o=b(wall(252,126,178,90)+slate(256,170,84,128)+eave(256,126,170,0)+course(256,170,170)+frames(pick(HW,270,290))+frames(pick(HW,395,410)));
    /* two towers, one a little taller */
    [[252,12.5,216,98,91,78,25],[430,13.5,216,82,75,62,9]].forEach(function(t){ var c=t[0],d=[-9.6,-3.2,3.2,9.6].map(function(k){return arch(c+k-1.9,t[5]+3.4,3.8,7.6);}).join("");
      o+=b((c>300?R(c+13,150,6,66,"url(#cast)"):R(c+12,128,7,88,"url(#cast)"))+tower.apply(null,t.concat(d))+[132,170].map(function(y){return course(c-t[1],y,2*t[1]);}).join("")+frames(HW.filter(function(w){return Math.abs(w[0]-c)<6;}))); });
    o+=b(turret(446,5,128,116,98,70)+P(arch(444.4,102,3.2,8),"url(#deep)",.9));
    /* the gable with the portal */
    o+=b(R(388,132,8,84,"url(#cast)")+P(gable(),"url(#stone)")+P(gable(),"url(#turn)")+L("M296 125.6L340 59.6L384 125.6","#3d4a57",3,.16)+L("M288.6 131L340 54L391.4 131","#5d6b79",2.2)+L("M288.6 130L340 53L391.4 130","#f8fafb",1.9)+ball(340,54,1.7)
      +'<circle cx="340" cy="84.5" r="6.4" fill="#f5f8fa" stroke="#9eabb6" stroke-width=".5"/><circle cx="340" cy="84.5" r="4.4" fill="url(#opal1)"/>'+course(292,124,96)+corbels(301,126,78)+course(292,168,96)+frames(pick(HW,300,380)));
    o+=b(turret(292,7,150,138,114,84)+turret(388,7,150,138,114,84)+P(arch(290.4,120,3.2,9)+arch(386.4,120,3.2,9),"url(#deep)",.9));
    return o+b(P(arch(318,164,44,52),"url(#lip)")+L(arch(318,164,44,52),"#9eabb6",.5,.8)+P(arch(320.4,166.4,39.2,49.6),"#b4c0ca")+P(arch(321.6,167.6,36.8,48.4),"url(#lip)")+P(arch(323.6,169.6,32.8,46.4),"#a5b2be")+P(arch(324.6,170.6,30.8,45.4),"url(#deep)")); }},
 {plan:"",stars:[],build:function(){return "";}},
 {plan:edge(WL)+edge(WR)+"M165 132H239.5M165 158H239.5M443.5 122H506M443.5 150H506M139 190H106V212M538 188H573V211M506 214V112H502V98H512V84H508L522 48L536 84H532V98H542V112H538V206"+tline(152,13,206,136,129,117,68),stars:WL.slice(0,7).concat(WR.slice(1),[[152,68],[133,117],[171,117],[106,190],[140,190],[522,48],[508,84],[536,84],[502,98],[542,98],[573,188],[506,122]]),
  build:function(){
    var o=b(wall(166,158,76,58)+slate(166,76,132,158)+eave(166,157,76,0)+course(166,187,76)+frames(pick(WW,180,225)))+b(wall(440,150,68,66)+slate(440,68,122,150)+eave(440,149,68,0)+course(440,183,68)+frames(pick(WW,455,498)));
    /* the round tower on the left, the square one on the right, and the outer walls */
    o+=b(R(116,196,26,20)+R(116,196,26,20,"url(#turn)")+battlement(118,190,24)+corbels(118,197,22)+R(105,196,19,20,"url(#cyl)")+battlement(104,189,21,1)+corbels(105,196,19))+b(tower(152,13,216,136,129,117,68,[-10,-3.4,3.4,10].map(function(k){return arch(152+k-1.9,120.4,3.8,6.8);}).join(""))+course(139,176,26)+R(165,160,6,56,"url(#cast)")+frames(pick(WW,146,158)));
    o+=b(R(538,194,28,22)+R(538,194,28,22,"url(#turn)")+battlement(538,188,24)+corbels(538,195,22)+R(557,194,19,22,"url(#cyl)")+battlement(556,187,21,1)+corbels(557,194,19));
    o+=b(R(512,84,20,16)+R(512,84,20,16,"url(#turn)")+P("M507.4 84L522 47L536.6 84Z","url(#slate)")+P("M522 47L526 84H536.6Z","#2b3641",.32)+P("M507.4 84L522 47L536.6 84Z","url(#opal1)",.12)+R(507.4,83.2,29.2,1.8,"url(#lip)")+R(512,85,20,3,"url(#under)")+ball(522,48.5,1.5)
      +wall(506,110,32,106)+P("M506 116L502.6 110H541.4L538 116Z","#dfe5ea")+R(502.6,103,38.8,7)+R(502.6,103,38.8,7,"url(#turn)")+corbels(503,109.4,38,3.8)+battlement(502.6,97.6,38.8)+course(506,166,32)+course(506,130,32)+R(538,190,6,26,"url(#cast)")+frames(pick(WW,515,530)));
    return o+b(rock(WL,83)+rock(WR,29)); }}];
function state(i){ var n=i+1; return at===0?"plan":n<at?(n===at-1?"new":"done"):n===at?"now":"plan"; }
function star(x,y,r){ return '<path d="M'+x+' '+(y-r)+'L'+(x+r*.18)+' '+(y-r*.18)+'L'+(x+r)+' '+y+'L'+(x+r*.18)+' '+(y+r*.18)+'L'+x+' '+(y+r)+'L'+(x-r*.18)+' '+(y+r*.18)+'L'+(x-r)+' '+y+'L'+(x-r*.18)+' '+(y-r*.18)+'Z"/>'; }
function part(i){ var p=parts[i],s=state(i); if(!p.plan) return "";
  if(s==="done"||s==="new"){ step=0; return '<g'+(s==="new"?' class="new"':"")+'>'+p.build()+'</g>'; }
  return '<g class="'+s+'"><path pathLength="1" d="'+p.plan+'"/>'+(s==="now"?'<path class="run" d="'+p.plan+'"/>':"")+'<g class="pts">'+p.stars.map(function(c,k){return '<g style="animation-delay:'+(k*.09).toFixed(2)+'s">'+star(c[0],c[1],s==="now"||!at?4.8:3)+'</g>';}).join("")+'</g></g>'; }

/* ---- the picture */
var top=title&&!key?-98:-20, H=key?236:(at===5?286:330)-top, i, dust="";
for(i=0;i<34;i++) dust+='<circle cx="'+(rnd()*680).toFixed(1)+'" cy="'+(top+rnd()*200).toFixed(1)+'" r="'+(.4+rnd()*.7).toFixed(2)+'" style="animation-delay:'+(rnd()*-7).toFixed(1)+'s"/>';
function lg(id,x2,y2,st){ return '<linearGradient id="'+id+'" x1="0" y1="0" x2="'+x2+'" y2="'+y2+'">'+st.map(function(s){return '<stop offset="'+s[0]+'" stop-color="'+s[1]+'"'+(s[2]!=null?' stop-opacity="'+s[2]+'"':"")+'/>';}).join("")+'</linearGradient>'; }
var defs='<defs>'+lg("stone",0,1,[[0,"#f4f7f9"],[1,"#d5dce3"]])+lg("turn",1,0,[[0,"#ffffff",.55],[.3,"#ffffff",0],[.72,"#8f9dab",.05],[1,"#7d8b99",.34]])+lg("turn2",1,0,[[0,"#ffffff",.2],[.4,"#ffffff",0],[1,"#1f2932",.3]])+lg("lip",0,1,[[0,"#ffffff"],[1,"#cdd6dd"]])+lg("under",0,1,[[0,"#3d4a57",.42],[1,"#3d4a57",0]])
 +lg("cyl",1,0,[[0,"#d3dbe2"],[.27,"#fbfcfd"],[.6,"#dfe5ea"],[1,"#98a6b3"]])+lg("spire",1,0,[[0,"#93a2b2"],[.3,"#aebbc8"],[.56,"#6d7d8e"],[1,"#3f4d5c"]])+lg("slate",0,1,[[0,"#8593a0"],[1,"#55626f"]])+lg("deep",0,1,[[0,"#2f3a45"],[1,"#58656f"]])+lg("tymp",1,1,[[0,"#e3f1f0"],[.5,"#dbe3f2"],[1,"#eee1ec"]])
 +lg("glass",.6,1,[[0,"#8fa3b4"],[.45,"#5d6d7c"],[1,"#7e8ba0"]])+lg("lamp",0,1,[[0,"#fff8e6"],[.6,"#fbe3b0"],[1,"#eec988"]])+lg("opal1",1,1,[[0,"#d9fbf3"],[.3,"#b7dcff"],[.6,"#d3c1ff"],[1,"#ffcfe6"]])+lg("band",1,0,[[0,"#fff",0],[.5,"#fff",.6],[1,"#fff",0]])+lg("mist",0,1,[[0,"#fff",0],[1,"#eef3f6",.5]])+lg("far",0,1,[[0,"#e8edf2",.34],[1,"#e8edf2",0]])+lg("cast",1,0,[[0,"#3d4a57",.34],[1,"#3d4a57",0]])+lg("fade",0,1,[[0,"#fff",.55],[1,"#fff",0]])
 +'<radialGradient id="halo"><stop offset="0" stop-color="#fff" stop-opacity=".75"/><stop offset=".4" stop-color="#e9e2ff" stop-opacity=".32"/><stop offset="1" stop-color="#e9e2ff" stop-opacity="0"/></radialGradient><radialGradient id="shade"><stop offset="0" stop-color="#2b3641" stop-opacity=".5"/><stop offset="1" stop-color="#2b3641" stop-opacity="0"/></radialGradient>'
 +'<clipPath id="body"><path d="'+sil[0]+(at>2?sil[1]:"")+(at>4?sil[3]:"")+'"/></clipPath><mask id="down"><rect y="232" width="680" height="54" fill="url(#fade)"/></mask></defs>';
var css='<style>.du circle{fill:#fff;opacity:.6;animation:tw 7s 6}@keyframes tw{50%{opacity:.12}}'
 +'.plan>path,.now>path{fill:none;stroke:#fff;stroke-width:.9;stroke-linejoin:round;stroke-dasharray:1;animation:draw 3s cubic-bezier(.4,0,.2,1) both}@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}'
 +'.plan>path{opacity:'+(at?.4:.85)+'}.plan .pts{opacity:'+(at?.6:1)+'}.now>path{stroke-width:1.2}.now>.run{stroke-width:2;stroke-dasharray:26 210;animation:run 5s linear 14;opacity:.9}@keyframes run{to{stroke-dashoffset:-236}}'
 +'.pts path{fill:#fff}.pts>g{animation:pop .9s both}@keyframes pop{from{opacity:0}}'
 +'.new .b{animation:up 1.2s cubic-bezier(.16,.8,.24,1) both}@keyframes up{from{opacity:0;transform:translateY(14px)}}.set{animation:up 1.4s cubic-bezier(.16,.8,.24,1) .6s both}.late{animation:on 1.2s 1.9s both}.on{animation:on 1.1s both}@keyframes on{from{opacity:0}}.beat{animation:beat 4.5s ease-in-out 20;transform-origin:340px 199px}@keyframes beat{50%{transform:scale(1.05)}}'
 +'.sweep{animation:sw 9s cubic-bezier(.45,0,.3,1) 3.4s 3 both}@keyframes sw{from{transform:translateX(-120px)}40%,to{transform:translateX(720px)}}.fl{animation:fl 7s ease-in-out 12 alternate}@keyframes fl{to{transform:translateY(-5px)}}'+(still?'.scene *{animation:none!important}.sweep{display:none}':'')+'</style>';
var svg;
if(key){
  svg='<svg viewBox="0 0 680 236" preserveAspectRatio="xMidYMid slice" role="img" aria-label="A platinum key with an opal in its bow">'+defs+css+'<g class="fl"><ellipse cx="345" cy="206" rx="135" ry="7" fill="url(#shade)"/><circle cx="258" cy="148" r="74" fill="url(#halo)"/>'
   +'<g fill="none"><circle cx="258" cy="148" r="31" stroke="#83909c" stroke-width="8"/><circle cx="258" cy="148" r="31" stroke="url(#stone)" stroke-width="6.4"/><circle cx="258" cy="148" r="28.6" stroke="#fff" stroke-width=".7"/><circle cx="258" cy="148" r="34" stroke="#fff" stroke-width=".7" opacity=".9"/></g>'
   +'<circle cx="258" cy="111" r="4.6" fill="url(#lip)" stroke="#83909c" stroke-width=".6"/><circle cx="221" cy="148" r="4.6" fill="url(#lip)" stroke="#83909c" stroke-width=".6"/><circle cx="258" cy="185" r="4.6" fill="url(#lip)" stroke="#83909c" stroke-width=".6"/>'
   +R(290,144.4,158,7.2,"url(#lip)")+L("M290 151.8H448","#83909c",.8)+R(294,141,5,14,"url(#lip)")+R(301.5,142.4,2.6,11.2,"url(#lip)")+R(306.5,141.6,4,12.8,"url(#lip)")+L("M294 155.2H299M301.5 153.8H304.1M306.5 154.6H310.5","#83909c",.7)+'<circle cx="449" cy="148" r="5" fill="url(#lip)" stroke="#83909c" stroke-width=".6"/>'
   +P("M414 151.6V177H421.5V169H426V177H432V165H436.5V151.6Z","url(#stone)")+L("M414 151.6V177H421.5V169H426V177H432V165H436.5V151.6","#83909c",.7)+gem(258,147.6,17)+'</g></svg>';
}else{
  var hall=at>2, wings=at>4, lit=at>3;
  var heart=at>1?'<g class="'+(at===2?"set":"")+'"><circle cx="340" cy="198" r="'+(hall?24:40)+'" fill="url(#halo)"/><g class="beat">'+(hall?gem(340,199,13):gem(340,193,19))+'</g></g>':"";
  var palace='<g id="palace">'+part(3)+(wings?panes(WW,true,true):"")+part(1)+(hall?'<g class="'+(at===3?"late":"")+'">'+panes(HW,false)+(lit?panes(HW,true,at===4):"")+'</g>':"")+part(0)+heart+'</g>';
  svg='<svg viewBox="0 '+top+' 680 '+H+'" preserveAspectRatio="xMidYMid slice" role="img" aria-label="A palace like a castle, on a rock, on brushed steel, '+["still a constellation","its heart is being set","its heart is set, the hall is being built","the hall stands, its lamps are still dark","its lamps are lit, the wings are being added","complete, with all its lamps lit"][at]+'">'+defs+css+'<g class="du">'+dust+'</g>'+P("M-10 232V176L34 138L58 158L104 96L128 124L150 108L214 178L262 150L330 206L392 158L436 184L520 112L546 136L580 88L622 142L650 122L690 160V232Z","url(#far)",.75)+P("M-10 232V204L48 170L84 190L140 150L210 206L300 226H380L470 200L548 160L598 192L640 168L690 196V232Z","url(#far)",.9)+'<ellipse cx="340" cy="140" rx="300" ry="130" fill="url(#halo)" opacity="'+(.16+at*.05).toFixed(2)+'"/>'
   +'<g mask="url(#down)"><use href="#palace" transform="matrix(1 0 0 -.55 0 359.6)" opacity=".7"/></g><path d="M0 232H680" stroke="#fff" stroke-width=".8" opacity=".5"/>'+(at>1?'<ellipse cx="340" cy="233" rx="'+(wings?256:146)+'" ry="6" fill="url(#shade)"/>':"")+palace
   +(at>1?'<g clip-path="url(#body)"><path class="sweep" d="M0 60H46L-14 240H-60Z" fill="url(#band)"/></g>':"")+'</svg>';
}
var names=[["The heart","your memory"],["The hall","your room"],["The lamps","your first chat"],["The wings","worker room, optional"]];
var marks='<div class="gems">'+names.map(function(n,i){var s=state(i),ok=s==="done"||s==="new";
  return '<div class="'+s+'"><svg viewBox="0 0 24 24" aria-hidden="true">'+(ok?gem(12,12,9)+'<path d="M12 1.65L19.2 7.95V15.15L12 22.8L4.8 15.15V7.95Z" fill="none" stroke="#5b6976" stroke-width=".9"/>':'<path d="M12 1.65L19.2 7.95V15.15L12 22.8L4.8 15.15V7.95Z" fill="'+(s==="now"?"#fff":"none")+'" stroke="#46525e" stroke-width="'+(s==="now"?1.4:1)+'" opacity="'+(s==="now"?1:.5)+'"/>')+'</svg><strong>'+n[0]+'</strong><span>'+n[1]+'</span>'+(ok?'<span class="sr">, done</span>':"")+'</div>';}).join("")+'</div>';

/* ---- the ground: brushed steel, an opal sheen and a slight aurora. Painted once, then only moved */
var line=key?100:(232-top)/H*100; function pc(f){ return (line*f).toFixed(1)+"%"; }
var steel="180deg,#3b444e 0,#65707c "+pc(.42)+",#939eaa "+pc(.84)+",#aeb8c1 "+line.toFixed(1)+"%"+(key?"":",#a9b3bd "+line.toFixed(1)+"%,#d3dadf "+(line+(100-line)*.4).toFixed(1)+"%,#eef1f4 100%");
/* In a tree of its own, because the chat resizes drawings that it can see. Narrow screens show the middle of the picture. */
var look='.scene{position:relative;font:13px/1.45 var(--font-sans,system-ui,sans-serif);border-radius:16px;overflow:hidden;background:linear-gradient('+steel+');isolation:isolate;margin-bottom:16px;aspect-ratio:680/'+H+'}.scene>svg,.scene>canvas{position:absolute;inset:0;width:100%;height:100%;display:block}canvas{pointer-events:none}'
 +'.sheen{position:absolute;inset:-12% -22%;background:linear-gradient(112deg,transparent 24%,rgba(201,243,234,.6) 38%,rgba(195,219,250,.6) 48%,rgba(220,207,248,.58) 58%,rgba(251,214,228,.58) 68%,transparent 82%);opacity:'+(.3+at*.05).toFixed(2)+';animation:sh 18s ease-in-out 12 alternate;will-change:transform}@keyframes sh{from{transform:translateX(-7%)}to{transform:translateX(9%)}}'
 +'.scene>.aurora{inset:0 -8%;width:116%;height:'+(key?70:60)+'%;filter:blur(5px);opacity:'+(.62+at*.05).toFixed(2)+';animation:au 21s ease-in-out 12 alternate;will-change:transform}@keyframes au{from{transform:translateX(-4%)}to{transform:translateX(4%) scaleY(1.08)}}'+(still?'.sheen,.aurora{animation:none!important}':'')
 +'.over{position:absolute;left:0;right:0;top:0;padding:20px 20px 0;text-align:center;color:#fff}.over b{display:block;font:400 26px/1.2 var(--font-voice,Georgia,serif);letter-spacing:.2px}.over.big b{font-size:34px}.over span{display:block;margin-top:6px;color:#f1f4f7}'
 +'.gems{position:absolute;left:0;right:0;bottom:0;display:flex;padding:0 14px 14px;text-align:center;color:#3f4b57}.gems div{flex:1;min-width:0;font-size:12px;line-height:1.35}.gems strong{display:block;font-weight:500;font-size:13px;color:#1b242c}.gems .plan strong{color:#3f4b57}.gems span{display:block}.gems svg{display:block;width:22px;height:22px;margin:0 auto 4px}'
 +'.gems .sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}@media(max-width:580px){.over b{font-size:22px}.over.big b{font-size:27px}.over span{font-size:12.5px;margin-top:3px}}@media(max-width:460px){.scene{aspect-ratio:'+(key?430:540)+'/'+H+'}.over{padding:13px 12px 0}.over b{font-size:18px}.over.big b{font-size:22px}.over span{font-size:12px}.gems{padding:0 4px 9px}.gems strong{font-size:11.5px}.gems span{display:none}.gems svg{width:16px;height:16px;margin-bottom:2px}}';
var root=el.attachShadow({mode:"open"}); root.innerHTML="<style>"+look+"</style><div class=scene><canvas class=metal></canvas><div class=sheen></div><canvas class=aurora width=460 height=150></canvas>"+svg+(title?'<div class="over'+(big?" big":"")+'"><b>'+esc(title)+'</b>'+(sub?'<span>'+esc(sub)+'</span>':"")+'</div>':"")+(key||at===5?"":marks)+"</div>";
var box=root.querySelector(".scene"), q=Math.min(2,devicePixelRatio||1);
(function(){ var m=root.querySelector(".metal"),g=m.getContext("2d"),w=m.width=Math.round(box.clientWidth*q)||680,h=m.height=Math.round(box.clientHeight*q)||400,y,n,l;
  for(y=0;y<h;y++) for(n=2+rnd()*3|0;n--;){ l=w*(.2+rnd()*.8); g.fillStyle=rnd()<.5?"rgba(255,255,255,"+(rnd()*.045).toFixed(3)+")":"rgba(20,28,36,"+(rnd()*.04).toFixed(3)+")"; g.fillRect(rnd()*w*1.2-w*.2,y,l,1); }
  var a=root.querySelector(".aurora").getContext("2d"),hue=[[176,240,226],[170,208,250],[205,188,250],[250,196,222]];
  function tone(t){ t=Math.max(0,Math.min(2.999,t*3)); var k=t|0,f=t-k; return [0,1,2].map(function(j){return Math.round(hue[k][j]+(hue[k+1][j]-hue[k][j])*f);}).join(","); }
  [[78,17,.0125,.4,62,.6],[104,12,.017,2.1,44,.38]].forEach(function(r){ for(var x=0;x<460;x++){ var t=x/460,b=r[0]-26*t+Math.sin(x*r[2]+r[3])*r[1]+Math.sin(x*.041+r[3])*4,hh=r[4]*(.75+.25*Math.sin(x*.023+r[3])),al=r[5]*Math.pow(Math.sin(Math.PI*t),.7)*(.72+.28*Math.sin(x*.19+Math.sin(x*.05)*2)),c=tone(t),G=a.createLinearGradient(0,b-hh,0,b+9); G.addColorStop(0,"rgba("+c+",0)"); G.addColorStop(.78,"rgba("+c+","+al.toFixed(3)+")"); G.addColorStop(1,"rgba("+c+",0)"); a.fillStyle=G; a.fillRect(x,b-hh,1,hh+9); } }); })();

/* ---- fine opal dust that rises when something is finished */
if(still||at<2||key) return;
var c=document.createElement("canvas"); box.appendChild(c); var x=c.getContext("2d"),D=[],t0=performance.now(),col=["#e4faf5","#dfeafd","#ebe4fc","#fde8f0","#ffffff"],end=feast?11000:3400,wide=at>4?.33:at>2?.16:.07;
c.width=box.clientWidth*q; c.height=box.clientHeight*q;
(function f(t){ var e=t-t0; if(e>end&&!D.length){ c.remove(); return; }
  if(e>500&&e<end&&Math.random()<(feast?.42:.3)) D.push({x:c.width*(.5+(Math.random()*2-1)*wide),y:c.height*(.42+Math.random()*.28),v:(.18+Math.random()*.4)*q,s:(.5+Math.random()*1.1)*q,l:0,m:140+Math.random()*130,d:Math.random()*6,c:col[Math.random()*5|0]});
  x.clearRect(0,0,c.width,c.height); D=D.filter(function(p){ p.l++; p.y-=p.v; p.x+=Math.sin(p.d+p.l*.03)*.18*q; if(p.l>=p.m) return false; x.globalAlpha=Math.sin(Math.PI*p.l/p.m)*.9; x.fillStyle=p.c; x.beginPath(); x.arc(p.x,p.y,p.s,0,6.3); x.fill(); return true; });
  requestAnimationFrame(f); })(t0);
})();
