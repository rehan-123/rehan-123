"""One rack unit is 81 on desktop, the true 19-inch proportion at 880 wide."""
C=dict(fastpatch='#12B565',cityhome='#C9163A',atlas='#2459F5',meridian='#EFAE1C',ecom='#F0641A',taa='#D3D9E0')
ORDER=['fastpatch','cityhome','atlas','meridian','ecom','taa']
LOOK=dict(hero_col=(.80,.81,.82),letter_dark=True,view='Standard',look='None',exp=-.28,sun=3.2,world=.8,key=55)
def cables(units,lit,dip,step):
    out=[]
    for i,k in enumerate(ORDER):
        u=next(q for q in units if q['id']==k); px,py=u['ports'][0]; j=5-i
        out.append(dict(col=C[k],a=lit[j],b=(px,u['y']+py),dip=dip+j*step,lane=j))
    return out
def desktop():
    U=81; W=880; units=[]
    ports=[(132+i*27+(16 if i>11 else 0),U*3+47) for i in range(24)]; lit=[ports[i] for i in (3,7,11,14,18,22)]
    units.append(dict(id='hero',y=0,h=U*4,mat='hero',ports=ports,lit=lit)); units.append(dict(id='blank',y=U*4,h=U,mat='blank')); y=U*5
    for k,hu in zip(ORDER,(2,3,2,2,2,1)):
        h=U*hu; w=368 if k=='cityhome' else 276; dh=h-36 if hu>1 else h-32; p=(142,h/2+(0 if hu>1 else 2))
        units.append(dict(id=k,y=y,h=h,mat='unit2' if k=='cityhome' else 'unit',disp=(W-44-w,(h-dh)/2,w,dh),ports=[p],lit=[p])); y+=h
    g=[u['y'] for u in units[2:]]
    return dict(LOOK,W=W,H=y,units=units,ear=34,screw=6.4,gap=2.2,corner=2.5,one=100,jw=17,jh=14,led=1.25,cab=3.5,
      name=dict(font='name.ttf',size=141,track=.985,lines=[(44,132,'Rehan Khan')]),bundle=dict(x=52,step=8.8),drop=26,cables=cables(units,lit,30,8),
      guides=[(g[0]+6,6),(g[1]+8,5),(g[2]+8,4),(g[3]+8,3),(g[4]+8,2)],guide_h=13,text=(172,24))
def mobile():
    W=376; units=[]
    ports=[(38+i*27.2,348) for i in range(12)]; lit=[ports[i] for i in (1,3,5,7,9,11)]
    units.append(dict(id='hero',y=0,h=384,mat='hero',ports=ports,lit=lit)); units.append(dict(id='blank',y=384,h=66,mat='blank')); y=450
    dw=264
    for k in ORDER:
        dh=round(dw*(9/16 if k=='cityhome' else 49/276 if k=='taa' else 126/276)); top={'fastpatch':146,'cityhome':146,'atlas':146,'meridian':126,'ecom':146,'taa':126}[k]; h=top+dh+18; p=(77,30)
        units.append(dict(id=k,y=y,h=h,mat='unit2' if k=='cityhome' else 'unit',disp=(W-16-dw,top,dw,dh),ports=[p],lit=[p])); y+=h
    g=[u['y'] for u in units[2:]]
    return dict(LOOK,key=30,world=.7,W=W,H=y,units=units,ear=16,screw=4.4,gap=2,corner=2.5,one=70,jw=14,jh=12,led=1.1,cab=2.45,
      name=dict(font='name.ttf',size=112,track=.985,lines=[(20,104,'Rehan'),(20,202,'Khan')]),bundle=dict(x=25,step=6.1),drop=20,cables=cables(units,lit,20,6.4),
      guides=[(g[0]+1,6)]+[(g[i]+4,6-i) for i in range(1,5)],guide_h=9,text=(96,0))
LAY=dict(desktop=desktop(),mobile=mobile())
def avatar():
    W=500; ports=[(112+i*55.2,352) for i in range(6)]
    cab=[dict(col=C[k],a=ports[5-i],b=None,dip=34+(5-i)*17,lane=5-i) for i,k in enumerate(ORDER)]
    return dict(LOOK,W=W,H=W,units=[dict(id='hero',y=-40,h=580,mat='hero',ports=[(x,y+40) for x,y in ports],lit=[(x,y+40) for x,y in ports])],ear=-60,screw=1,gap=0,corner=2,one=0,jw=33,jh=28,led=2.2,cab=7.4,
      name=dict(font='name.ttf',size=262,track=.93,lines=[(66,268,'RK')]),bundle=dict(x=-60,step=1),drop=20,cables=cab,guides=[],guide_h=9,text=(0,0))
LAY['avatar']=avatar()
