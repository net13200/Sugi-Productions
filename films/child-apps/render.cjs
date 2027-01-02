// node render.cjs still T...   |   node render.cjs FROM TO (frames) -> out/part-FROM.mp4
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),{spawn}=require('child_process');
const mt={html:'text/html',json:'application/json',jpg:'image/jpeg',png:'image/png',svg:'image/svg+xml',woff2:'font/woff2'};
const srv=http.createServer((q,r)=>fs.readFile('.'+q.url.split('?')[0],(e,d)=>{r.writeHead(e?404:200,{'content-type':mt[q.url.split('.').pop()]||'text/plain','cache-control':'max-age=99'});r.end(d)}));
(async()=>{await new Promise(r=>srv.listen(0,r));const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>m.type()=='error'&&!/favicon/.test(m.text()+m.location().url)&&console.log(m.text(),m.location().url));
await p.goto(`http://localhost:${srv.address().port}/film.html`);await p.waitForFunction(()=>window.ready);const a=process.argv.slice(2);
if(a[0]=='still'){for(const t of a.slice(1)){await p.evaluate(t=>draw(t),+t);await p.screenshot({path:`out/s_${(+t).toFixed(2).padStart(6,'0')}.jpg`,type:'jpeg',quality:85})}}
else{const f=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','12','-pix_fmt','yuv420p','-threads','1',`out/part-${a[0].padStart(5,'0')}.mp4`]);
for(let n=+a[0];n<+a[1];n++){await p.evaluate(t=>draw(t*(TL.pace||1)),n/30);const s=await p.screenshot({type:'jpeg',quality:95});if(!f.stdin.write(s))await new Promise(r=>f.stdin.once('drain',r))}f.stdin.end();await new Promise(r=>f.on('close',r));console.log('done',a[0])}
await b.close();srv.close()})();
