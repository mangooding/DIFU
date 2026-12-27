"use strict";
const el = id => document.getElementById(id);
const light = el("lightbox"), all = el("all"), strip = el("strip"), mount = el("enlarge");
const file = document.querySelector(".file");
const small = matchMedia("(max-width:800px)");
const card = r => "cards/"+r.id+".jpg";
const layer = r => "第"+r.ordinal+"层 · "+r.depth;
const label = r => layer(r)+"　"+r.name;
const start = () => residents.findIndex(r=>"#"+r.id===location.hash||"#"+r.n===location.hash);
let current = -1, plain = false;

function photo(r){
  const img=new Image();
  img.src="thumbs/"+r.id+".jpg";
  img.alt="";
  return img;
}
function saveLink(a,r,original=false) {
  a.href=original ? "plates/"+r.id+".png" : card(r);
  if(location.protocol==="file:"){
    // Local sibling files have opaque origins in several browsers.
    a.removeAttribute("download");a.target="_blank";a.rel="noopener";
    a.title="打开大图后，右键或长按图片即可保存";
    if(a.id==="getLarge")a.textContent=original?"打开原画 ↗":"打开卡图 ↗";
    else a.lastChild.textContent="打开卡图";
    return;
  }
  a.download=[r.id,r.depth,r.name].join("-")+(original?"-原画.png":".jpg");
}
function enlarge() {
  const r=residents[current];
  el("large").src=plain?"plates/"+r.id+".png":card(r);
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
  current=(i+residents.length)%residents.length;
  const r=residents[current];
  if(writeHash && location.hash!=="#"+r.id) location.replace("#"+r.id);
  document.title=label(r)+" · 鬼神驻籍录";
  el("world").style.backgroundImage="url('../art/"+(r.n+10)+".png')";
  el("portrait").src=card(r);
  el("portrait").alt=label(r)+"。"+r.alt;
  el("number").textContent=r.id;
  el("depth").textContent=layer(r);
  el("resident").textContent=r.name;
  el("saying").textContent=r.quote;
  for(const k of ["story","office","relic","place"])el(k).textContent=r[k];
  el("medallion").innerHTML=depthMark(r.n);
  el("watch").href="../index.html#depth-"+r.id;
  el("watch").title="定位到正片第 "+(r.n+10)+" 镜，暂停在本层";
  saveLink(el("download"),r);
  for(const parent of [strip,el("directory")]){
    parent.children[previous]?.removeAttribute("aria-current");
    parent.children[current].setAttribute("aria-current","true");
  }
  centre();
  if(light.open)enlarge();
  else if(previous!==current){
    mount.classList.remove("show");file.classList.remove("show");
    void mount.offsetWidth;
    mount.classList.add("show");file.classList.add("show");
    if(small.matches && previous!==-1)window.scrollTo(0,0);
  }
}
residents.forEach((r,i)=>{
  const tab=document.createElement("button");
  tab.title=label(r);tab.setAttribute("aria-label",label(r));
  const id=document.createElement("small");id.textContent=r.id;
  tab.append(photo(r),id);tab.onclick=()=>show(i);
  strip.append(tab);
  const item=document.createElement("button");
  const heading=document.createElement("strong"),which=document.createElement("small");
  heading.textContent=r.name;which.textContent=r.id+" · "+r.depth;
  item.append(photo(r),heading,which);item.setAttribute("aria-label",label(r));
  item.onclick=()=>{all.close();show(i);if(small.matches)window.scrollTo(0,0)};
  el("directory").append(item);
});
el("showAll").onclick=()=>{
  all.showModal();
  const item=el("directory").children[current];
  item.focus({preventScroll:true});
  all.scrollTop=item.offsetTop-70;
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
window.addEventListener("hashchange",()=>{const i=Math.max(0,start());if(current!==i)show(i,false)});
window.addEventListener("resize",centre);
show(Math.max(0,start()),false);
