/* The palace of the setup guide. It draws into #opal: data-at = the step that is going on (0 to 5), data-title, data-sub. Sends and stores nothing. */
(function(){
var el=document.getElementById("opal"); if(!el) return;
var at=+el.dataset.at||0, title=el.dataset.title||"", sub=el.dataset.sub||"", key=el.dataset.scene==="key", feast=at===5||el.dataset.feast==="1", big=at===0||feast;
var still=document.documentElement.hasAttribute("data-reduce-motion")||matchMedia("(prefers-reduced-motion: reduce)").matches;
var seed=7; function rnd(){ seed=(seed*16807)%2147483647; return seed/2147483647; }
function esc(t){ var d=document.createElement("i"); d.textContent=t; return d.innerHTML; }

/* ---- the parts: [outline of the plan, stars on it, the finished part] */
function gem(x,y,r,id){ var p=function(a,b){return (x+a*r).toFixed(1)+" "+(y+b*r).toFixed(1);};
  return '<g class="gem" '+(id?'id="'+id+'"':'')+'><path d="M'+p(0,-1.15)+'L'+p(.8,-.45)+'L'+p(.8,.35)+'L'+p(0,1.2)+'L'+p(-.8,.35)+'L'+p(-.8,-.45)+'Z" fill="url(#o1)"/>'
  +'<path d="M'+p(0,-1.15)+'L'+p(.8,-.45)+'L'+p(0,-.1)+'Z" fill="#fff" opacity=".55"/><path d="M'+p(0,-1.15)+'L'+p(-.8,-.45)+'L'+p(0,-.1)+'Z" fill="#8ff0dd" opacity=".55"/>'
  +'<path d="M'+p(.8,-.45)+'L'+p(.8,.35)+'L'+p(0,-.1)+'Z" fill="#ffb3dc" opacity=".6"/><path d="M'+p(-.8,-.45)+'L'+p(-.8,.35)+'L'+p(0,-.1)+'Z" fill="#7db8ff" opacity=".55"/>'
  +'<path d="M'+p(.8,.35)+'L'+p(0,1.2)+'L'+p(0,-.1)+'Z" fill="#b79bff" opacity=".6"/><path d="M'+p(-.8,.35)+'L'+p(0,1.2)+'L'+p(0,-.1)+'Z" fill="#6fe0d0" opacity=".45"/></g>'; }
function wall(x,y,w,h,g){ return '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="url(#'+g+')"/><path d="M'+x+' '+y+'h'+w*.42+'l'+(-w*.42)+' '+h*.8+'Z" fill="#fff" opacity=".2"/><path d="M'+(x+w)+' '+(y+h)+'h'+(-w*.5)+'l'+w*.5+' '+(-h*.75)+'Z" fill="#7a5fd6" opacity=".22"/>'; }
function dome(x,y,r,h){ return '<path d="M'+(x-r)+' '+y+'C'+(x-r)+' '+(y-h*.75)+' '+(x-r*.35)+' '+(y-h*.85)+' '+x+' '+(y-h)+'C'+(x+r*.35)+' '+(y-h*.85)+' '+(x+r)+' '+(y-h*.75)+' '+(x+r)+' '+y+'Z" fill="url(#o2)"/><path d="M'+x+' '+(y-h)+'C'+(x-r*.2)+' '+(y-h*.7)+' '+(x-r*.35)+' '+(y-h*.4)+' '+(x-r*.35)+' '+y+'H'+(x-r)+'C'+(x-r)+' '+(y-h*.75)+' '+(x-r*.35)+' '+(y-h*.85)+' '+x+' '+(y-h)+'Z" fill="#fff" opacity=".28"/><path d="M'+x+' '+(y-h)+'C'+(x+r*.35)+' '+(y-h*.85)+' '+(x+r)+' '+(y-h*.75)+' '+(x+r)+' '+y+'H'+(x+r*.45)+'C'+(x+r*.45)+' '+(y-h*.4)+' '+(x+r*.2)+' '+(y-h*.7)+' '+x+' '+(y-h)+'Z" fill="#ff9fd2" opacity=".28"/>'
  +'<path d="M'+x+' '+(y-h)+'v-14" stroke="#ffe3a6" stroke-width="2"/><circle cx="'+x+'" cy="'+(y-h-16)+'" r="3" fill="#ffe3a6"/><rect x="'+(x-r-3)+'" y="'+(y-3)+'" width="'+(2*r+6)+'" height="5" rx="2" fill="#f4ecff"/>'; }
function tower(x,y,w,h){ var s=w*1.35; return wall(x,y,w,h,"o1")+'<path d="M'+(x-5)+' '+y+'h'+(w+10)+'L'+(x+w/2)+' '+(y-s*1.5)+'Z" fill="url(#o3)"/><path d="M'+(x-5)+' '+y+'h'+(w/2)+'L'+(x+w/2)+' '+(y-s*1.5)+'Z" fill="#fff" opacity=".28"/><path d="M'+(x+w/2)+' '+(y-s*1.5)+'v-12" stroke="#ffe3a6" stroke-width="2"/><path class="flag" d="M'+(x+w/2)+' '+(y-s*1.5-12)+'l15 4l-15 5Z" fill="#ffb3dc"/><rect x="'+(x-4)+'" y="'+(y-2)+'" width="'+(w+8)+'" height="5" rx="2" fill="#f4ecff"/>'; }
function win(x,y,w,h){ return '<path d="M'+x+' '+(y+h)+'V'+(y+w/2)+'a'+w/2+' '+w/2+' 0 0 1 '+w+' 0V'+(y+h)+'Z"/>'; }
var W=[[222,192,9,18],[240,192,9,18],[428,192,9,18],[446,192,9,18],[286,158,11,22],[306,158,11,22],[363,158,11,22],[383,158,11,22]],
    T=[[156,160,8,15],[156,186,8,15],[512,142,9,16],[512,170,9,16],[512,196,9,14]];
var parts=[
 {plan:"M192 236L208 218H472L488 236ZM340 176L360 192V212L340 230L320 212V192Z",stars:[[192,236],[208,218],[472,218],[488,236],[340,176],[360,192],[320,192],[340,230]],
  done:'<path d="M184 238L202 218H478L496 238Z" fill="url(#o4)"/><path d="M202 218H478L484 225H196Z" fill="#fff" opacity=".45"/><path d="M196 225H484M190 231H490" stroke="#8a78d8" stroke-opacity=".4"/>'},
 {plan:"M270 218V134C272 92 318 88 340 68C362 88 408 92 410 134V218M206 218V172H270M410 172H474V218M206 172Q238 128 270 172M410 172Q442 128 474 172",stars:[[270,218],[270,134],[340,68],[410,134],[410,218],[206,172],[206,218],[474,172],[474,218],[238,150],[442,150]],
  done:wall(206,174,64,44,"o1")+wall(410,174,64,44,"o1")+dome(238,174,26,30)+dome(442,174,26,30)+wall(270,136,140,82,"o1")+dome(340,136,56,66)+'<path d="M322 218V186a18 18 0 0 1 36 0V218Z" fill="#1c1546"/><path d="M318 218V186a22 22 0 0 1 44 0V218" fill="none" stroke="#f4ecff" stroke-width="3"/>'},
 {plan:W.map(function(w){return "M"+w[0]+" "+(w[1]+w[3])+"V"+w[1]+"H"+(w[0]+w[2])+"V"+(w[1]+w[3])+"Z";}).join(""),stars:[[340,150]],done:""},
 {plan:"M150 218V146L160 104L176 146V218M502 218V128L518 74L534 128V218M176 190H206M474 184H502",stars:[[150,218],[150,146],[162,104],[176,146],[502,128],[518,74],[534,128],[534,218]],
  done:tower(148,148,24,70)+wall(172,192,34,26,"o1")+tower(502,130,30,88)+wall(474,188,28,30,"o1")}];

/* ---- which part is a plan, which is going on, which was just finished */
function state(i){ var n=i+1; return at===0?"plan":n<at?(n===at-1?"new":"done"):n===at?"now":"plan"; }
function part(i){ var p=parts[i],s=state(i),solid=s==="done"||s==="new",o="";
  if(!solid) o+='<g class="'+s+'">'+(at?"":'<path d="'+p.plan+'" style="stroke:#9fb4ff;stroke-width:5;stroke-dasharray:none;opacity:.35" filter="url(#glow)"/>')+'<path d="'+p.plan+'"/>'+p.stars.map(function(c){return '<circle cx="'+c[0]+'" cy="'+c[1]+'" r="'+(s==="now"?2.6:at?1.9:2.5)+'"/>';}).join("")+'</g>';
  if(solid) o+='<g class="'+(s==="new"?"rise":"")+'">'+p.done+'</g>';
  return o; }
var lit=at>3, towers=at>4;
function windows(){ return '<g fill="'+(lit?"url(#lamp)":"#2b2360")+'">'+(at>2?W.map(function(w,i){return '<g class="'+(at===4&&lit?"on":"")+'" style="animation-delay:'+(.5+i*.22)+'s">'+win.apply(0,w)+'</g>';}).join(""):"")+(towers?T.map(function(w){return win.apply(0,w);}).join(""):"")+'</g>'; }

var top=title&&!key?-72:-20, H=key?250:(at===5?292:332)-top, stars="", i;
for(i=0;i<90;i++) stars+='<circle cx="'+(rnd()*680).toFixed(1)+'" cy="'+(top+rnd()*230).toFixed(1)+'" r="'+(.5+rnd()*1.1).toFixed(2)+'" style="animation-delay:'+(rnd()*-5).toFixed(1)+'s"/>';
var defs='<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070b26"/><stop offset=".55" stop-color="#1c1f57"/><stop offset=".85" stop-color="#5a3f8f"/><stop offset="1" stop-color="#c77fae"/></linearGradient>'
 +'<linearGradient id="o1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d9fbf3"/><stop offset=".3" stop-color="#b7dcff"/><stop offset=".6" stop-color="#d3c1ff"/><stop offset="1" stop-color="#ffcfe6"/></linearGradient>'
 +'<linearGradient id="o2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#9ff0e0"/><stop offset=".4" stop-color="#93bdff"/><stop offset=".72" stop-color="#b394ff"/><stop offset="1" stop-color="#ff9fd2"/></linearGradient>'
 +'<linearGradient id="o3" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#8f7bff"/><stop offset=".5" stop-color="#7cc9ff"/><stop offset="1" stop-color="#9ff0e0"/></linearGradient>'
 +'<linearGradient id="o4" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#bfe9ff"/><stop offset=".5" stop-color="#e6dbff"/><stop offset="1" stop-color="#ffd3e6"/></linearGradient>'
 +'<linearGradient id="lamp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6d2"/><stop offset="1" stop-color="#ffc861"/></linearGradient>'
 +'<linearGradient id="au" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5df2d6" stop-opacity="0"/><stop offset=".3" stop-color="#5df2d6"/><stop offset=".6" stop-color="#8a8bff"/><stop offset=".85" stop-color="#ff8fcf"/><stop offset="1" stop-color="#ff8fcf" stop-opacity="0"/></linearGradient>'
 +'<radialGradient id="halo"><stop offset="0" stop-color="#e9dcff" stop-opacity=".75"/><stop offset=".45" stop-color="#a99bff" stop-opacity=".3"/><stop offset="1" stop-color="#a99bff" stop-opacity="0"/></radialGradient>'
 +'<linearGradient id="lake" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6b4a93"/><stop offset="1" stop-color="#12143f"/></linearGradient>'
 +'<filter id="soft" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="9"/></filter><filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="5"/></filter></defs>';
var css='<style>.st circle{fill:#fff;animation:tw 5s infinite}@keyframes tw{50%{opacity:.25}}.au{animation:au 14s ease-in-out infinite alternate}@keyframes au{to{transform:translate(38px,-9px) scaleY(1.18)}}'
 +'.plan path,.now path{fill:none;stroke:#cfd6ff;stroke-width:1.1;stroke-dasharray:2 5}.plan{opacity:'+(at?.5:.95)+'}.plan circle,.now circle{fill:#fff}.now path{stroke:#bff7ec;stroke-width:1.8;stroke-dasharray:6 5;animation:run 1.6s linear infinite}@keyframes run{to{stroke-dashoffset:-22}}.now circle{animation:tw 1.6s infinite}'
 +'.wait path{fill:#ffc861;fill-opacity:.12;stroke:#ffe3a6;stroke-width:1.3;animation:tw 1.8s infinite}'
 +'.rise{animation:rise 1.7s cubic-bezier(.2,.8,.2,1) .35s both}@keyframes rise{0%{opacity:0;transform:translateY(34px);filter:brightness(2.4)}60%{opacity:1;filter:brightness(1.7)}100%{opacity:1;transform:none;filter:none}}'
 +'.on{animation:on .7s both}@keyframes on{0%{opacity:0}45%{opacity:1;filter:brightness(1.8)}100%{opacity:1;filter:none}}.heart{animation:beat 3.4s ease-in-out infinite;transform-origin:340px 202px}@keyframes beat{50%{transform:scale(1.07)}}.flag{animation:tw 3s infinite}.float{animation:fl 6s ease-in-out infinite alternate}@keyframes fl{to{transform:translateY(-8px) rotate(2deg)}}'
 +(still?'.scene *{animation:none!important}':'')+'</style>';
var gemOn=at>1;
var heart=gemOn?'<g class="'+(at===2?"rise":"")+'"><circle cx="340" cy="202" r="34" fill="url(#halo)"/><g class="heart">'+gem(340,202,at>2?13:20)+'</g></g>':"";
var palace='<g id="palace">'+part(3)+part(1)+windows()+part(0)+heart+(at===3?'<g class="wait">'+W.map(function(w){return win.apply(0,w);}).join("")+'</g>':"")+(lit?'<g fill="#ffcf70" opacity=".5" filter="url(#glow)">'+W.map(function(w){return win.apply(0,w);}).join("")+'</g>':"")+'</g>';
var land='<path d="M0 214L70 176L128 204L190 168L262 210L420 206L500 164L566 200L620 172L680 206V250H0Z" fill="#2c2663" opacity=".75"/><path d="M96 240Q340 214 584 240L640 250H40Z" fill="#1a1748"/>';
var svg;
if(key){
  svg='<svg viewBox="0 0 680 250" preserveAspectRatio="xMidYMid slice" role="img" aria-label="An opal key under the stars">'+defs+css+'<rect width="680" height="250" fill="url(#sky)"/><g class="st" transform="translate(0,20)">'+stars+'</g><path class="au" d="M-20 90C140 20 300 140 460 60S640 70 720 30" stroke="url(#au)" stroke-width="42" fill="none" opacity=".45" filter="url(#soft)"/>'
   +'<g transform="translate(0,48)"><g class="float" style="transform-origin:340px 110px"><circle cx="262" cy="112" r="92" fill="url(#halo)"/><g stroke="url(#o2)" fill="none" stroke-width="13"><circle cx="262" cy="112" r="38"/><path d="M300 112H456M424 112V142M448 112V150"/></g><g stroke="#fff" stroke-opacity=".6" fill="none" stroke-width="2.5"><path d="M232 90A38 38 0 0 1 262 71M304 107H452"/></g>'+gem(262,112,18)+'</g></g></svg>';
}else{
  svg='<svg viewBox="0 '+top+' 680 '+H+'" preserveAspectRatio="xMidYMid slice" role="img" aria-label="A palace of opal at night, '+["still a constellation of stars","its heart is being made","its heart shines, the hall is being built","the hall stands, its lamps are about to be lit","the lamps are lit, the towers are being built","finished, with all its lamps lit"][at]+'">'+defs+css
   +'<rect x="0" y="'+top+'" width="680" height="'+(242-top)+'" fill="url(#sky)"/><g class="st">'+stars+'</g><circle cx="340" cy="128" r="150" fill="url(#halo)" opacity="'+(.35+at*.1)+'"/>'
   +'<path class="au" d="M-30 '+(top+84)+'C120 '+(top+10)+' 250 '+(top+130)+' 400 '+(top+58)+'S620 '+(top+70)+' 720 '+(top+20)+'" stroke="url(#au)" stroke-width="40" fill="none" opacity="'+(.3+at*.07)+'" filter="url(#soft)"/><path class="au" style="animation-duration:19s" d="M-30 '+(top+130)+'C160 '+(top+70)+' 330 '+(top+170)+' 520 '+(top+92)+'S680 '+(top+110)+' 720 '+(top+80)+'" stroke="url(#au)" stroke-width="22" fill="none" opacity=".28" filter="url(#soft)"/>'
   +land+'<rect y="240" width="680" height="110" fill="url(#lake)"/>'+palace
   +'<g opacity="'+(at?".3":".14")+'" transform="matrix(1 0 0 -.42 0 341)"><use href="#palace"/></g><g stroke="#e9ddff" stroke-opacity=".22">'+[250,257,266,277,291].map(function(y,k){return '<path d="M'+(250-k*34)+' '+y+'h'+(180+k*68)+'" stroke-dasharray="'+(26+k*9)+' '+(14+k*7)+'"/>';}).join("")+'</g></svg>';
}
var names=[["The heart","your memory"],["The hall","your room"],["The lamps","your first chat"],["The towers","worker room, optional"]];
var gems='<div class="gems">'+names.map(function(n,i){var s=state(i),ok=s==="done"||s==="new";
  return '<div class="'+(s==="now"?"h":"")+'"><svg viewBox="0 0 24 24" aria-hidden="true">'+(ok?gem(12,12,9):'<path d="M12 2L19 8V15L12 22L5 15V8Z" fill="'+(s==="now"?"rgba(191,247,236,.25)":"none")+'" stroke="'+(s==="now"?"#bff7ec":"#8a90c4")+'" stroke-width="1.5"'+(s==="now"?"":' stroke-dasharray="2 2.5"')+'/>')+'</svg><strong>'+n[0]+'</strong>'+n[1]+(ok?'<span class="sr">, done</span>':"")+'</div>';}).join("")+'</div>';
/* In a tree of its own, because the chat resizes drawings that it can see. Narrow screens show the middle of the picture. */
var look='.scene{position:relative;font:14px/1.5 var(--font-sans,system-ui,sans-serif);border-radius:16px;overflow:hidden;background:#0b1030;margin-bottom:16px;color:#fff}.scene>svg,canvas{position:absolute;inset:0;width:100%;height:100%;display:block}canvas{pointer-events:none}.over{position:absolute;left:0;right:0;top:0;padding:18px 20px 0;text-align:center;pointer-events:none;z-index:1}.over b{display:block;font:400 27px/1.2 var(--font-voice,Georgia,serif);letter-spacing:.2px;color:#fff}.over.big b{font-size:36px}.over span{display:block;margin-top:6px;font-size:14px;color:#d7dcff}.gems{position:absolute;left:0;right:0;bottom:0;display:flex;padding:10px 12px 12px;background:rgba(8,11,34,.5);text-align:center}.gems div{flex:1;min-width:0;font-size:12px;line-height:1.3;color:#b9c0ea}.gems strong{display:block;font-weight:500;color:#dfe3ff;font-size:13px}.gems .h strong{color:#fff}.gems svg{width:24px;height:24px;margin:0 auto 3px}.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}@media(max-width:580px){.over b{font-size:23px}.over.big b{font-size:28px}.over span{font-size:13px;margin-top:3px}}@media(max-width:460px){.over b{font-size:20px}.over.big b{font-size:26px}.over{padding:14px 12px 0}.over span{font-size:13px}.gems{padding:8px 4px}.gems strong{font-size:12px}.gems div{font-size:11px}}'+".scene{aspect-ratio:680/"+H+"}@media(max-width:460px){.scene{aspect-ratio:"+(key?430:460)+"/"+H+"}}";
var root=el.attachShadow({mode:"open"}); root.innerHTML="<style>"+look+"</style><div class=scene>"+svg+(title?'<div class="over'+(big?" big":"")+'"><b>'+esc(title)+'</b>'+(sub?'<span>'+esc(sub)+'</span>':"")+'</div>':"")+(key||at===5?"":gems)+"</div>";
var box=root.querySelector(".scene");

/* ---- sparks where something was just finished, fireworks at the end */
if(still||at<2) return;
var c=document.createElement("canvas"); box.appendChild(c); var x=c.getContext("2d"),k=Math.min(2,devicePixelRatio||1),P=[],t0=performance.now(),col=["#a7f0e2","#a9cdfb","#c9b3fb","#fbbfdc","#ffe3a6","#fff"],end=feast?9000:2600,next=feast?300:900;
function size(){ c.width=box.clientWidth*k; c.height=box.clientHeight*k; } size();
function burst(px,py,n,v){ var q=col[Math.random()*col.length|0]; for(var j=0;j<n;j++){ var a=Math.random()*6.283,s=v*(.35+Math.random()*.65); P.push({x:px,y:py,a:Math.cos(a)*s,b:Math.sin(a)*s,l:1,c:Math.random()<.25?"#fff":q}); } }
(function step(t){ var e=t-t0; if(e>end&&!P.length){ c.remove(); return; }
  if(e>next&&e<end){ if(feast){ burst(c.width*(.12+Math.random()*.76),c.height*(.1+Math.random()*.32),46,2.3*k); next=e+420+Math.random()*420; } else { burst(c.width*.5,c.height*(key?.62:.6),60,2.6*k); next=1e9; } }
  x.clearRect(0,0,c.width,c.height); P=P.filter(function(p){ p.x+=p.a; p.y+=p.b; p.a*=.975; p.b=p.b*.975+.018*k; p.l-=.013; if(p.l<=0) return false; x.globalAlpha=p.l; x.fillStyle=p.c; x.beginPath(); x.arc(p.x,p.y,1.5*k,0,6.3); x.fill(); return true; });
  requestAnimationFrame(step); })(t0);
})();
