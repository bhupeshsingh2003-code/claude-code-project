// node render.mjs FG_FOLDER ev | still t1,t2 OUTDIR | vid FROM TO out.mp4   (times are seconds in the reel)
import {createRequire} from 'module';import {spawn} from 'child_process';import fs from 'fs';
let chromium;try{({chromium}=createRequire(import.meta.url)('playwright'))}catch{({chromium}=createRequire('/opt/node22/lib/node_modules/')('playwright'))}
const [,,fg,mode,a,b,out]=process.argv;const br=await chromium.launch({args:['--allow-file-access-from-files']});
const p=await br.newPage({viewport:{width:1080,height:1920}});p.on('console',m=>console.log(m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+process.cwd()+'/page.html?fg='+encodeURIComponent('file://'+fg));await p.evaluate(()=>window.ready);
if(mode=='ev')fs.writeFileSync('events.json',JSON.stringify(await p.evaluate(()=>EV)));
else if(mode=='still')for(const t of a.split(',')){await p.evaluate(t=>seek(t),+t);await p.screenshot({path:`${b}/st_${t}.jpg`,type:'jpeg',quality:92})}
else{const f=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','12','-pix_fmt','yuv420p','-threads','1',out]);
 for(let i=+a;i<+b;i++){await p.evaluate(t=>seek(t),i/30);const s=await p.screenshot({type:'jpeg',quality:96});if(!f.stdin.write(s))await new Promise(r=>f.stdin.once('drain',r))}
 f.stdin.end();await new Promise(r=>f.on('close',r))}
await br.close();
