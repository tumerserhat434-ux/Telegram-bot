'use strict';
// ---- Araç fiziği: katı gövde + ışınlı süspansiyon + tekerlek kayması + çamura batma ----
const VDEF={
  tir:{ad:'Tır Çekici',node:'tir_body',mass:8600,com:[0,1.05,.35],I:[17000,19000,4200],box:[[0,-.05,1.25,3.1,.5,3.0]],
    w:[],k:235e3,c:19e3,tq:2300,gears:[13.2,8.6,5.9,4.2,3.0,2.15,1.55,1.15],rev:[12.5,7],fin:4.3,idle:620,max:2150,kind:'truck',
    seat:[.58,.7,1.52],eye:[.58,2.5,1.62],door:[1.9,2.25],exh:[[1.0,3.75,.5],[-1.0,3.75,.5]],paint:'#b3261e',tank:420,hitch:[0,1.24,-1.72],steer:.6,cam:[14,4.4],engZ:2},
  dorse:{ad:'Dorse',node:'dorse_body',mass:5200,com:[0,1.0,-.9],I:[52000,54000,5200],box:[[0,0,1.25,5.5,.95,1.45]],
    w:[[1.0,-2.4,.52,'','wheel_truck'],[1.0,-3.7,.52,'','wheel_truck'],[1.0,-5.0,.52,'','wheel_truck']],k:235e3,c:19e3,kind:'trailer',paint:'#24456b',pin:[0,1.24,4.45],deck:{y:1.375,hw:1.25,z0:-5.45,z1:5.35}},
  kamyon:{ad:'Damperli Kamyon',node:'kamyon_sasi',mass:9800,com:[0,1.1,.1],I:[23000,25000,5200],box:[[0,-.15,1.25,3.75,.5,2.9]],
    w:[[1.02,2.35,.52,'s',null],[.93,-1.5,.52,'d',null],[.93,-2.8,.52,'d',null]],k:270e3,c:22e3,tq:1750,gears:[13.2,8.6,5.9,4.2,3.0,2.15,1.55,1.15],rev:[12.5,7],fin:4.4,idle:640,max:2200,kind:'truck',
    seat:[.58,.75,2.12],eye:[.58,2.51,2.13],door:[1.9,2.85],exh:[[.95,.6,-.3]],paint:'#d9a013',tank:360,steer:.6,cam:[13,4.2],bed:1,engZ:2.6},
  fork:{ad:'Forklift',node:'fork_body',mass:3900,com:[0,.52,-.25],I:[2600,2900,1300],box:[[0,-.1,.58,1.25,.3,2.1]],
    w:[[.5,.75,.36,'d','wheel_forkF'],[.48,-.85,.28,'r','wheel_forkR']],k:150e3,c:11e3,kind:'hydro',vmax:4.6,F:16000,idle:750,max:2300,seat:[0,.15,-.44],eye:[0,1.85,-.45],door:[1.05,-.1],exh:[[.3,1.0,-1.4]],paint:'#e08a12',tank:40,steer:1.15,cam:[5.6,2.5],engZ:-.8},
  exc:{ad:'Ekskavatör',node:'exc_body',mass:21500,com:[0,1.0,-.2],I:[52000,56000,30000],box:[[0,0,1.42,1.9,.3,2.9]],
    w:[[1.12,1.2,.42,'d',null],[1.12,0,.42,'d',null],[1.12,-1.2,.42,'d',null]],k:420e3,c:52e3,kind:'track',vmax:2.9,F:215000,idle:800,max:1900,seat:[.87,.12,-.14],eye:[.87,2.55,.05],door:[2.1,.3],exh:[[-.6,2.65,-1.5]],paint:'#d9820f',tank:300,cam:[12.5,5.4],engZ:-1.4}
};
// yük ağırlaştıkça tırın çıkabildiği hız düşer; güçlü tır daha az yavaşlar (km/s)
const azamiHiz=(v,ton=(v.bed?v.mass-v.mass0:v.trailer?.cargoM||0)/1000)=>v.d.hiz?(v==Vehs[0]&&Teker.s?.w.pat?.5:1)*v.d.hiz*(v.bed?1-.60*Math.min(1.25,ton/v.d.tas)**.78:1-.36*Math.min(1.25,ton/v.d.tas))*(ton>v.d.tas?Math.max(.25,1-(ton/v.d.tas-1)*.45):1)*(1+.35*((v.boost||1)-1))*(v.yav??1):85;
const LAYF={head:2,brake:3,sigL:4,sigR:5,rev:6,dash:7,beacon:8};
const Vehs=[];const G9=9.81;
class Vehicle{
  constructor(id,type,P,wheelsP,scene){const d=this.d=VDEF[type];this.id=id;this.type=type;this.ad=d.ad;
    this.pos=V3();this.q=new THREE.Quaternion();this.v=V3();this.w=V3();this.R=new THREE.Matrix3();this.mass0=d.mass;this.mass=d.mass;this.com=V3(...d.com);this.I=V3(...d.I);this.F=V3();this.T=V3();
    this.mat=uberMat({paint:d.paint});this.mat.u.uMud.value=.12;this.wmat=uberMat({paint:d.paint});this.wmat.u=this.wmat.u;this.root=new THREE.Group();scene.add(this.root);this.n={};
    const m=P[d.node].clone(true);m.position.set(0,0,0);this.root.add(m);m.traverse(o=>{this.n[o.name]=o;if(o.isMesh){if(o.name.endsWith('_glass')){o.material=MATS.glass;o.castShadow=false;o.renderOrder=3}else{o.material=this.mat;o.castShadow=o.receiveShadow=true}}});
    if(type=='kamyon'||type=='yardim'){const c=this.icn=P.kamyon_body.clone(true);this.root.add(c);c.traverse(o=>{this.n[o.name]=o;if(o.isMesh)o.name.endsWith('_glass')?(o.material=MATS.glass,o.renderOrder=3):o.material=this.mat})}
    this.rest={};for(const k in this.n)this.rest[k]={p:this.n[k].position.clone(),q:this.n[k].quaternion.clone()};
    this.tekerKur(wheelsP);if(type=='dorse')Dorse.kur(this);
    // girdiler
    this.thr=0;this.brk=0;this.steer=0;this.steerT=0;this.gear=0;this.sel='N';this.park=true;this.on=false;this.crank=0;this.rpm=0;this.load=0;this.fuel=d.tank||0;this.dmg=0;this.mud=.12;this.diff=false;this.awd=false;this.lights=0;this.haz=false;this.sigT=0;this.sleep=0;this.occupied=false;this.trailer=null;this.cargoM=0;this.boost=1;this.tyre=0;this.shiftT=0;this.air=8;this.doorA=0;this.impact=0;this.bump=0;this.spin=0;this.water=0;this.tilt=0;
    if(type=='fork')this.f={lift:.0,tilt:0,vl:0,vt:0,pal:null};if(type=='exc')this.b={slew:0,boom:-.62,stick:1.75,buck:.75,vs:0,v1:0,v2:0,v3:0,fill:0,cap:1.3,t:'',walk:true};if(type=='kamyon')this.bed={a:0,v:0,fill:0,cap:14,t:'cakil'};
    this.wp=wheelsP;Vehs.push(this)}
  tekerKur(wheelsP){const d=this.d,type=this.type;this.wh=[];const nW=d.w.length*2;for(const[x,z,r,f,nm]of d.w)for(const s of[1,-1]){const w={x:x*s,z,r,f,s:s,om:0,ang:0,st:0,comp:0,N:0,slip:0,skid:0,sink:0,mud:0,surf:0,water:0,mesh:null,roll:Math.random()*6,contact:false,drv:f.includes('d'),stF:f.includes('s')?1:f.includes('y')?.62:f.includes('r')?-1:0};
      if(nm){const g=new THREE.Group(),mm=wheelsP[nm].clone();mm.position.set(0,0,0);mm.material=this.wmat;mm.castShadow=mm.receiveShadow=true;g.add(mm);w.mesh=g;w.sp=mm;if(nm!='wheel_truck')Lastik.giydir(this,mm,nm,r);if(s<0)mm.rotation.y=PI;w.par=this.root;w.par.add(g)}this.wh.push(w)}
    this.nW=nW;this.Iw=d.kind=='track'?60:(d.w[0]?.[2]||.52)**2*(type=='fork'?60:170);}
  place(x,z,a){this.q.setFromAxisAngle(_v1.set(0,1,0),a);this.R.setFromMatrix4(_m1.makeRotationFromQuaternion(this.q));const h=groundH(x,z);this.pos.copy(this.com).applyMatrix3(this.R).add(_v1.set(x,h+.05,z));this.v.set(0,0,0);this.w.set(0,0,0);for(const w of this.wh)w.om=0;this.sleep=0}
  toW(l,o){return o.copy(l).sub(this.com).applyMatrix3(this.R).add(this.pos)}
  toL(p,o){const e=this.R.elements,x=p.x-this.pos.x,y=p.y-this.pos.y,z=p.z-this.pos.z;return o.set(e[0]*x+e[1]*y+e[2]*z,e[3]*x+e[4]*y+e[5]*z,e[6]*x+e[7]*y+e[8]*z).add(this.com)}
  get fwd(){const e=this.R.elements;return _f.set(e[6],e[7],e[8])}
  get speed(){const e=this.R.elements;return this.v.x*e[6]+this.v.y*e[7]+this.v.z*e[8]}
  invI(t,o){const e=this.R.elements,I=this.I,ms=this.mass/this.mass0,a=(e[0]*t.x+e[1]*t.y+e[2]*t.z)/(I.x*ms),b=(e[3]*t.x+e[4]*t.y+e[5]*t.z)/(I.y*ms),c=(e[6]*t.x+e[7]*t.y+e[8]*t.z)/(I.z*ms);return o.set(e[0]*a+e[3]*b+e[6]*c,e[1]*a+e[4]*b+e[7]*c,e[2]*a+e[5]*b+e[8]*c)}
  addF(fx,fy,fz,rx,ry,rz){this.F.x+=fx;this.F.y+=fy;this.F.z+=fz;this.T.x+=ry*fz-rz*fy;this.T.y+=rz*fx-rx*fz;this.T.z+=rx*fy-ry*fx}
  impulse(ix,iy,iz,rx,ry,rz){const m=1/this.mass;this.v.x+=ix*m;this.v.y+=iy*m;this.v.z+=iz*m;this.invI(_i1.set(ry*iz-rz*iy,rz*ix-rx*iz,rx*iy-ry*ix),_i2);this.w.add(_i2);if(this.sleep>1)this.sleep=0}
  invMassAt(nx,ny,nz,rx,ry,rz){this.invI(_i1.set(ry*nz-rz*ny,rz*nx-rx*nz,rx*ny-ry*nx),_i2);return 1/this.mass+(_i2.y*rz-_i2.z*ry)*nx+(_i2.z*rx-_i2.x*rz)*ny+(_i2.x*ry-_i2.y*rx)*nz}
  velAt(rx,ry,rz,o){const v=this.v,w=this.w;return o.set(v.x+w.y*rz-w.z*ry,v.y+w.z*rx-w.x*rz,v.z+w.x*ry-w.y*rx)}
  get asleep(){return this.sleep>1.2}
  // motor + şanzıman (kare başına)
  drive(dt){Agir.merkez(this,dt);const d=this.d,al=this.low?DUSUK:1;const occ=this.occupied;if(!occ&&d.kind!='trailer'){this.thr=0;this.steerT=0;this.brk=this.kum?0:this.park?1:.6}
    if(this.crank>0){this.crank-=dt;this.rpm=170+45*Math.sin(this.crank*38);if(this.crank<=0){if(this.fuel>0&&!Ariza.tutmadi(this)){this.on=true;this.rpm=d.idle*1.55}else this.rpm=0}}
    if(!this.on&&this.crank<=0)this.rpm=Math.max(0,this.rpm-dt*1100);
    const sr=(this.type=='fork'?2.4:1.35)/(1+Math.abs(this.speed)*.06);this.steer=toward(this.steer,this.steerT,sr*dt*(this.steerT==0?1.6:1));
    if(d.kind=='trailer')return;
    if(this.on){const L=this.fuel;this.fuel=Math.max(0,this.fuel-dt*(d.kind=='truck'?.0035+.03*this.load*(this.rpm/2000)*(this.awd?1.08:1):.004));if(L>0&&this.fuel<=0){this.on=false;G.msg(d.kind=='truck'?'Yakıt bitti! Menüdeki Servis bölümünden mobil yakıt iste':'Yakıt bitti!','kotu')}}
    const tr=this.on?this.thr:0;
    if(d.kind=='truck'){let om=0,n=0;for(const w of this.wh)if(w.drv||(this.awd&&w.stF)){om+=w.om;n++}om/=n;const dir=this.sel=='D'?1:this.sel=='R'?-1:0;this.shiftT-=dt;
      const G_=dir<0?d.rev:d.gears;this.gear=clamp(this.gear,0,G_.length-1);let ratio=G_[this.gear]*d.fin*al,wr=Math.max(0,om*dir)*ratio*9.549;
      if(dir>0&&this.shiftT<=0){const up=1350+tr*420,dn=880+tr*120;const ust=G_[this.gear+1]*d.fin*al,M=(this.mass+(this.trailer?.mass||0))*G9,dik=this.R.elements[7]+.035;/* zeminin direnci: çekiş kuvvetinden hızlanmaya harcanan çıkarılır. Vites değişirken tır çamurda duracaksa büyütme */const iv=(Math.abs(this.speed)-(this.hz0??0))/Math.max(dt,1e-3);this.drn=damp(this.drn||0,clamp(Math.abs(this.dT||0)/d.w[1][2]-M/G9*iv,0,M*.6),3,dt);const vs=al>1?.22:.45,kay=this.drn/M*G9*vs<Math.abs(this.speed)*.7&&d.tq*this.boost*(this.guc||1)*ust*.80/d.w[1][2]>this.drn;
        if(wr>up&&kay&&this.gear<G_.length-1&&this.avgSlip<.35&&/* patinajda vites büyütme: aracın kendi hızı da yetmeli */Math.abs(this.speed)/d.w[1][2]*ratio*9.549>up*.75&&(tr<.5||wr>d.max*1.02||d.tq*this.boost*(this.guc||1)*ust*.88/d.w[1][2]>M*dik)){this.gear++;this.shiftT=al>1?.32:.55;Snd.shift(this)}else if(this.gear>0&&(wr<dn||/* patinajda küçült: teker yavaş döner, kazmaz */this.avgSlip>.8&&Math.abs(this.speed)/d.w[1][2]*ratio*9.549<dn*.8)){this.gear--;this.shiftT=.35;Snd.shift(this)}ratio=G_[this.gear]*d.fin*al}
      if(dir<0&&this.gear>0&&wr<800)this.gear=0;
      if(this.on){let tgt=dir?Math.max(d.idle+tr*620*(wr<1100?1-wr/1100:0),wr):d.idle+tr*(d.max-d.idle);if(this.shiftT>.2)tgt=Math.max(d.idle,tgt*.72);this.rpm=damp(this.rpm,Math.min(tgt,d.max*1.04),dir?7:5,dt)}
      const r=this.rpm/d.max,cv=clamp(.55+1.5*r-1.15*r*r,.2,1),lim=clamp((d.max*1.08-Math.max(this.rpm,wr))/(d.max*.08));let tq=dir*tr*cv*lim*d.tq*this.boost*(this.guc||1)*ratio*.88;if(this.shiftT>.15)tq*=.12;{const h=(this.low?Math.min(DUSUK_HIZ,azamiHiz(this)):azamiHiz(this))/3.6;tq*=clamp((h-Math.abs(this.speed))/(h*.1)+.04);if(this.bed){/* yüklü kamyon: kalkışta gücü yerinde, hızlandıkça ağırlığı hissedilir; yokuş aşağı motor freni sınırı aşırtmaz */const s=Math.abs(this.speed),yk=Math.min(1.3,(this.mass-this.mass0)/1000/(d.tas||20));tq*=lerp(1,1/(1+1.35*yk),sstep(1.5,7,s));if(s>h*1.03&&yk>.15)tq-=dir*this.mass*G9*.09*d.w[1][2]*clamp((s-h*1.03)/(h*.12))}}if(tr<.03&&this.on&&dir)tq-=Math.sign(om)*Math.min(Math.abs(om)*600,ratio*150);
      this.hz0=Math.abs(this.speed);this.dT=tq;this.dN=n;this.load=damp(this.load,this.on?clamp(tr*(this.shiftT>.15?.2:1),0,1):0,9,dt)}
    else{const act=this.vn?Vinc.is_(this):this.f?Math.abs(this.f.vl)+Math.abs(this.f.vt):this.b?Math.min(1,Math.abs(this.b.va||0)+Math.abs(this.b.vb||0)+Math.abs(this.b.vs||0)*.5+Math.abs(this.b.v1||0)+Math.abs(this.b.v2||0)+Math.abs(this.b.v3||0)):0;if(this.on)this.rpm=damp(this.rpm,d.idle+(d.max-d.idle)*Math.max(tr*.95,act*.6),4,dt);this.load=damp(this.load,this.on?Math.max(tr*.8,act*.7):0,6,dt)}
    if(occ&&this.brk>.3&&this.air>5)this.air-=dt*.15;if(this.on)this.air=Math.min(9.5,this.air+dt*.35)}
  // alt adım kuvvetleri
  forces(dt){W.pileOn=this.type=='exc';const d=this.d,e=this.R.elements,F=this.F.set(0,-G9*this.mass,0),T=this.T.set(0,0,0),nW=this.nW,Ux=e[3],Uy=e[4],Uz=e[5],Fx=e[6],Fy=e[7],Fz=e[8];
    const s0=this.mass0*G9/(nW*d.k),dir=this.sel=='D'?1:this.sel=='R'?-1:0;let sumO=0,nO=0,sl=0;const drvAll=this.awd;
    this.water=0;
    for(const w of this.wh){const lx=w.x-this.com.x,ly=w.r-this.com.y,lz=w.z-this.com.z;let rx=e[0]*lx+e[3]*ly+e[6]*lz,ry=e[1]*lx+e[4]*ly+e[7]*lz,rz=e[2]*lx+e[5]*ly+e[8]*lz;const X=this.pos.x+rx,Y=this.pos.y+ry,Z=this.pos.z+rz;
      const g=ground(X,Z);{const o=g.surf==0?1:0;w.tK=g.surf==3?0:ss_(.12,.62,_d[5]);w.tY=Math.max(_d[6],0)*o;w.tM=g.surf==3?0:Math.max(-_d[6],0);w.tA=Math.max(_d[7],0)*o}let gh=g.h;w.mud=g.mud;w.surf=g.surf;w.water=g.water;w.sb=g.sb;w.det=g.det;w.bir=clamp(g.sb*9);const base=g.base,df=g.h-g.base;const k=w.r*.42,h1=yuzH(X+Fx*k,Z+Fz*k),h2=yuzH(X-Fx*k,Z-Fz*k);let eL=0,eF=0;
      // lastiğin eni: iç ve dış kenarının altındaki zemin. Kanal duvarı tekeri kaldırır ve kanalın içine iter
      if(g.surf!=3){const tw=w.drv||d.kind=='trailer'?.25:.15,L1=yuzH(X+e[0]*tw,Z+e[2]*tw)+Deform.get(X+e[0]*tw,Z+e[2]*tw),L2=yuzH(X-e[0]*tw,Z-e[2]*tw)+Deform.get(X-e[0]*tw,Z-e[2]*tw);gh=Math.max(gh*.5+(L1+L2)*.25,h1+df-.09*w.r,h2+df-.09*w.r);eL=clamp((L1-L2)/(2*tw)-e[1],-1.1,1.1);eF=clamp((h1-h2)/(2*k)-Fy,-.7,.7)}if(w.dl)gh-=w.dl;
      const uy=Math.max(Uy,.35),s=(gh+w.r-Y)/uy;let c=s+s0;w.ham=clamp(c,-.1,s0+.3);if(w.eq)c-=Math.min(w.eq,c*.8);
      this.water=Math.max(this.water,w.water);
      const ang=w.stF*this.steer*d.steer*(1+.06*w.s*Math.sign(this.steer))||0;w.st=ang;
      if(c<=0||Uy<.05){w.contact=false;w.N=0;w.comp=damp(w.comp,-.2,8,dt);w.skid*=.95;const Td=w.drv||(drvAll&&w.stF)?this.dT/this.dN:0;w.om+=dt*(d.kind=='truck'?(Td||0):0)/this.Iw;w.om*=1-dt*(.3+this.brk*8);w.om=clamp(w.om,-70,70);if(w.drv){sumO+=w.om;nO++}continue}
      w.contact=true;rx-=Ux*w.r;ry-=Uy*w.r;rz-=Uz*w.r;const vc=this.velAt(rx,ry,rz,_c1),vu=vc.x*Ux+vc.y*Uy+vc.z*Uz;
      if(c>s0+.24)c+=(c-s0-.24)*3;let N=Math.max(0,d.k*c-d.c*vu*(vu<0?1:1.25));N=Math.min(N,d.k*.9);if(-vu>.9)this.bump=Math.max(this.bump,Math.min(1,(-vu-.7)*.5));w.comp=damp(w.comp,clamp(s,-.24,.26),30,dt);w.N=N;
      {w.fF=-eF*N*.45;w.fL=0;const l=-eL*N*(d.kind=='truck'||d.kind=='trailer'?.40:.2),f=-eF*N*.45;this.addF(Ux*N+e[0]*l+Fx*f,Uy*N,Uz*N+e[2]*l+Fz*f,rx,ry,rz)}
      // zemin normali
      const E=.7;let nx=-(h1-h2)/(2*k)*Fx,nz=-(h1-h2)/(2*k)*Fz;const sx=e[0],sz=e[2],l1=macroH(X+sx*E,Z+sz*E),l2=macroH(X-sx*E,Z-sz*E);nx-=(l1-l2)/(2*E)*sx;nz-=(l1-l2)/(2*E)*sz;if(g.surf==3){nx=nz=0}const nl=1/Math.hypot(nx,1,nz);const Nx=nx*nl,Ny=nl,Nz=nz*nl;
      const cs=Math.cos(ang),sn=Math.sin(ang);let ax=Fx*cs+e[0]*sn,ay=Fy*cs+e[1]*sn,az=Fz*cs+e[2]*sn;const dn=ax*Nx+ay*Ny+az*Nz;ax-=Nx*dn;ay-=Ny*dn;az-=Nz*dn;const al=1/Math.hypot(ax,ay,az);ax*=al;ay*=al;az*=al;const bx=Ny*az-Nz*ay,by=Nz*ax-Nx*az,bz=Nx*ay-Ny*ax;
      const vl=vc.x*ax+vc.y*ay+vc.z*az,vt=vc.x*bx+vc.y*by+vc.z*bz;
      const depth=clamp(-df,0,.65),m=w.mud;let mu=g.surf==3?.75:g.surf==1?.82:g.surf==0?lerp(.82,.60,m):lerp(.68,.52,m);mu=yolMu(mu,w,X,Z,this.zinc);mu-=.07*W.wet+.10*Hava.kr*(this.zinc?.3:1);if(w.water>.05)mu*=.9;mu+=this.tyre*(.05+.1*m)-(this.bkL||0)*(.1+.14*m);
      if(this.cekT>0)mu*=3;if(this.tut>1&&(w.drv||drvAll&&w.stF))mu*=this.tut;if(this.bat)mu*=this.bat.h&&this.awd&&this.diff?.85:.42;if(w.pat)mu*=.72;const spinv=Math.abs(w.om*w.r-vl);mu*=1-.16*clamp(spinv/5)*(1-.4*this.tyre);let duv=0;/* derine inen teker sıvı çamurda tutunamaz, kendi kazdığı çukurun duvarına yaslanır */if(depth>.16&&g.surf!=3){mu*=1-.22*clamp((depth-.18)/.4)*(1-.45*this.tyre);const yn=Math.abs(vl)>.12?Math.sign(vl):Math.sign(w.om)||1,ah=Deform.get(X+Fx*w.r*yn,Z+Fz*w.r*yn);duv=clamp(ah-df-.18,0,.45)}
      const mS=Math.max(80,N/G9),C=.32*mS/dt;const R=w.r;let Td=0,drives=w.drv||(drvAll&&w.stF);
      if(d.kind=='truck'){if(drives)Td=this.dT/this.dN}else if(d.kind=='hydro'&&this.on&&this.thr>.02&&dir){Td=clamp((dir*this.thr*d.vmax/R-w.om)*this.Iw*14,-1,1);Td=0;const n=this.wh.filter(q=>q.drv).length;Td=clamp((dir*this.thr*d.vmax-w.om*R)*d.F*1.2,-d.F,d.F)/n*R}
      else if(d.kind=='track'&&this.on){const tg=clamp(dir*this.thr-w.s*this.steer*.75,-1,1)*d.vmax*(this.b.walk||UI.klv?1:0);Td=clamp((tg-w.om*R)*d.F*2.2,-d.F,d.F)/6*R}
      let om=(w.om+dt/this.Iw*(Td+C*vl*R))/(1+dt*C*R*R/this.Iw);
      // fren + yuvarlanma + çamur direnci
      const dor=(d.kind=='trailer'?.6:1)/(this.tut||1)/* öndeki dingiller çamuru sıkıştırdı, dorse izden gider */,crr=.011+m*.03*dor+(g.surf==0?(d.kind=='trailer'?.035:.095)*ss_(.55,1,m)*(1+Math.min(1,Math.abs(vl)*.09)):0)+Math.min(.035,w.sb*.10)*dor+dor*depth*(d.kind=='truck'||d.kind=='trailer'?.21-.05*this.tyre:.25)+(g.surf==2?.02:0)+dor*(w.tM*.040+w.tY*.010+w.tK*.012)+duv*.32+(w.pat?.10:0)+(w.water>.1?Math.min(.12,w.water*.12):0);
      const Bt=(d.kind=='truck'||d.kind=='trailer'?.85*(this.bkF||1):.9)*N*R,br=(this.park&&!this.kum?1:0)*(d.kind=='truck'?.8:1)+(this.kum?0:this.brk)*(d.kind=='track'?0:1)+(d.kind!='truck'&&d.kind!='trailer'&&(this.thr<.02||!dir)?(d.kind=='track'?(Math.abs(this.steer)>.05?0:1):.35):0);
      om=toward(om,0,dt*(Math.min(1.2,br)*Bt+crr*N*R)/(this.Iw+C*R*R*dt));
      let fl=C*(om*R-vl),ft=-(d.kind=='track'?.1:m>.4?.2:.3)*mS/dt*vt;const mx=mu*N,tot=Math.hypot(fl,ft);w.skid=0;if(tot>mx){const q=mx/tot;fl*=q;ft*=q;w.skid=clamp((tot/mx-1)*.5+Math.abs(vt)*.25+spinv*.12);om=w.om+dt/this.Iw*(Td-fl*R);const o2=toward(om,0,dt*(Math.min(1.2,br)*Bt+crr*N*R*.5)/this.Iw);om=br>.1||Math.abs(om)<1?o2:om}
      w.om=clamp(om,-65,65);w.slip=w.om*R-vl;if(drives){sumO+=w.om;nO++;sl+=Math.abs(w.slip)}
      // roll direnci gövdeye
      const rr=crr*.55*N*clamp(vl*3,-1,1);
      this.addF(ax*(fl-rr)+bx*ft,ay*(fl-rr)+by*ft,az*(fl-rr)+bz*ft,rx,ry+ .32*w.r,rz);
      w.cx=X-Ux*w.r;w.cy=gh;w.cz=Z-Uz*w.r;w.vl=vl;w.vt=vt}
    this.avgSlip=nO?sl/nO:0;
    if(d.kind=='truck'&&nO){const av=sumO/nO,k=this.diff?.6:.08;for(const w of this.wh)if(w.drv||(drvAll&&w.stF))w.om+=(av-w.om)*k}
    const sp=this.v.length();F.addScaledVector(this.v,-(this.water>.3?900:18)-sp*4.2);
    // nehrin akıntısı: suya giren yan yüzey kadar iter, yağmurda sel güçlenir
    if(this.water>.22&&Dunya.akinti(this.pos.x,this.pos.z,_ak)){const v=2.5*(1+.55*W.rain)*_ak[2],vx=_ak[0]*v-this.v.x,vz=_ak[1]*v-this.v.z,yan=Math.abs(_ak[0]*Fz-_ak[1]*Fx),A=Math.min(this.water,1.3)*(d.box[0][3]*2*yan+2.4*(1-yan)),f=560*A*Math.hypot(vx,vz);this.addF(vx*f,0,vz*f,0,-.6,0);this.aki=f*v}else this.aki=0;
    // batağa gömülü tekerin tutuşu: yayılı çapa, aşılınca kayar
    if(this.bat){const b=this.bat,M=(this.mass+(this.trailer?.mass||0))*(b.h&&this.awd&&this.diff?.9:sp>1.5?6.2+Math.min(5,sp*.35):3.4)*(this.yedT>0?.35:1),X=this.pos.x-b.ax,Z=this.pos.z-b.az,q=Math.hypot(X,Z);if(q>1e-4){const f=M*Math.min(1,q/.14)/q;this.addF(-X*f-this.v.x*this.mass*3,0,-Z*f-this.v.z*this.mass*3,0,-.5,0);if(q>.14){b.ax=this.pos.x-X/q*.14;b.az=this.pos.z-Z/q*.14}}}
    // dingiller oynar: çukura düşen teker yükünü yitirmez, makaslar yükü sağ-sol ve arka iki dingil arasında paylaştırır
    if(d.kind=='truck'||d.kind=='trailer'){let g=0,m=0;for(const w of this.wh)if(w.stF<=0){g+=w.ham||0;m++}g/=m||1;const k=Math.min(1,dt*9);for(let i=0;i<nW;i+=2){const a=this.wh[i],b=this.wh[i+1],o=((a.ham||0)+(b.ham||0))/2,f=a.stF>0,y=f?0:clamp((o-g)*.6,-.1,.1),q=clamp(((a.ham||0)-(b.ham||0))/2*(f?.35:.5),-.085,.085);a.eq=(a.eq||0)+(y+q-(a.eq||0))*k;b.eq=(b.eq||0)+(y-q-(b.eq||0))*k}}
    // karın: kanal derinleşince yolun kabarık ortası dingil kovanına dayanır, taşıt yükünün bir kısmı ortaya biner ve çamuru sürükler
    this.kar=0;if((d.kind=='truck'||d.kind=='trailer')&&1)for(let i=0;i<nW;i+=2){const a=this.wh[i],b=this.wh[i+1];if(!a.contact||!b.contact||a.surf==3)continue;const X=(a.cx+b.cx)/2,Z=(a.cz+b.cz)/2,p=yuzH(X,Z)+Deform.get(X,Z)-((a.cy+b.cy)/2+a.r-.20);a.kr=p;if(p<=0)continue;const n=Math.min(p*2.2,.35)*(a.N+b.N),vf=this.v.x*Fx+this.v.z*Fz;this.kar=Math.max(this.kar,p);const f=-n*.62*clamp(vf*2.5,-1,1);this.addF(Fx*f+Ux*n*.25,Uy*n*.25,Fz*f+Uz*n*.25,X-this.pos.x,(a.cy+b.cy)/2+.3-this.pos.y,Z-this.pos.z)}
    // şasi-zemin teması
    for(const b of d.box)for(let i=0;i<8;i++){const x=b[0]+(i&1?1:-1)*b[2],z=b[1]+(i&2?1:-1)*b[3],y=i&4?b[5]:b[4];this.pt(x,y,z,dt)}}
  pt(x,y,z,dt){const e=this.R.elements;x-=this.com.x;y-=this.com.y;z-=this.com.z;const rx=e[0]*x+e[3]*y+e[6]*z,ry=e[1]*x+e[4]*y+e[7]*z,rz=e[2]*x+e[5]*y+e[8]*z,X=this.pos.x+rx,Y=this.pos.y+ry,Z=this.pos.z+rz,m=macroH(X,Z);if(Y>m+.6&&!W.plats.length)return;const p=(Y>m+3.6?m:W.rivDist(X,Z)>40?yuzH(X,Z)+Deform.get(X,Z)-.06:groundH(X,Z))-Y;if(p<=0)return;const v=this.velAt(rx,ry,rz,_c1);const k=this.mass*70,c=this.mass*7,N=clamp(k*p-c*v.y,0,this.mass*60);const vh=Math.hypot(v.x,v.z)||1,f=Math.min(.5*N,vh*this.mass*3)/vh;this.addF(-v.x*f,N,-v.z*f,rx,ry,rz);if(v.y<-2.2){this.hit(-v.y*.5);Hasar.yat(this,x+this.com.x,y+this.com.y,z+this.com.z,-v.y*.7)}}
  hit(s){this.impact=Math.max(this.impact,s);if(this.d.kind!='trailer')this.dmg=Math.min(1,this.dmg+Math.max(0,s-1.2)*.011+Math.max(0,s-5)**2*.0015);G.cargoShock?.(this,s)}
  integV(dt){this.v.addScaledVector(this.F,dt/this.mass);this.invI(this.T,_i2);this.w.addScaledVector(_i2,dt);this.w.multiplyScalar(1-.35*dt);const w=this.w.length();if(w>5)this.w.multiplyScalar(5/w)}
  integP(dt){this.pos.addScaledVector(this.v,dt);const w=this.w,q=this.q,hx=w.x*dt*.5,hy=w.y*dt*.5,hz=w.z*dt*.5,{x,y,z,w:s}=q;q.set(x+hx*s+hy*z-hz*y,y+hy*s+hz*x-hx*z,z+hz*s+hx*y-hy*x,s-hx*x-hy*y-hz*z).normalize();this.R.setFromMatrix4(_m1.makeRotationFromQuaternion(q));
    const still=this.v.lengthSq()<.006&&this.w.lengthSq()<.002&&(this.park||this.brk>.5||this.thr<.02)&&!(this.occupied&&(this.thr>.02||Math.abs(this.steer)>.05&&this.d.kind=='track'));this.sleep=still?this.sleep+dt:0}
}
// zeminin geometrisi (tekerlek izleri hariç): çizilen yüzeyle aynı
// yol türüne göre tutunma: asfalt sıkı, taş oynak, kum gevşek, kar kaygan, yer yer çıplak buz. Zincir karı ve buzu yener
function yolMu(mu,w,X,Z,zn){if(w.tA)mu=lerp(mu,.92,w.tA);if(w.tY)mu=lerp(mu,.75,w.tY);if(w.tM)mu=lerp(mu,.54,w.tM);if(w.tK){const b=w.bz=w.tK*buzY(X,Z);mu=lerp(mu,lerp(zn?.70:.42,zn?.52:.21,b),w.tK)}else w.bz=0;return mu}
const buzY=(x,z)=>ss_(.25,.6,SN(x*.13+SN(z*.11)*2)*SN(z*.12+SN(x*.09)*2)),_ak=[0,0,0];
const yuzH=(x,z)=>macroH(x,z)+detailH(x,z,dataAt(x,z));
const _f=V3(),_i1=V3(),_i2=V3(),_c1=V3(),_c2=V3(),_h1=V3(),_h2=V3();
// 2B kutu-kutu / kutu-daire çarpışması
function boxOf(v,b,o){const e=v.R.elements;let sx=e[6],sz=e[8];const l=1/Math.max(.2,Math.hypot(sx,sz));sx*=l;sz*=l;const p=v.toW(_c2.set(b[0],1,b[1]),_c2);o.x=p.x;o.z=p.z;o.y=p.y;o.s=sx;o.c=sz;o.hw=b[2];o.hl=b[3];return o}
function sat(a,b,out){const ax=[[a.c,-a.s],[a.s,a.c],[b.c,-b.s],[b.s,b.c]],dx=b.x-a.x,dz=b.z-a.z;let best=1e9;for(const[nx,nz]of ax){const ra=a.hw*Math.abs(a.c*nx-a.s*nz)+a.hl*Math.abs(a.s*nx+a.c*nz),rb=b.hw*Math.abs(b.c*nx-b.s*nz)+b.hl*Math.abs(b.s*nx+b.c*nz),d=dx*nx+dz*nz,p=ra+rb-Math.abs(d);if(p<=0)return false;if(p<best){best=p;const s=d>0?-1:1;out.nx=nx*s;out.nz=nz*s}}out.p=best;
  // temas noktası: b'nin a'ya en yakın köşesi / a'nınki
  let px=0,pz=0,n=0;const inn=(q,x,z)=>{const u=x-q.x,w=z-q.z;return Math.abs(u*q.c-w*q.s)<=q.hw+.05&&Math.abs(u*q.s+w*q.c)<=q.hl+.05};for(const[q,o]of[[a,b],[b,a]])for(let i=0;i<4;i++){const u=(i&1?1:-1)*q.hw,w=(i&2?1:-1)*q.hl,x=q.x+u*q.c+w*q.s,z=q.z-u*q.s+w*q.c;if(inn(o,x,z)){px+=x;pz+=z;n++}}
  out.x=n?px/n:(a.x+b.x)/2;out.z=n?pz/n:(a.z+b.z)/2;return true}
const _ba={},_bb={},_o={},_nr=[];
function resolve(v,o,u){const U=u&&u.uzak?null:u;const rx=o.x-v.pos.x,rz=o.z-v.pos.z,ry=-.2;const a=v.velAt(rx,ry,rz,_c1);let vx=a.x,vz=a.z,im=v.invMassAt(o.nx,0,o.nz,rx,ry,rz),r2x,r2z;if(u){r2x=o.x-u.pos.x;r2z=o.z-u.pos.z;const b=u.velAt(r2x,ry,r2z,_c2);vx-=b.x;vz-=b.z;im+=u.invMassAt(o.nx,0,o.nz,r2x,ry,r2z)}
  const vn=vx*o.nx+vz*o.nz;let j=0;if(vn<0){j=-1.05*vn/im;const tx=-o.nz,tz=o.nx,vt=vx*tx+vz*tz,jt=clamp(-vt/im,-.3*j,.3*j);const ix=o.nx*j+tx*jt,iz=o.nz*j+tz*jt;v.impulse(ix,0,iz,rx,ry,rz);if(U)u.impulse(-ix,0,-iz,r2x,ry,r2z);if(-vn>.5){v.hit(-vn);if(U)u.hit(-vn*.6);Hasar.carp(v,o,u,-vn)}}
  const k=Math.min(.25,Math.max(0,o.p-.02)*.4);if(u){const t=v.mass+u.mass;v.pos.x+=o.nx*k*u.mass/t;v.pos.z+=o.nz*k*u.mass/t;if(U){u.pos.x-=o.nx*k*v.mass/t;u.pos.z-=o.nz*k*v.mass/t}}else{v.pos.x+=o.nx*k;v.pos.z+=o.nz*k}}
function collide(){for(const v of Vehs){if(v.uzak||v.asleep&&!(G.ag&&Vehs.some(u=>u.uzak&&!u.asleep&&u.pos.distanceToSquared(v.pos)<260)))continue;for(const b of v.d.box){const A=boxOf(v,b,_ba),R=Math.hypot(b[2],b[3]);Col.near(A.x,A.z,R,_nr);for(const c of _nr){if(c.y1!=null&&A.y-1>c.y1)continue;
        if(c.r){const dx=c.x-A.x,dz=c.z-A.z,u=dx*A.c-dz*A.s,w=dx*A.s+dz*A.c,cu=clamp(u,-A.hw,A.hw),cw=clamp(w,-A.hl,A.hl);let ex=cu-u,ez=cw-w,d=Math.hypot(ex,ez);if(d>=c.r)continue;if(d<1e-3){const pu=A.hw-Math.abs(u),pw=A.hl-Math.abs(w);if(pu<pw){ex=-Math.sign(u);ez=0;d=-pu}else{ex=0;ez=-Math.sign(w);d=-pw}}else{ex/=d;ez/=d}_o.nx=ex*A.c+ez*A.s;_o.nz=-ex*A.s+ez*A.c;_o.p=c.r-d;_o.x=A.x+cu*A.c+cw*A.s;_o.z=A.z-cu*A.s+cw*A.c;_o.uz=1;resolve(v,_o)}
        else if(sat(A,c,_o)){_o.uz=c.y1==null||c.y1>A.y+1.2?1:0;resolve(v,_o)}}
      for(const u of Vehs){if(u==v||u.trailer==v||v.trailer==u||(!u.uzak&&(v.asleep||u.asleep==v.asleep&&Vehs.indexOf(u)<Vehs.indexOf(v))))continue;const D=u.pos.x-v.pos.x,E=u.pos.z-v.pos.z,uz=D*D+E*E>260;/* odaya girince iç içe görünen araçlar, bir kez ayrılana kadar birbirini itmez */if(u.kisi&&!(u.ayr||(u.ayr=new WeakSet())).has(v)){if(!uz&&v.d.box.some(a=>{const A2=boxOf(v,a,{});return u.d.box.some(b=>sat(A2,boxOf(u,b,{}),{}))}))continue;u.ayr.add(v)}if(uz)continue;for(const b2 of u.d.box){const B=boxOf(u,b2,_bb);if(Math.abs(B.y-A.y)<2.2&&sat(A,B,_o)){_o.uz=0;resolve(v,_o,u)}}}}}}
// beşinci teker (çekici-dorse) bağlantısı
const _M=new THREE.Matrix3(),_r1=V3(),_r2=V3();
function hitch(a,b,dt){a.toW(_h1.set(...a.d.hitch),_h1);b.toW(_h2.set(...b.d.pin),_h2);const e=_c2.subVectors(_h2,_h1);if(!(e.lengthSq()<16)){/* dorse uzakta kaldıysa çekilmez, arkaya yanaştırılır */arkaya(a,b);return}const r1=_r1.subVectors(_h1,a.pos),r2=_r2.subVectors(_h2,b.pos);
  const v1=a.velAt(r1.x,r1.y,r1.z,_v3),v2=b.velAt(r2.x,r2.y,r2.z,_v4),B=.12/dt,rhs=[-(v2.x-v1.x)-e.x*B,-(v2.y-v1.y)-e.y*B,-(v2.z-v1.z)-e.z*B];
  // etkin kütle matrisi
  const K=[];for(let c=0;c<3;c++){const n=[+(c==0),+(c==1),+(c==2)];let o=[n[0]*(1/a.mass+1/b.mass),n[1]*(1/a.mass+1/b.mass),n[2]*(1/a.mass+1/b.mass)];for(const[s,r]of[[a,r1],[b,r2]]){s.invI(_i1.set(r.y*n[2]-r.z*n[1],r.z*n[0]-r.x*n[2],r.x*n[1]-r.y*n[0]),_i2);o[0]+=_i2.y*r.z-_i2.z*r.y;o[1]+=_i2.z*r.x-_i2.x*r.z;o[2]+=_i2.x*r.y-_i2.y*r.x}K.push(o)}
  _M.set(K[0][0],K[1][0],K[2][0],K[0][1],K[1][1],K[2][1],K[0][2],K[1][2],K[2][2]).invert();const J=_v1.set(...rhs).applyMatrix3(_M),jx=J.x,jy=J.y,jz=J.z;b.impulse(jx,jy,jz,r2.x,r2.y,r2.z);a.impulse(-jx,-jy,-jz,r1.x,r1.y,r1.z);
  // yalpa kilidi ve makaslama sınırı
  const A=a.R.elements,E=b.R.elements;const sinR=-(A[3]*E[0]+A[4]*E[1]+A[5]*E[2]);const fx=E[6],fy=E[7],fz=E[8],wr=(b.w.x-a.w.x)*fx+(b.w.y-a.w.y)*fy+(b.w.z-a.w.z)*fz;const t=clamp((-sinR*-1*3.2e5)-wr*4.5e4,-1.6e5,1.6e5)*dt;const yaw=A[6]*E[0]+A[8]*E[2],cy=A[6]*E[6]+A[8]*E[8];
  const tq=(s,x,y,z)=>{s.invI(_i1.set(x,y,z),_i2);s.w.add(_i2)};tq(b,fx*t,fy*t,fz*t);tq(a,-fx*t,-fy*t,-fz*t);
  if(cy<.12){const k=(.12-cy)*4e5*Math.sign(yaw)*dt;tq(a,0,-k,0);tq(b,0,k,0)}
  const wy=(b.w.y-a.w.y),ky=-wy*9000*dt;tq(b,0,ky,0);tq(a,0,-ky,0)}
function arkaya(a,b){const f=a.fwd,y=Math.atan2(f.x,f.z),p=a.toW(_v2.set(0,0,-6.17),_v3);b.place(p.x,p.z,y);b.acc?.set?.(0,0,0);b.lv?.set?.(0,0,0);for(const w of b.wh){w.comp=0;w.kc=0}}
// Fizik bozulursa (konum haritadan çıkar, sayı olmaktan çıkar, yerin dibine düşer) araç son sağlam yerine konur: oyun donmaz
function saglam(v,h){const L=v.v.lengthSq();if(L>2025)v.v.multiplyScalar(45/Math.sqrt(L));const p=v.pos,K=WS/2+120;
  if(Number.isFinite(p.x+p.y+p.z+v.v.x+v.v.y+v.v.z+v.w.x+v.w.y+v.w.z+v.q.x+v.q.w)&&Math.abs(p.x)<K&&Math.abs(p.z)<K&&p.y<900&&p.y>-60){v.iT=(v.iT||0)-h;if(v.iT<0){v.iT=.5;if(p.y<macroH(p.x,p.z)-9)return kurtar(v);if(v.R.elements[4]>.8&&v.wh.some(w=>w.contact)){const f=v.fwd;(v.iyi||=[0,0,0]).splice(0,3,p.x,p.z,Math.atan2(f.x,f.z))}}return}
  kurtar(v)}
function kurtar(v){const c=v.type=='dorse'&&Vehs.find(u=>u.trailer==v),t=c||v,i=t.iyi||v.iyi||[SITES.depo.x-9,SITES.depo.z+4,-PI/2];t.pos.set(i[0],0,i[1]);t.w.set(0,0,0);t.place(...i);for(const w of t.wh){w.comp=0;w.kc=0}t.bat=null;if(t.trailer)arkaya(t,t.trailer);console.warn('fizik kurtarma',v.id||v.type)}
let physT=0;const HZ=120;
function physics(dt){physT=Math.min(physT+dt,.1);const h=1/HZ;for(const v of Vehs)if(!v.uzak)v.drive(dt);let n=0;
  while(physT>=h&&n<10){physT-=h;n++;for(const v of Vehs){if(v.uzak||v.vn)continue;if(v.trailer){const a=v,b=v.trailer;b.brk=a.kum?0:a.brk;b.park=a.park&&!a.kum;if(a.asleep!=b.asleep||(a.occupied&&a.thr>.02))a.sleep=b.sleep=0}if(v.asleep){if(v.occupied&&(v.thr>.02&&!v.park||v.d.kind=='track'&&Math.abs(v.steer)>.05))v.sleep=0;else continue}v.forces(h);v.integV(h)}
    if(G.winch)G.winchForce(h);if(G.ag)G.ag.cekme(h);
    for(const v of Vehs)if(v.trailer&&!v.asleep&&!v.uzak)hitch(v,v.trailer,h);
    collide();for(const v of Vehs)if(!v.asleep&&!v.uzak){v.integP(h);saglam(v,h)}}
  // çamur izleri + görsel efektler
  for(const v of Vehs)if(!v.asleep)wheelFx(v,dt)}
const MUDC=[.095,.066,.044],WATC=[.42,.46,.47],BIRC=[.19,.150,.112],DUST=[.5,.42,.32];
const SULU=[.120,.088,.060],MUDK=[.086,.062,.042];
// Tekerin savurduğu çamur. Lastik sırtına yapışan topaklar arkadan kopup teğet yönünde uçar, taban altından ezilen sulu çamur iki yana fışkırır, hızda kahverengi zerre bulutu kalır.
// Miktar çamurun yumuşaklığına, birikintiye ve tekerin dönüş hızına bağlıdır; true dönerse kuru toz çıkmaz
const KUMK=[.42,.33,.21],KARK=[.72,.76,.82];
function sacilim(v,w,dt,m,sp){const kr=w.tK>.4,km=w.tM>.4,MUDK=kr?KARK:km?KUMK:MUDK0,MUDC=MUDK,SULU=kr?KARK:km?KUMK:SULU0,BIRC=kr?KARK:km?KUMK:BIRC0;m=Math.max(m*(1-w.tA*.85)*(1-w.tY*.6),w.tM*.36,w.tK*.34);const su=clamp(Math.max((w.sb||0)*6,w.bir||0)),S=clamp(Math.max(m*1.5-.14,su*.95)),h=Math.abs(w.om*w.r),av=Math.abs(w.vl);if(S<.06||h+av<.9)return false;
  const e=v.R.elements,dr=Math.sign(w.om)||1,y=w.x<0?-1:1,by=v.d.kind=='fork'||v.type=='fork'?.5:1,k=S*by*(G.q=='dusuk'?.55:1)*(v==G.veh||v==G.veh?.trailer?1:.6),kac=n=>Math.floor(n+Math.random()),X=w.cx,Y=w.cy,Z=w.cz,V=v.v;
  // arkaya savrulan topaklar: tekerle birlikte gider, dönüş hızı kadar geriye ve yukarı kopar
  for(let n=kac(dt*k*(8+Math.min(95,h*7+sp*13)));n>0;n--){const a=.28+Math.random()*.80,u=(.42+Math.random()*.58)*Math.min(10.5,1.6+h*.62+sp*.35),c=-dr*Math.cos(a)*u,yn=rnd(.55)+y*Math.random()*.7,s=Math.random()<su*.45;
    const p=Particles.emit(s?2:1+Math.random()*.7,X-e[6]*dr*w.r*.72+e[0]*rnd(.20),Y+w.r*(.10+Math.random()*.45),Z-e[8]*dr*w.r*.72+e[2]*rnd(.20),V.x*.92+e[6]*c+e[0]*yn,Math.sin(a)*u+.5,V.z*.92+e[8]*c+e[2]*yn,s?.018+Math.random()**2*.05:.026+Math.random()**3*.120,1.9,s?BIRC:Math.random()<.5?MUDK:MUDC,s?.7:1,0,1,.12);p.gy=Y-.06}
  // taban altından yanlara: çoğu dışarı doğru, hız arttıkça yelpaze açılır
  if(av>.7)for(let n=kac(dt*k*(6+Math.min(85,av*11)));n>0;n--){const d=Math.random()<.74?y:-y,q=(.35+Math.random()*.75)*(1.1+Math.min(4.2,av*.42)),s=Math.random()<.25+su*.5;
    const p=Particles.emit(s?2:1+Math.random()*.7,X+e[0]*d*.24+rnd(.12),Y+.05+(w.sb||0),Z+e[2]*d*.24+rnd(.12),V.x*(.25+Math.random()*.3)+e[0]*d*q,.7+Math.random()*(1+Math.min(3.1,av*.36)),V.z*(.25+Math.random()*.3)+e[2]*d*q,s?.018+Math.random()**2*.06:.022+Math.random()**3*.095,1.6,s?BIRC:MUDK,s?.7:1,s?.03:0,1,.2);p.gy=Y-.06}
  // çamur perdeleri: dönen tekerin arkasında ve ezilen kanalın iki yanında
  for(let n=kac(dt*k*Math.min(23,h*2.3+sp*3));n>0;n--){const a=.35+Math.random()*.6,u=(.5+Math.random()*.55)*Math.min(9.5,2+h*.68+sp*.36),c=-dr*Math.cos(a)*u,q=rnd(.35)+y*Math.random()*.6;const p=Particles.emit(3,X-e[6]*dr*w.r*.75+e[0]*rnd(.12),Y+w.r*(.15+Math.random()*.3),Z-e[8]*dr*w.r*.75+e[2]*rnd(.12),V.x*.9+e[6]*c+e[0]*q,Math.sin(a)*u+.4,V.z*.9+e[8]*c+e[2]*q,.17+Math.random()*.15+Math.min(.12,sp*.02),.65+Math.random()*.45,Math.random()<su*.25?SULU:MUDK,1,.42+Math.min(.4,h*.05),.9,.25);p.gy=Y-.3}
  if(av>1)for(let n=kac(dt*k*Math.min(30,av*4.4));n>0;n--){const d=Math.random()<.76?y:-y,q=(.5+Math.random()*.7)*(1.5+Math.min(4.4,av*.5));const p=Particles.emit(3,X+e[0]*d*.28+e[6]*rnd(.25),Y+.10+(w.sb||0),Z+e[2]*d*.28+e[8]*rnd(.25),V.x*.35+e[0]*d*q,1.2+Math.random()*(1.2+Math.min(3,av*.36)),V.z*.35+e[2]*d*q,.17+Math.random()*.15,.6+Math.random()*.4,Math.random()<.1+su*.3?SULU:MUDK,1,.5+Math.min(.5,av*.06),.95,.3);p.gy=Y-.3}
  // zerre bulutu
  if(Math.random()<dt*k*Math.min(13,(h+sp)*1.1))Particles.emit(0,X-e[6]*dr*.35,Y+.22,Z-e[8]*dr*.35,V.x*.45+rnd(.5)+e[0]*y*.6,.7+Math.random()*.8,V.z*.45+rnd(.5)+e[2]*y*.6,.26,.85,BIRC,.20,1.15,.16,.8);return true}
const MUDK0=MUDK,SULU0=SULU,BIRC0=BIRC;
function wheelFx(v,dt){let sk=0,mu=0,spin=0;for(const w of v.wh){if(!w.contact)continue;const m=w.mud,sp=Math.abs(w.slip);sk=Math.max(sk,w.skid);mu=Math.max(mu,m);if(w.drv)spin=Math.max(spin,sp);const mv=Math.abs(w.vl)+sp;
      if(w.surf!=3&&mv>.03){const wide=w.r*(v.type=='tir'||v.type=='kamyon'?w.drv?.62:.34:v.type=='exc'?.7:.4),agr=clamp(w.N/26000,.3,1.9),m=Math.max(w.mud*(1-w.tA*.9)*(1-w.tY*.6),w.tM*.40,w.tK*.32),kd=Math.max(0,-w.det),dp=clamp((m*(.05+.10*m)+W.wet*.012)*agr*(1-.35*clamp(kd/.4))+m*Math.min(sp,6)*.022+.006,0,Math.max(.1,.70-kd));const e=v.R.elements,st=Math.min(3,1+(Math.abs(w.vl)*dt/.25|0));for(let i=0;i<st;i++){const k=(i/st)*w.vl*dt;Deform.press(w.cx-e[6]*k,w.cz-e[8]*k,wide,dp,clamp(dt*(4+mv*2.2),0,.8),m>.12?Math.min(.2,dp*.45):0)}
        /* her geçişte kanal biraz daha derinleşir: yumuşaklık ve yük kadar */if(m>.3&&Math.abs(w.vl)>.1){w.gc=(w.gc||0)+Math.abs(w.vl)*dt*m*m*.010*agr;if(w.gc>.005){const cur=-Deform.get(w.cx,w.cz);if(cur<.40*m&&cur+kd<.66)Deform.press(w.cx,w.cz,wide,Math.min(.42*m,cur+w.gc+.004),1,Math.min(.16,cur*.4));w.gc=0}}
        /* karın yolun ortasını sıyırır */if(w.s>0&&w.kr>.02&&Math.abs(w.vl)>.1){const mx=w.cx-e[0]*w.x,mz=w.cz-e[2]*w.x;Deform.press(mx,mz,.36,Math.min(.5,-Deform.get(mx,mz)+w.kr*.5),.5,0)}
        /* boşa dönen teker toprağı söker: kaymanın hızı, çamurun yumuşaklığı ve tekere binen yük kadar, durmadan derinleşir */
        const yum=w.surf==1?0:clamp(m*1.25-.18),cek=w.drv||v.awd&&w.stF;if(cek&&sp>.9&&yum>.02){w.kz=(w.kz||0)+dt*yum*.006*Math.min(5,sp-.6)*clamp(w.N/24000,.4,1.6)/(1+Math.abs(w.vl)*1.5);if(w.kz>.007){const cur=-Deform.get(w.cx,w.cz),son=Math.min(.62*clamp(yum*1.25),.76-kd);if(cur<son)Deform.press(w.cx,w.cz,wide,Math.min(son,cur+w.kz+.004),1,Math.min(.24,cur*.5));w.kz=0}}}
      if(w.water>.06&&mv>.8){for(let i=0;i<2;i++)if(Math.random()<dt*22*Math.min(2,mv*.35))Particles.emit(2,w.cx+rnd(.4),suY(w.cx,w.cz)+.05,w.cz+rnd(.4),v.v.x*.45+rnd(1.6),1+Math.random()*Math.min(4,mv*.6),v.v.z*.45+rnd(1.6),.03+Math.random()*.08,1.1,WATC,.55,.05,1,.2);if(Math.random()<dt*7)Particles.emit(0,w.cx,suY(w.cx,w.cz)+.2,w.cz,rnd(.6)+v.v.x*.3,.7,rnd(.6)+v.v.z*.3,.35,.8,WATC,.22,.9,.1,.8)}
      else if(sacilim(v,w,dt,m,sp));
      else if(m<.3&&W.wet<.25&&mv>3.5&&Math.random()<dt*7*(.35-m)*3)Particles.emit(0,w.cx,w.cy+.15,w.cz,rnd(.5)+v.v.x*.25,.35+Math.random()*.4,rnd(.5)+v.v.z*.25,.35,2.2,DUST,.2,1.15,-.01,.9)}
  v.skid=damp(v.skid||0,sk,10,dt);v.mudUnder=damp(v.mudUnder||0,mu,6,dt);v.spin=damp(v.spin,spin,10,dt);const s=v.v.length();if(mu>.2&&!(v.wh[0].tK>.5))v.mud=Math.min(1,v.mud+dt*mu*(.0007*Math.min(9,s)+.0016*Math.min(6,spin))*(1.25-v.mud));{let sb=0;for(const w of v.wh)if(w.contact)sb=Math.max(sb,w.sb||0,w.water||0);v.su=toward(v.su||0,sb>.03&&s>.4?1:0,dt*(sb>.03?.6:.012))}/* derin su çamurun gevşeğini alır, şiddetli yağmur üstünü yıkar; asıl temizlik yıkamada */if(v.water>.35&&s>.5&&v.mud>.35)v.mud=Math.max(.35,v.mud-dt*.012);if(W.rain>.3&&v.mud>.4)v.mud=Math.max(.4,v.mud-dt*.0005)}
const rnd=k=>(Math.random()-.5)*2*k;
// görsel güncelleme
// kir ve ıslaklık bölgeleri araca göre: ters dönüşüm ve dingil yerleri bütün kaplamalarına verilir
function kirli(v){const M=v.tm??=new THREE.Matrix4();if(!v.tz||v.tzW!=v.wh){v.tzW=v.wh;const z=[];for(const w of v.wh)if(!z.some(q=>Math.abs(q[0]-w.z)<.3))z.push([w.z,w.r]);v.tz=[0,1,2,3].map(i=>new THREE.Vector2(...(z[i]||[0,0])));}M.compose(v.root.position,v.root.quaternion,_v3.setScalar(1)).invert();for(const m of[v.mat,v.wmat,v.fm,v.fw,v.dm])if(m){m.u.uTm.value=M;m.u.uTz.value=v.tz;m.u.uSu.value=v.su||0}}
function syncVehicle(v,dt,t){Agir.kabin(v,dt);const c=_v1.copy(v.com).applyMatrix3(v.R);v.root.position.copy(v.pos).sub(c);v.root.quaternion.copy(v.q);if(v.kalk)v.root.position.y+=v.kalk;/* tamirde lift; dorsenin yalnız burnu kalkar */if(v.kalkE){const a=v.kalkE/9.5;v.root.quaternion.multiply(_q1.setFromAxisAngle(_v2.set(1,0,0),-a));v.root.position.y+=a*3.2}const d=v.d;const u=v.mat.u,uw=v.wmat.u;u.uMud.value=v.mud;uw.uMud.value=Math.min(1.3,v.mud*1.5+.25);u.uGY.value=uw.uGY.value=v.root.position.y;uw.uPaint.value=u.uPaint.value;kirli(v);
  const L=v.type=='dorse'?[]:u.uL.value,bl=(t*1.5%1)<.5?1:0;const el=v.on||v.lights;L[2]=v.lights?(v.lights>1?34:20):0;L[3]=(v.brk>.05&&v.occupied?9:0)+(v.lights?1.6:0);L[4]=bl&&(v.haz||v.steerT>.5&&v.occupied&&v.sig)?9:0;L[5]=bl&&(v.haz||v.steerT<-.5&&v.occupied&&v.sig)?9:0;L[6]=v.sel=='R'&&v.on?6:0;L[7]=v.on||v.crank>0?1.1:0;L[8]=(v.d.kind!='truck'&&v.on?(Math.sin(t*9)>.2?7:.3):v.lights?1.5:0);
  if(v.fm){const f=v.fm.u,g=v.fw.u,ic=(v==G.veh||v==G.yolcu)&&G.cam=='ic';f.uMud.value=v.mud;g.uMud.value=Math.min(1.1,v.mud*1.25+.1);f.uGY.value=g.uGY.value=v.root.position.y;Kapi.kare(v,dt,ic);v.isik.forEach((q,i)=>q.visible=v.lights>0&&!ic&&!(v.hsF&&v.hsF[i<v.isik.length/2?0:1]))}{const F=v.hsF;u.uHf.value.set(F?F[0]:0,F?F[1]:0)}
  if(v.dm){const f=v.dm.u;f.uMud.value=v.mud;f.uGY.value=v.root.position.y}
  if(v.trailer){const M=v.trailer.mat.u.uL.value;for(const i of[3,4,5,6,8])M[i]=L[i]}
  for(const w of v.wh){w.ang=(w.ang+w.om*dt)%TAU;if(!w.mesh)continue;w.mesh.position.set(w.x,w.r+w.comp-(w.contact?.022:0),w.z);w.mesh.rotation.y=w.st;w.sp.rotation.set(0,w.s<0?PI:0,0);w.sp.rotateX(w.s<0?-w.ang:w.ang)}
  const n=v.n,rs=v.rest;for(const p of['tir','kamyon']){if(n[p+'_steer']){n[p+'_steer'].quaternion.copy(rs[p+'_steer'].q).multiply(_q1.setFromAxisAngle(_v2.set(1,0,0),-.5)).multiply(_q2.setFromAxisAngle(_v2.set(0,1,0),v.steer*7));const wp=W.rain>.05&&v.on&&v.occupied?(.5-.5*Math.cos(t*4.6))*1.45:0;n[p+'_wiper0'].rotation.z=-wp;n[p+'_wiper1'].rotation.z=-wp}}
  if(v.f){const f=v.f;n.fork_mast.rotation.x=f.tilt;n.fork_carriage.position.y=rs.fork_carriage.p.y+f.lift;n.fork_inner.position.y=Math.max(0,f.lift-1.0);Fork.kare(v)}
  if(v.dsk&&(v.dkA!=v.bed.a||v.dkS!=v.dsk)){v.dkA=v.bed.a;v.dkS=v.dsk;Kamyon.kaldir(v,v.bed.a)}
  if(v.type=='exc'){kepceUygula(v);Exc.kare(v,dt)}if(v.vn)Vinc.kare(v,dt)
  if(v.on&&d.exh){const r=v.type=='fork'?.35:1;for(const x of d.exh)if(Math.random()<dt*(3+v.load*17)*r){v.toW(_v2.set(...x),_v2);const zo=d.kind=='truck'?v.load*sstep(1700,900,v.rpm)*sstep(2.5,.4,Math.abs(v.speed)*.25+.2):0/* yük altında boğulan motor kara duman atar */,k=Math.min(1.45,v.load+zo*.5),g=lerp(.2,.045,Math.min(1,k));Particles.emit(0,_v2.x,_v2.y,_v2.z,v.v.x*.6+rnd(.2),1.3+k*2.4,v.v.z*.6+rnd(.2),.09*r+.05,1.1+k*.8,[g,g,g*1.02],(.05+k*.17)*r+.03,.75+k*.5,-.03,1.1)}}}
