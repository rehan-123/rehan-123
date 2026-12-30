"""Draws the project displays. Needs atlas.json (from IT Atlas), ohlc.json and taa.json (from technical-analysis-agent)."""
import json,math,random,asyncio,base64
from playwright.async_api import async_playwright
random.seed(11)
W,H=276,126
F=base64.b64encode(open('fonts/ArchivoVF.ttf','rb').read()).decode()
def svg(w,h,b): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{b}</svg>'
# FastPatch: 600 machines, 594 patched, 6 not. One dot each.
bad=set(random.sample(range(600),6)); b=''
for i in range(600):
    c,r=i%40,i//40; x=13.2+c*6.4; y=12.6+r*7.2
    b+=f'<rect x="{x-1.9:.1f}" y="{y-1.9:.1f}" width="3.8" height="3.8" rx=".7" fill="{"#FFB000" if i in bad else "#35D07F"}" opacity="{1 if i in bad else round(random.uniform(.62,.95),2)}"/>'
D={'fastpatch':svg(W,H,b)}
# IT Atlas: every knowledge page, grouped by area, with the busiest links between areas
d=json.load(open('atlas.json')); L=[l for l in d['lobes'] if l['brain']]; N=d['notes']; ids={l['f']:i for i,l in enumerate(L)}
cnt={}; 
for n in N: cnt[n['f']]=cnt.get(n['f'],0)+1
R=[l for l in L if cnt.get(l['f'])]; pos={}
wt=[5+1.55*math.sqrt(cnt[l['f']])*2 for l in R]; P=[]; sm=0
# share the ring out by size, along the ellipse's real length
th=[i*2*math.pi/2000 for i in range(2001)]; ln=[0]
for i in range(2000): ln.append(ln[-1]+math.hypot(114*(math.cos(th[i+1])-math.cos(th[i])),44*(math.sin(th[i+1])-math.sin(th[i]))))
import bisect
for l,w in zip(R,wt):
    q=(sm+w/2)/sum(wt)*ln[-1]; sm+=w; t=th[min(2000,bisect.bisect(ln,q))]; pos[l['f']]=(138+114*math.sin(t+.35),63-44*math.cos(t+.35))
pair={}
for a,c in d['links']:
    A,B=N[a]['f'],N[c]['f']
    if A in pos and B in pos and A!=B: k=tuple(sorted((A,B))); pair[k]=pair.get(k,0)+1
b=''
for (A,B),w in sorted(pair.items(),key=lambda x:-x[1])[:46]:
    (x1,y1),(x2,y2)=pos[A],pos[B]; b+=f'<path d="M{x1:.1f} {y1:.1f}Q138 63 {x2:.1f} {y2:.1f}" fill="none" stroke="#7FA2FF" stroke-width="{min(1.1,.35+w/90):.2f}" opacity=".38"/>'
tot=0
for l in R:
    x,y=pos[l['f']]; n=cnt[l['f']]; tot+=n
    for k in range(n):
        r=1.55*math.sqrt(k+.4)*(1 if n<90 else .82); t=k*2.39996; b+=f'<circle cx="{x+r*math.cos(t):.1f}" cy="{y+r*math.sin(t):.1f}" r=".95" fill="{l["c"]}"/>'
print('atlas dots',tot,'areas',len(R)); D['atlas']=svg(W,H,b)
# Meridian: sample candles crossing the brass meridian line
o=json.load(open('ohlc.json'))[-58:]; lo=min(x[2] for x in o); hi=max(x[1] for x in o); y=lambda v:112-(v-lo)/(hi-lo)*98; b=''
p=W/len(o); m=41
for g in (30,63,96): b+=f'<path d="M0 {g}H{W}" stroke="#E9EEF5" stroke-width=".5" opacity=".13"/>'
b+=f'<rect x="{m*p-.7:.1f}" y="0" width="1.4" height="{H}" fill="#E8B23A"/>'
for i,(a,h,l,c) in enumerate(o):
    x=i*p+p/2; up=c>=a; col='#E9EEF5' if up else '#6F7E92'; op=1 if i<m else .95
    b+=f'<path d="M{x:.1f} {y(h):.1f}V{y(l):.1f}" stroke="{col}" stroke-width=".8"/><rect x="{x-1.45:.2f}" y="{min(y(a),y(c)):.1f}" width="2.9" height="{max(.9,abs(y(a)-y(c))):.1f}" fill="{col}"/>'
lc=o[m-1][3]; b+=f'<path d="M0 {y(lc):.1f}H{W}" stroke="#E8B23A" stroke-width=".7" stroke-dasharray="2 3" opacity=".8"/><circle cx="{m*p:.1f}" cy="{y(lc):.1f}" r="3.4" fill="#E8B23A"/>'
D['meridian']=svg(W,H,b)
# ecom-autopilot: the repo's own demo result for the KX880 clipper
T=lambda x,y,s,t,f='#FFE9D6',w=500,wd=100,an='start',o=1:f'<text x="{x}" y="{y}" font-size="{s}" fill="{f}" text-anchor="{an}" opacity="{o}" style="font-weight:{w};font-stretch:{wd}%">{t}</text>'
b=T(14,27,12.5,'Cordless clipper',o=.82)+T(12,76,46,'33.7%',w=600,wd=112,f='#FFF4EA')+T(171,76,12.5,'expected margin',o=.82)
b+=f'<rect x="14" y="92" width="{W-28}" height=".8" fill="#FFE9D6" opacity=".35"/><rect x="14" y="102.5" width="9" height="9" fill="#FF7A2B"/>'+T(30,112,13.5,'Rejected: no BIS certificate',f='#FF8A42',w=620)
D['ecom']=svg(W,H,b)
# technical-analysis-agent: strength and direction of its 21 indicators on its own sample data
s=json.load(open('taa.json'))['indicator_suite']; V=[]
for k,v in s.items():
    q=v if isinstance(v,dict) else {}; V.append((str(q.get('signal','')).lower(),float(q.get('strength') or 0)))
H2=49; mx=max(a for _,a in V) or 1; p=W/(len(V)+.6); b=f'<path d="M0 {H2/2}H{W}" stroke="#E9EEF5" stroke-width=".6" opacity=".3"/>'
for i,(q,a) in enumerate(V):
    h=2+a/mx*17; x=p*.8+i*p-3; up='bull' in q or 'buy' in q; dn='bear' in q or 'sell' in q
    b+=f'<rect x="{x:.1f}" y="{(H2/2-h-1) if up else (H2/2+1) if dn else H2/2-1.2:.1f}" width="6" height="{h if up or dn else 2.4:.1f}" fill="{"#F2F5F8" if up else "#7E8B9C"}"/>'
D['taa']=svg(W,H2,b)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=await br.new_page(device_scale_factor=3)
        for k,v in D.items():
            h=int(v.split('height="')[1].split('"')[0]); await pg.set_viewport_size({'width':W,'height':h})
            await pg.set_content(f'<style>@font-face{{font-family:A;src:url(data:font/ttf;base64,{F});font-weight:100 900;font-stretch:62% 125%}}*{{margin:0}}body{{background:#000}}svg{{display:block}}text{{font-family:A}}</style>'+v); await pg.wait_for_timeout(300); await pg.screenshot(path=f'displays/{k}.png')
        await br.close()
asyncio.run(main())
