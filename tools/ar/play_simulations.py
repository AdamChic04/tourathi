"""Plays every simulation from start to end in headless Chrome, every second one in Arabic, and lists errors.

Usage: python -X utf8 tools/ar/play_simulations.py [ids]     without ids all of them, two at a time, about fifteen minutes. With more at once the laptop's graphics card gives up; it tests the pages, not AR on a phone
"""
import sys,json,http.server,threading,functools,subprocess,tempfile,time,shutil,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import build_app_demo as b
os.chdir(b.ROOT); P=tempfile.mkdtemp().replace('\\','/')+'/'
sites=[i for i in json.load(open('assets/ar_demo/sites.json',encoding='utf8')) if not sys.argv[1:] or i['id'] in sys.argv[1:]]; cat={e['id']:e for e in json.load(open('assets/ar/catalog.json',encoding='utf8'))['experiences']}
t=b.page(); names=[]
for n,i in enumerate(sites):
    ar=n%2==1; f=i['id']+('-ar' if ar else '')+'.html'; open(P+f,'w',encoding='utf8').write(b.filled(t,i,cat[i['id']],ar=ar)); names.append(f)
open(P+'host.html','w',encoding='utf8').write('''<!doctype html><meta charset=utf8><body><script>
const names=%s, out=[]; let next=0;
async function one(){ while(next<names.length){ const f=names[next++], r={f,topics:[],errors:[],phases:[]}; const e=document.createElement('iframe'); e.style.cssText='width:372px;height:826px;border:0;position:absolute;left:'+(names.indexOf(f)%%8)*60+'px;top:0'; e.src=f; document.body.append(e);
 await new Promise(k=>e.onload=k); const w=e.contentWindow; w.addEventListener('error',x=>r.errors.push(String(x.message))); w.addEventListener('unhandledrejection',x=>r.errors.push(String(x.reason))); const t0=performance.now(); let ended=0;
 while(performance.now()-t0<150000){ await new Promise(k=>setTimeout(k,60)); let s; try{ s=w.eval('({topic,phase,part:!!look.part,playing:tour===run&&tour>0,lost:gl.isContextLost()})') }catch(x){ r.errors.push(String(x)); break }
  const key=s.part?'part':s.topic; if(r.topics.at(-1)!==key) r.topics.push(key); if(r.phases.at(-1)!==s.phase) r.phases.push(s.phase); if(s.lost){r.errors.push('context lost');break} if(s.phase==='aligned'&&!s.playing){ if(++ended>3) break } }
 try{ r.pixels=w.eval(`(()=>{draw(); const p=new Uint8Array(4*gl.drawingBufferWidth*8); let c=0; for(let k=1;k<10;k++){ gl.readPixels(0,Math.floor(gl.drawingBufferHeight*k/10),gl.drawingBufferWidth,8,gl.RGBA,gl.UNSIGNED_BYTE,p); for(let q=3;q<p.length;q+=4) if(p[q]>200) c++ } return c})()`); r.gl=w.eval('gl.getError()') }catch(x){ r.errors.push(String(x)) }
 r.seconds=Math.round((performance.now()-t0)/1000); r.width=[w.document.documentElement.scrollWidth,w.innerWidth]; out.push(r); e.remove(); await fetch('/log',{method:'POST',body:JSON.stringify(r)}); } }
Promise.all(Array.from({length:2},one)).then(()=>fetch('/end',{method:'POST',body:'x'}));
</script>'''%json.dumps(names))
res=[]; end=threading.Event()
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
    def do_POST(s):
        d=s.rfile.read(int(s.headers['Content-Length'])); s.send_response(204); s.end_headers()
        if s.path=='/log': res.append(json.loads(d))
        else: end.set()
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=P)); threading.Thread(target=srv.serve_forever,daemon=True).start()
tmp=tempfile.mkdtemp(); c=subprocess.Popen([str(b.CHROME) if hasattr(b,'CHROME') else 'C:/Program Files/Google/Chrome/Application/chrome.exe','--headless=new','--user-data-dir='+tmp,'--window-size=1000,900','--no-first-run','--disable-background-timer-throttling','--disable-renderer-backgrounding',f'http://127.0.0.1:{srv.server_port}/host.html'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
end.wait(2400); c.terminate(); c.wait(20); time.sleep(1); shutil.rmtree(tmp,ignore_errors=True)
shutil.rmtree(P,ignore_errors=True)
from collections import Counter
print(len(res),'of',len(names),'played; with errors:',[(r['f'],r['errors'][:2]) for r in res if r['errors'] or r.get('gl')])
print(Counter(' > '.join(r['topics']) for r in res)); print('ended',sum(r['phases'][-1:]==['aligned'] for r in res),'least pixels',sorted((r.get('pixels'),r['f']) for r in res)[:4],'seconds',min(r['seconds'] for r in res),max(r['seconds'] for r in res),'sideways overflow',[r['f'] for r in res if r['width'][0]>r['width'][1]])
