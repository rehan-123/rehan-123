"""Prints the lettering on the render, lights the displays and cuts the rack into the slices the README links.

python3 compose.py desktop base-desktop.webp 2
python3 compose.py mobile base-mobile.webp 2.5
"""
import asyncio,base64,sys,os
from playwright.async_api import async_playwright
from PIL import Image
from layout import LAY
mode,src,scale=sys.argv[1],sys.argv[2],float(sys.argv[3]); L=LAY[mode]; M=mode=='mobile'
b64=lambda p:base64.b64encode(open(p,'rb').read()).decode()
T=dict(
 fastpatch=('FastPatch','Finds failed Windows updates, names the cause, applies the approved fix and proves it landed.','PowerShell. 600+ machines, 99% success.'),
 cityhome=('City Home','A home screen for Android car stereos, with a start-up film, a live 3D map and controls big enough to use while driving.','Java. Version 5.5.1.'),
 atlas=('IT Atlas','One linked map of IT, from a first help desk ticket to senior sysadmin. Works offline.','Obsidian and HTML. 721 linked pages.'),
 meridian=('Meridian','Decision-first paper trading for Indian equities. It never places a real order.','Python and TypeScript. 1,838 tests passing.'),
 ecom=('ecom-autopilot','Works out whether a product is worth selling in India before any money is spent.','Python and React. 1,105 tests passing.'),
 taa=('technical-analysis-agent','Reads a price chart and shows its reasoning.' if M else 'Explains every chart it reads. 240 tests passing.','Python. 240 tests passing.' if M else ''))
o=[]
for u in L['units']:
    k=u['id']
    if k in T:
        dx,dy,dw,dh=u['disp']; x=L['text'][0]; n,d,s=T[k]
        o.append(f'<img class=g src="data:image/png;base64,{b64(f"displays/{k}.png")}" style="left:{dx}px;top:{u["y"]+dy}px;width:{dw}px;height:{dh}px"><img class=d src="data:image/png;base64,{b64(f"displays/{k}.png")}" style="left:{dx}px;top:{u["y"]+dy}px;width:{dw}px;height:{dh}px">')
        if M: o.append(f'<div class=t style="left:{x}px;top:{u["y"]+16}px;width:{L["W"]-16-x}px"><h2 class="{k}">{n}</h2><p>{d}</p><p class=s>{s}</p></div>')
        else: o.append(f'<div class="t c" style="left:{x}px;top:{u["y"]}px;height:{u["h"]}px;width:{dx-x-28}px"><div><h2 class="{k}">{n}</h2><p>{d}</p>{f"<p class=s>{s}</p>" if s else ""}</div></div>')
hero=('<div class=h style="left:27px;top:224px;width:330px"><b>Advanced System Administrator</b><br>New Delhi, India<p>I keep 200+ Microsoft 365 tenants backed up and build the tools that fix what breaks.</p></div>' if M else
 '<div class=h style="left:53px;top:164px;width:300px"><b>Advanced System Administrator</b><br>New Delhi, India</div><div class=h style="left:495px;top:164px;width:330px"><p>I keep 200+ Microsoft 365 tenants backed up and build the tools that fix what breaks.</p></div>')
css=f'''@font-face{{font-family:A;src:url(data:font/ttf;base64,{b64("fonts/ArchivoVF.ttf")});font-weight:100 900;font-stretch:62% 125%}}
*{{margin:0;box-sizing:border-box}}body{{width:{L["W"]}px;height:{L["H"]}px;position:relative;font-family:A;background:#000;overflow:hidden}}
#r{{position:absolute;inset:0;width:100%;height:100%}}.d,.g{{position:absolute;mix-blend-mode:screen;border-radius:3px}}.g{{filter:blur(9px) brightness(.5);transform:scale(1.03)}}
.t{{position:absolute;color:#BCC5CF}}.c{{display:flex;align-items:center}}
h2{{font-size:{22 if M else 27}px;line-height:1.12;font-weight:620;font-stretch:112%;color:#F1F4F7;letter-spacing:-.005em}}.taa{{font-size:{19 if M else 21}px}}
.t p{{font-size:{14.5 if M else 15.5}px;line-height:{20 if M else 21.5}px;font-weight:430;margin-top:{6 if M else 7}px;text-wrap:pretty}}.t .s{{color:#98A3AF;margin-top:{5 if M else 6}px;font-size:{13 if M else 14}px;line-height:1.3}}
.h{{position:absolute;color:#17191C;font-size:{16 if M else 19}px;line-height:{22 if M else 27}px;font-weight:500}}.h b{{font-weight:680}}.h p{{font-weight:470;{"margin-top:10px;font-size:15px;line-height:20px" if M else "font-size:17.5px;line-height:25px"};text-wrap:balance}}'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=await b.new_page(viewport={'width':L['W'],'height':round(L['H'])},device_scale_factor=scale)
        await pg.set_content(f'<style>{css}</style><img id=r src="data:image/webp;base64,{b64(src)}">{hero}{"".join(o)}'); await pg.wait_for_timeout(900)
        await pg.screenshot(path=f'/tmp/rack_{mode}.png'); await b.close()
asyncio.run(main())
im=Image.open(f'/tmp/rack_{mode}.png').convert('RGB'); os.makedirs('../assets/rack',exist_ok=True); tot=0
cuts=[('hero',0,L['units'][1]['y']+L['units'][1]['h'])]+[(u['id'],u['y'],u['y']+u['h']) for u in L['units'][2:]]
for n,a,c in cuts:
    f=f'../assets/rack/{n}{"-narrow" if M else ""}.webp'; im.crop((0,round(a*scale),im.width,round(c*scale))).save(f,quality=84,method=6); tot+=os.path.getsize(f)
print(im.size,round(tot/1024),'KB')
