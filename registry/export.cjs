// node registry/export.cjs [1..72 ...]   Requires Playwright + Chromium or Edge.
const { chromium } = require('playwright');
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const assert = require('node:assert/strict');
const within = (...parts) => path.join(__dirname, ...parts);
async function main() {
  for(const folder of ['cards','thumbs']) fs.mkdirSync(within(folder),{recursive:true});
  const args = process.argv.slice(2).map(Number);
  const sheetOnly=process.argv[2]==='--sheet';
  const numbers = args.length ? args : Array.from({length:72},(_,i)=>i+1);
  const options = {headless:true,args:['--mute-audio','--disable-background-networking']};
  if (process.env.BROWSER_CHANNEL || process.platform==='win32') options.channel=process.env.BROWSER_CHANNEL || 'msedge';
  const browser = await chromium.launch(options);
  try {
    const page = await browser.newPage({viewport:{width:1024,height:1536},deviceScaleFactor:1});
    const errors = [];
    page.on('pageerror',e=>errors.push(String(e)));
    for(const n of sheetOnly ? [] : numbers) {
      assert(Number.isInteger(n) && n>0 && n<=72);
      const id=String(n).padStart(2,'0');
      // Query string forces a fresh document when exporting multiple cards.
      await page.goto(pathToFileURL(within('print.html')).href+'?page='+id+'#'+id);
      const result=await page.evaluate(async()=>{
        const img=document.querySelector('#painting');
        await img.decode();
        await document.fonts.ready;
        const box=s=>document.querySelector(s).getBoundingClientRect();
        return {w:img.naturalWidth,h:img.naturalHeight,id:document.querySelector('#digits').textContent,
          fits:box('#namebar').right < box('#crest').left-15 && box('#quote').right<963 && box('#quote').height<58 && box('#office').height<168};
      });
      assert.equal(result.id,id);assert(result.fits,'Text overflow for '+id);
      if (n<=18 && Math.abs(result.w/result.h-2/3)>.005) console.warn('Check crop',id,result.w,result.h);
      await page.screenshot({path:within('cards',id+'.jpg'),type:'jpeg',quality:96});
      await page.addStyleTag({content:'body > :not(#painting){display:none!important}#painting{width:256px;height:384px}'});
      await page.screenshot({path:within('thumbs',id+'.jpg'),type:'jpeg',quality:90,clip:{x:0,y:0,width:256,height:384}});
    }
    if(!sheetOnly)console.log(numbers.length+' cards exported at 1024×1536, 256×384 thumbnails');
    if(sheetOnly||!args.length){
      await page.setViewportSize({width:3840,height:3095});
      await page.goto(pathToFileURL(within('sheet.html')).href);
      await page.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode()))});
      await page.screenshot({path:within('registry.jpg'),type:'jpeg',quality:94,fullPage:true});
      console.log('registry.jpg');
    }
    assert.deepEqual(errors,[]);
  } finally {await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1});
