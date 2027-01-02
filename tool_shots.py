import io,base64
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
R=['main','more','organized-trips','travel-wallet','marketplace','map','food','place/jerash-roman-city','ai-planner','my-plans','profile','travel-updates','emergency','rewards','jordan-passport','portal-community','social-journal','ai-image-generator','ar-hub','portal-chats']
def sheet(name,ims):
    W,H=430,930; s=Image.new('RGB',(W*4,(H+16)*((len(ims)+3)//4)),'white'); d=ImageDraw.Draw(s)
    for k,(n,b) in enumerate(ims):
        x,y=(k%4)*W,(k//4)*(H+16); s.paste(Image.open(io.BytesIO(b)).convert('RGB').resize((W-4,H)),(x,y+16)); d.text((x+3,y+2),n,fill='black')
    o=io.BytesIO(); s.save(o,'JPEG',quality=70); print('BEGIN_IMG '+name); t=base64.b64encode(o.getvalue()).decode()
    for i in range(0,len(t),4000): print(t[i:i+4000])
    print('END_IMG',flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader'])
    def run(name,theme,lang,routes,out=False,scroll=0):
        c=b.new_context(viewport={'width':430,'height':930}); 
        c.add_init_script(f"localStorage.setItem('flutter.tourathi.theme','\"{theme}\"');localStorage.setItem('flutter.tourathi.language','\"{lang}\"');")
        pg=c.new_page(); ims=[]
        pg.on('pageerror',lambda e:print('PAGEERR',name,str(e)[:300]))
        pg.on('console',lambda m:print('CONSOLE',name,m.text[:300]) if m.type=='error' else None)
        for r in routes:
            pg.goto('about:blank'); pg.goto(f"http://localhost:8080/{'?out=1' if out else ''}#/{r}"); pg.wait_for_timeout(9000 if r in('map','main') else 5500)
            if scroll: pg.mouse.move(200,500); pg.mouse.wheel(0,scroll); pg.wait_for_timeout(1500)
            ims.append((r,pg.screenshot()))
        sheet(name,ims); c.close()
    for lang,theme in (('en','light'),('ar','dark')):
        c=b.new_context(viewport={'width':430,'height':930}); c.add_init_script(f"localStorage.setItem('flutter.tourathi.language','\"{lang}\"');localStorage.setItem('flutter.tourathi.theme','\"{theme}\"');")
        pg=c.new_page(); ims=[]
        pg.on('pageerror',lambda e:print('PAGEERR',str(e)[:300]))
        def snap(n): ims.append((n,pg.screenshot()))
        pg.goto('http://localhost:8080/#/home'); pg.wait_for_timeout(8000); snap('home')
        def go(r,w=5500): pg.goto('about:blank'); pg.goto('http://localhost:8080/#/'+r); pg.wait_for_timeout(w)
        go('notices'); snap('notices'); go('marketplace'); snap('market'); go('marketplace?tab=orders'); snap('orders')
        go('marketplace'); pg.mouse.click(200 if lang=='en' else 230,430); pg.wait_for_timeout(3000); pg.mouse.move(200,500); pg.mouse.wheel(0,2500); pg.wait_for_timeout(1500); snap('product')
        go('seller'); pg.mouse.click(375 if lang=='en' else 55,895); pg.wait_for_timeout(2500); snap('mypage')
        pg.mouse.click(215,435); pg.wait_for_timeout(2500); snap('numbers')
        go('seller'); pg.mouse.click(375 if lang=='en' else 55,895); pg.wait_for_timeout(2500); pg.mouse.click(215,482); pg.wait_for_timeout(2500); snap('codes')
        sheet('new'+lang,ims); c.close()
    b.close()
