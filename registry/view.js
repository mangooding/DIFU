"use strict";
const el = id => document.getElementById(id);
const filmEdition=new URLSearchParams(location.search).get("edition");
const filmURL="../index.html"+(["ink","nocturne","world","bronze","extended","incarnate","original"].includes(filmEdition)?"?edition="+filmEdition:"");
document.querySelectorAll('a[href="../index.html"]').forEach(link=>link.href=filmURL);
const light = el("lightbox"), all = el("all"), strip = el("strip"), mount = el("enlarge");
const file = document.querySelector(".file");
const small = matchMedia("(max-width:800px)");
const card = r => "cards/"+r.id+".jpg";
const label = r => postName(r)+"　"+r.name;
const start = () => ghosts.findIndex(r=>"#"+r.id===location.hash||"#"+r.n===location.hash);
let current = -1, plain = false;

function photo(r){
  const img=new Image();
  img.src="thumbs/"+r.id+".jpg";
  img.alt="";
  return img;
}
function saveLink(a,r,original=false) {
  a.href=original ? plate(r) : card(r);
  if(location.protocol==="file:"){
    // Local sibling files have opaque origins in several browsers.
    a.removeAttribute("download");a.target="_blank";a.rel="noopener";
    a.title="打开大图后，右键或长按图片即可保存";
    if(a.id==="getLarge")a.textContent=original?"打开原画 ↗":"打开卡图 ↗";
    else a.lastChild.textContent="打开卡图";
    return;
  }
  a.download=[r.id,postName(r).split(" · ")[0],r.name].join("-")+(original?"-原画."+plate(r).split(".").pop():".jpg");
}
function enlarge() {
  const r=ghosts[current];
  el("large").src=plain?plate(r):card(r);
  el("large").alt=r.name+" · "+r.alt+(plain?"":"　"+r.quote);
  el("switch").textContent=plain?"看人物卡":"看无字原画";
  el("switch").setAttribute("aria-pressed",String(plain));
  el("getLarge").textContent=plain?"保存原画":"保存人物卡";
  saveLink(el("getLarge"),r,plain);
}
function centre() {
  const node=strip.children[current];
  if(node) strip.scrollLeft=node.offsetLeft-strip.offsetLeft+(node.offsetWidth-strip.clientWidth)/2;
}
function show(i,writeHash=true) {
  const previous=current;
  current=(i+ghosts.length)%ghosts.length;
  const r=ghosts[current];
  if(writeHash && location.hash!=="#"+r.id) location.replace("#"+r.id);
  document.title=label(r)+" · 鬼神驻籍录";
  el("world").style.backgroundImage="url('../art/"+serial(r.shot+1)+".png')";
  el("portrait").src=card(r);
  el("portrait").alt=label(r)+"。"+r.alt;
  el("number").textContent=r.id;
  el("depth").textContent=postName(r)+" ›";
  el("depth").onclick=()=>openAll(r.floor?"f"+r.floor:"h"+r.hall);
  el("resident").textContent=r.name;
  el("saying").textContent=r.quote;
  for(const k of ["story","office","relic","place"])el(k).textContent=r[k];
  el("medallion").innerHTML=spiritMark(r);
  el("peers").replaceChildren();
  const group=r.floor?"f"+r.floor:"h"+r.hall;
  const line=document.createElement("span");
  line.textContent=r.floor?"同层":"同殿";
  el("peers").append(line);
  for(const p of byPost(group)){
    if(p===r)continue;
    const b=document.createElement("button");
    b.textContent=p.name;
    b.onclick=()=>show(p.n-1);
    el("peers").append(b);
  }
  if(r.floor&&r.hall){
    const b=document.createElement("button");
    b.textContent="兼驻"+courtName(r.hall)+" ›";
    b.onclick=()=>openAll("h"+r.hall);
    el("peers").append(b);
  }
  el("watch").href=filmURL+"#depth-"+r.id;
  el("watch").title="定位到正片第 "+(r.shot+1)+" 镜";
  el("watchLabel").textContent=r.floor?"回看此层":r.shot===6?"回看十王":"回看此镜";
  saveLink(el("download"),r);
  strip.children[previous]?.removeAttribute("aria-current");
  strip.children[current].setAttribute("aria-current","true");
  centre();
  if(light.open)enlarge();
  else if(previous!==current){
    mount.classList.remove("show");file.classList.remove("show");
    void mount.offsetWidth;
    mount.classList.add("show");file.classList.add("show");
    if(small.matches && previous!==-1)window.scrollTo(0,0);
  }
}
ghosts.forEach((r,i)=>{
  const tab=document.createElement("button");
  tab.title=label(r);tab.setAttribute("aria-label",label(r));
  const id=document.createElement("small");id.textContent=r.id;
  tab.append(photo(r),id);tab.onclick=()=>show(i);
  strip.append(tab);
});
const directory=el("directory"),find=el("find"),post=el("post");
let scope="all";
for(const [key,title,count,nameOf] of [["h","十殿",10,courtName],["f","十八层",18,floorName]]){
  const group=document.createElement("optgroup");
  group.label=title;
  for(let i=1;i<=count;i++)group.append(new Option(nameOf(i),key+i));
  post.append(group);
}
const choices=[...document.querySelectorAll("[data-group]")];
function render(key,query=""){
  scope=key;
  const specific=/^[fh]\d+$/.test(key),shot=/^s\d+$/.test(key);
  if(!query)find.value="";
  post.value=specific?key:"all";
  choices.forEach(b=>b.setAttribute("aria-pressed",String(!query && b.dataset.group===key)));
  const pool=key==="all"?[...halls,...byPost("floors")]:shot?shotPeople(Number(key.slice(1))):byPost(key);
  const list=pool.filter(r=>!query||[r.name,r.id,r.aliases,r.office,r.place,r.relic,r.depth,
    r.hall?courtName(r.hall):"",r.floor?floorName(r.floor)+"地狱":"",r.kind,
    roles.judges.includes(r)?"判官":"",roles.guards.includes(r)?"阴差":"",roles.kings.includes(r)?"十殿阎罗":""]
      .some(t=>t&&t.replaceAll(" ","").includes(query)));
  el("total").textContent=list.length+" 位";
  el("empty").hidden=!!list.length;
  el("where").hidden=!specific;
  if(specific)el("where").querySelector("span").textContent=post.selectedOptions[0].text;
  directory.classList.toggle("few",list.length<=5);
  directory.classList.toggle("ten",list.length===10);
  directory.replaceChildren(...list.map(r=>{
    const item=document.createElement("button"),title=document.createElement("strong"),sub=document.createElement("small");
    title.textContent=r.name;
    const loc=specific&&key[0]==="h"?"第"+ordinal(r.hall)+"殿":postName(r).split(" · ")[0];
    sub.textContent=loc+" · "+(r.floor?r.depth:r.kind==="殿主"?"殿主":r.office);
    item.append(photo(r),title,sub);
    item.dataset.id=r.id;
    item.setAttribute("aria-label",label(r));
    if(r===ghosts[current])item.setAttribute("aria-current","true");
    item.onclick=()=>{all.close();show(r.n-1);window.scrollTo(0,0)};
    return item;
  }));
  all.scrollTop=0;
}
function openAll(key="all"){
  render(key);
  if(!all.open)all.showModal();
  all.scrollTop=0;
}
function adjacent(d){
  const type=scope[0],count=type==="h"?10:18;
  render(type+((Number(scope.slice(1))-1+d+count)%count+1));
}
el("before").onclick=()=>adjacent(-1);
el("after").onclick=()=>adjacent(1);
find.oninput=()=>render("all",find.value.trim().replaceAll(" ",""));
post.onchange=()=>render(post.value);
choices.forEach(b=>b.onclick=()=>render(b.dataset.group));
el("reset").onclick=()=>render("all");
el("showAll").onclick=()=>openAll();
all.onclose=()=>{
  if(start()<0)location.replace("#"+ghosts[current].id);
};
mount.onclick=()=>{plain=false;enlarge();light.showModal()};
el("switch").onclick=()=>{plain=!plain;enlarge()};
document.querySelectorAll("[data-close]").forEach(b=>b.onclick=()=>b.closest("dialog").close());
for(const dialog of [all,light])dialog.addEventListener("click",e=>{
  if(e.target!==dialog)return;
  const b=dialog.getBoundingClientRect();
  if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)dialog.close();
});
document.querySelectorAll("[data-step]").forEach(b=>b.onclick=()=>show(current+Number(b.dataset.step)));
document.addEventListener("keydown",e=>{
  if(e.defaultPrevented||e.ctrlKey||e.metaKey||e.altKey||e.shiftKey||all.open)return;
  const delta=e.key==="ArrowLeft"?-1:e.key==="ArrowRight"?1:0;
  if(!delta)return;
  e.preventDefault();show(current+delta);
  if(strip.contains(document.activeElement))strip.children[current].focus({preventScroll:true});
});
for(const surface of [mount,el("large")]){
  let first=null,swiped=false;
  surface.addEventListener("touchstart",e=>{
    first=e.touches.length===1?e.touches[0]:null;swiped=false;
  },{passive:true});
  surface.addEventListener("touchend",e=>{
    if(!first||e.touches.length)return;
    const last=e.changedTouches[0],dx=last.clientX-first.clientX;
    if(Math.abs(dx)>45 && Math.abs(dx)>Math.abs(last.clientY-first.clientY)*1.5){
      swiped=true;show(current+(dx<0?1:-1));
    }
    first=null;
  },{passive:true});
  surface.addEventListener("click",e=>{if(swiped){swiped=false;e.stopImmediatePropagation();e.preventDefault()}},true);
}
function openRoute(){
  const i=start(), key=location.hash.slice(1);
  if(i>=0){if(all.open)all.close();if(current!==i)show(i,false);return}
  const valid=["all","kings","judges","guards","floors",...Array.from(post.options,o=>o.value)];
  const route=valid.includes(key)||(/^s\d+$/.test(key)&&shotPeople(+key.slice(1)).length)?key:"all";
  const first=route.startsWith("s")?shotPeople(+key.slice(1))[0]:route==="all"?halls[0]:byPost(route)[0];
  show(first.n-1,false);
  openAll(route);
}
window.addEventListener("hashchange",openRoute);
window.addEventListener("resize",centre);
document.querySelectorAll("[data-step]").forEach(b=>b.setAttribute("aria-label",b.dataset.step==="1"?"下一张":"上一张"));
openRoute();
