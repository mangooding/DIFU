"use strict";
// Keep the original 01–18 file IDs, hashes and layer order intact.
const ordinal = n => "零 一 二 三 四 五 六 七 八 九 十 十一 十二 十三 十四 十五 十六 十七 十八".split(" ")[n];
const serial = n => String(n).padStart(2,"0");
const seats = {4:4,8:4,7:7,10:7,14:5,18:5,55:9};
const aka = {4:"谢必安 七爷 黑白无常 无常爷",8:"范无救 范无咎 八爷 黑白无常 无常爷",7:"马面罗刹 牛头马面",10:"阿傍 牛头马面",14:"钟判官 罚恶司 罚恶判官",18:"崔珏 崔府君 阴律司 判官",55:"地藏 谛听神兽"};
const halls = courtRoll.map(([hall,name,office,place,relic,quote,story,alt,shot,aliases],i)=>({
  n:i+19,id:serial(i+19),hall,depth:courtRoll[hall-1][1],name,office,place,relic,quote,story,alt,shot,aliases,
  kind:i<10?"殿主":"殿属"
}));
const layers = [...residents,...layerGuests.map(([name,office,place,relic,quote,story,alt],i)=>({
  n:i+55,id:serial(i+55),name,office,place,relic,quote,story,alt
}))].map((r,i)=>{
  const floor=i%18+1;
  return {...r,depth:residents[floor-1].depth,floor,hall:seats[r.n],shot:floor+9,kind:"驻层",aliases:aka[r.n]||""};
});
const ghosts = [...layers.slice(0,18),...halls,...layers.slice(18)];
const courtName = i => "第"+ordinal(i)+"殿 · "+halls[i-1].name;
const floorName = i => "第"+ordinal(i)+"层 · "+residents[i-1].depth;
const postName = r => r.floor ? floorName(r.floor) : courtName(r.hall);
const plate = r => "plates/"+r.id+(r.n<=18?".png":".webp");
const roles = {
  kings:halls.slice(0,10),
  judges:[18,29,30,14,34,59,72].map(i=>ghosts[i-1]),
  guards:[8,4,10,7,35,36,31,32].map(i=>ghosts[i-1])
};
function byPost(key){
  if(roles[key])return roles[key];
  if(key==="halls")return halls;
  if(key==="floors")return [...layers].sort((a,b)=>a.floor-b.floor);
  if(/^h\d+$/.test(key))return [...halls,...layers].filter(r=>r.hall===Number(key.slice(1)));
  if(/^f\d+$/.test(key))return layers.filter(r=>r.floor===Number(key.slice(1)));
  return ghosts;
}
const shotGroup = i=>i===6?"kings":i>=10&&i<=27?"f"+(i-9):"s"+i;
const shotPeople = i=>i===6?roles.kings:ghosts.filter(r=>r.shot===i);
