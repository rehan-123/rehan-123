"""Renders the bare rack in Blender: python3 rack.py desktop|mobile|avatar out.png samples scale"""
import bpy, sys, os, math, random
from mathutils import Vector
mode,out,spp,scale=sys.argv[1],sys.argv[2],int(sys.argv[3]),float(sys.argv[4])
Y0,Y1=(float(sys.argv[5]),float(sys.argv[6])) if len(sys.argv)>6 else (None,None)
random.seed(4); S=.01
from layout import LAY
L=LAY[mode]; W=L['W']; H=L['H']
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; col=sc.collection
def P(x,y,z=0): return Vector((x*S,-y*S,z*S))
def link(o): col.objects.link(o); return o
# ---------- materials
def mat(name,base,metal=0,rough=.5,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*base,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    for q,v in k.items(): b.inputs[q].default_value=v
    return m
def lin(h):
    h=h.lstrip('#'); f=lambda c:(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4); return tuple(f(int(h[i:i+2],16)/255) for i in(0,2,4))
def brushed(name,base,rough,depth=.10,metal=1):
    m=mat(name,base,metal,rough); t=m.node_tree; b=t.nodes['Principled BSDF']
    tc=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.6,260,1)
    n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=3; n.inputs['Detail'].default_value=5
    t.links.new(tc.outputs['Object'],mp.inputs[0]); t.links.new(mp.outputs[0],n.inputs['Vector'])
    bu=t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=depth; bu.inputs['Distance'].default_value=.004
    t.links.new(n.outputs['Fac'],bu.inputs['Height']); t.links.new(bu.outputs[0],b.inputs['Normal'])
    r=t.nodes.new('ShaderNodeMapRange'); r.inputs[3].default_value=rough-.07; r.inputs[4].default_value=rough+.09
    t.links.new(n.outputs['Fac'],r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Roughness'])
    return m
def beads(name,base,rough):
    m=mat(name,base,1,rough); t=m.node_tree; b=t.nodes['Principled BSDF']; n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=240; n.inputs['Detail'].default_value=2
    tc=t.nodes.new('ShaderNodeTexCoord'); t.links.new(tc.outputs['Object'],n.inputs['Vector'])
    bu=t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.16; bu.inputs['Distance'].default_value=.003; t.links.new(n.outputs['Fac'],bu.inputs['Height']); t.links.new(bu.outputs[0],b.inputs['Normal']); return m
M=dict(
 hero=brushed('hero',L['hero_col'],.35,.2),
 unit=beads('unit',(.036,.040,.046),.44),
 unit2=beads('unit2',(.052,.058,.066),.42),
 blank=beads('blank',(.024,.027,.031),.5),
 letter=brushed('letter',(.012,.013,.015) if L.get('letter_dark') else (.93,.94,.95),.30,.05,0 if L.get('letter_dark') else 1),
 steel=mat('steel',(.62,.64,.66),1,.26), black=mat('black',(.008,.009,.010),0,.42), dark=mat('dark',(.004,.0045,.005),0,.6),
 glass=mat('glass',(.003,.0035,.004),0,.09,**{'Coat Weight':.6,'Coat Roughness':.03}), gold=mat('gold',(.85,.58,.2),1,.28), clip=mat('clip',(.016,.018,.02),.0,.33))
def emit(n,c,s):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=s; return m
M['led']=emit('led',lin('#4CF08E'),7); M['ledoff']=mat('ledoff',(.02,.05,.03),0,.3)
def cable_mat(h):
    return mat('cable'+h,lin(h),0,.38,**{'Coat Weight':.25,'Coat Roughness':.25,'Subsurface Weight':.0})
# ---------- shapes
def rr(x,y,w,h,r,n=6):
    p=[]
    for cx,cy,a in((x+w-r,y+r,-90),(x+w-r,y+h-r,0),(x+r,y+h-r,90),(x+r,y+r,180)):
        for i in range(n+1):
            t=math.radians(a+90*i/n); p.append((cx+r*math.cos(t),cy+r*math.sin(t)))
    return p
def circ(cx,cy,r,n=40): return [(cx+r*math.cos(2*math.pi*i/n),cy+r*math.sin(2*math.pi*i/n)) for i in range(n)]
def plate(outer,holes,z0,z1,m,bev=.8,name='p'):
    """Flat part cut from sheet: an outline with holes, given a thickness and a small bright bevel."""
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=max(.01,(z1-z0)/2-bev)*S; c.bevel_depth=bev*S; c.bevel_resolution=2; c.offset=-bev*S
    for pts in [outer]+holes:
        s=c.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u=True
        for q,(x,y) in zip(s.points,pts): q.co=(x*S,-y*S,0,1)
    o=link(bpy.data.objects.new(name,c)); o.location.z=(z0+z1)/2*S; c.materials.append(m); return o
def screw(x,y,r,z):
    a=random.uniform(0,60)
    hexp=[(x+r*.5*math.cos(math.radians(a+60*i)),y+r*.5*math.sin(math.radians(a+60*i))) for i in range(6)]
    plate(circ(x,y,r),[hexp],z,z+r*.62,M['steel'],r*.13); plate(circ(x,y,r*.6),[],z,z+.5,M['dark'],.05)
    plate(circ(x,y,r*1.5),[],z-.2,z+.7,M['black'],.25)
def tube(pts,r,m,name='cable'):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r*S; c.bevel_resolution=6; c.resolution_u=20
    s=c.splines.new('NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u=True; s.order_u=4
    for q,p in zip(s.points,pts): q.co=(*P(*p),1)
    o=link(bpy.data.objects.new(name,c)); c.materials.append(m); return o
# ---------- build
F=5.0 # faceplate surface
e=L['ear']; sr=L['screw']
back=plate([(-20,-20),(W+20,-20),(W+20,H+20),(-20,H+20)],[],-46,-44,M['dark'],.1)
def jack(x,y,w,h): return rr(x-w/2,y-h/2,w,h,1.1,3)
JW,JH=L['jw'],L['jh']
def socket(x,y,z=F):
    plate(jack(x,y,JW+5,JH+5),[jack(x,y,JW,JH)],z-1,z+1.2,M['black'],.5)
    plate(jack(x,y,JW+1,JH+1),[],z-13,z-12,M['dark'],.1)
    n=8
    for i in range(n): plate([(x-JW*.36+i*JW*.72/(n-1)-.32,y-JH/2),(x-JW*.36+i*JW*.72/(n-1)+.32,y-JH/2),(x-JW*.36+i*JW*.72/(n-1)+.32,y-JH*.12),(x-JW*.36+i*JW*.72/(n-1)-.32,y-JH*.12)],[],z-9,z-8.4,M['gold'],.05)
def led(x,y,on,z=F):
    plate(circ(x,y,L['led'],20),[],z-.4,z+.7,M['led'] if on else M['ledoff'],.25)
def plug(x,y,m,z=F):
    r=L['cab']; plate(jack(x,y,JW-1.2,JH-1.6),[],z-6,z+6,M['clip'],.7)
    plate(rr(x-JW*.36,y-JH*.36,JW*.72,JH*.72,JH*.26,5),[],z+5,z+13,m,1.4); plate(circ(x,y,r*1.32,24),[],z+12,z+18,m,1.0)
for u in L['units']:
    y,h=u['y'],u['h']; g=L['gap']; holes=[]
    if u.get('disp'): dx,dy,dw,dh=u['disp']; holes.append(rr(dx-3,y+dy-3,dw+6,dh+6,5,6))
    for px,py in u.get('ports',[]): holes.append(jack(px,y+py,JW+2,JH+2))
    for v in u.get('vents',[]): holes.append(rr(v[0],y+v[1],v[2],v[3],v[3]/2,6))
    plate(rr(0.6,y+g/2,W-1.2,h-g,L['corner'],4),holes,0,F,M[u['mat']],.9,u['id'])
    for sx in(e/2,W-e/2):
        for sy in((h/2,) if h<L['one'] else (min(20,h*.16)+4,h-min(20,h*.16)-4)): screw(sx if e>20 else (e/2+1 if sx<W/2 else W-e/2-1),y+sy,sr,F)
    if u.get('disp'):
        plate(rr(dx-3.6,y+dy-3.6,dw+7.2,dh+7.2,5.5,6),[rr(dx-.4,y+dy-.4,dw+.8,dh+.8,3,6)],F-3,F+.9,M['black'],.5)
        plate(rr(dx-2,y+dy-2,dw+4,dh+4,3.5,6),[],F-5,F-2.4,M['glass'],.3)
    for i,(px,py) in enumerate(u.get('ports',[])):
        socket(px,y+py); led(px-JW*.30,y+py-JH/2-L['led']*3.4,(px,py) in u.get('lit',[])); led(px+JW*.30,y+py-JH/2-L['led']*3.4,False)
# name, cut from solid aluminium
n=L['name']; fnt=bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts',n['font']))
for tx,ty,s in n['lines']:
    t=bpy.data.curves.new('t','FONT'); t.body=s; t.font=fnt; t.size=n['size']*S; t.space_character=n['track']; t.extrude=2.4*S; t.bevel_depth=.55*S; t.bevel_resolution=2; t.offset=-.35*S; t.resolution_u=10
    o=link(bpy.data.objects.new('t',t)); o.location=P(tx,ty,F+2.7); t.materials.append(M['letter'])
# cables: patch panel port -> swoop left -> bundle -> into the project's own port
B=L['bundle']; r=L['cab']
for k,c in enumerate(L['cables']):
    m=cable_mat(c['col']); (ax,ay)=c['a']; bx,by=c['b'] or (0,0); lx=B['x']+c['lane']*B['step']; zz=F+17+(c['lane']%2)*1.2; dip=c['dip']
    plug(ax,ay,m)
    if c['b'] is None:
        q=ay+c['dip']; tube([(ax,ay,F+12),(ax,ay,F+60),(ax-2,ay+20,F+84),(ax-12,ay+c['dip']*.6,F+76),(ax-60,q+4,F+60),(ax*.42,q+22,F+50),(ax*.1-10,q+48,F+46),(-90,q+92,F+44)],r,m); continue
    plug(bx,by,m)
    J=lambda q=1.2: random.uniform(-q,q)
    ye=by-L['drop']; pts=[(ax,ay,F+12),(ax,ay,F+34),(ax-1,ay+14,F+44),(ax-6,ay+dip*.55,F+40)]
    mid=(ax+lx)/2
    pts+=[(ax-(ax-lx)*.16,dip+ay,F+34),(mid,ay+dip+10,F+30),(lx+(ax-lx)*.16+8,ay+dip+16,F+26),(lx+2,ay+dip+30,zz),(lx,ay+dip+62,zz)]
    y=ay+dip+62
    while y+90<ye-30: y+=70; pts.append((lx+J(),y,zz+J(.6)))
    pts+=[(lx,ye-12,zz),(lx,ye+14,zz),(lx+(bx-lx)*.10,by+L['drop']*.62,zz+6),(lx+(bx-lx)*.62,by+L['drop']*.78,F+38),(bx,by+L['drop']*.42,F+42),(bx,by,F+30),(bx,by,F+12)]
    tube(pts,r,m)
# cable guides
for gy,cnt in L['guides']:
    x0=B['x']-r*2.1; x1=B['x']+(cnt-1)*B['step']+r*2.1; hh=L['guide_h']
    plate(rr(x0-3,gy,x1-x0+6,hh,2.5,5),[],F+16+r*2.6,F+19+r*2.6,M['clip'],.8)
    for xx in(x0-3,x1-1): plate(rr(xx,gy,4,hh,1,3),[],F,F+18+r*2.6,M['clip'],.5)
# ---------- light and camera
def area(x,y,z,sx,sy,p,rx,ry,c=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sx*S; l.size_y=sy*S; l.energy=p; l.color=c
    o=link(bpy.data.objects.new('a',l)); o.location=P(x,y,z); o.rotation_euler=(rx,ry,0); o.visible_camera=False; return o
sun=bpy.data.lights.new('s','SUN'); sun.energy=L['sun']; sun.angle=math.radians(5); so=link(bpy.data.objects.new('s',sun)); so.rotation_euler=(math.radians(-44),math.radians(-30),0); sun.color=(1,.975,.94)
nk=max(1,round(H/420))
for i in range(nk): area(-90,(i+.35)*H/nk,230,60,300,L['key'],0,math.radians(-52),(.93,.97,1))
area(W*.62,-60,260,520,40,L['key']*1.5,math.radians(-28),0,(1,.98,.95))
# only the letters see this card: it gives the cut metal something bright to reflect
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']
# a soft studio: bright band up and to the left, dark below
tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],sp.inputs[0])
ad=nt.nodes.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=-.35; nt.links.new(sp.outputs['X'],ad.inputs[0]); nt.links.new(sp.outputs['Y'],ad.inputs[2])
cr=nt.nodes.new('ShaderNodeValToRGB'); E=cr.color_ramp; E.elements[0].position=.0; E.elements[0].color=(.05,.055,.065,1); E.elements[1].position=1; E.elements[1].color=(.30,.32,.35,1)
for p_,v in((.10,.10),(.30,.62),(.46,1.35),(.58,.55)): q=E.elements.new(p_); q.color=(v*.97,v*.985,v,1)
nt.links.new(ad.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],bg.inputs['Color']); bg.inputs['Strength'].default_value=L['world']
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; co=link(bpy.data.objects.new('c',cam)); sc.camera=co
ya,yb=(Y0,Y1) if Y0 is not None else (0,H)
co.location=P(W/2,(ya+yb)/2,900); cam.clip_end=100; cam.ortho_scale=max(W,yb-ya)*S
rd=sc.render; rd.resolution_x=round(W*scale); rd.resolution_y=round((yb-ya)*scale); rd.resolution_percentage=100; rd.engine='CYCLES'
cy=sc.cycles; cy.samples=spp; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=5; cy.glossy_bounces=3; cy.diffuse_bounces=2; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.02; cy.caustics_reflective=False; cy.caustics_refractive=False
rd.threads_mode='AUTO'; sc.view_settings.view_transform=L.get('view','AgX'); sc.view_settings.look=L['look']; sc.view_settings.exposure=L['exp']; rd.image_settings.file_format='PNG'; rd.filepath=out
bpy.ops.render.render(write_still=True)
