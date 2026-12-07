function design(p,x){
 // x: {mat:'aco'|'concreto', h, ring (m, 0 = sem anéis), teth:'aco'|'fibra', s}
 const g=9.81,rw=1025,E=200e9,nu=0.3,Ri=p.Di/2;
 const dp=rw*g*x.h+101325; // external minus internal (vácuo)
 let t,wallMass,matCost,note='';
 if(x.mat==='aco'){
  const sa=p.fy*1e6/p.SF;
  const tY=dp*Ri/sa;
  let tB;
  if(!x.ring){tB=p.Di*Math.cbrt(dp*p.SFb*(1-nu*nu)/(2*E));}
  else{ // Windenburg–Trilling (cilindro curto entre anéis), resolver por bisseção
   const f=tt=>2.42*E/Math.pow(1-nu*nu,0.75)*Math.pow(tt/p.Di,2.5)/(x.ring/p.Di-0.45*Math.sqrt(tt/p.Di))-dp*p.SFb;
   let lo=1e-4,hi=0.5;for(let i=0;i<60;i++){const m=(lo+hi)/2;f(m)>0?hi=m:lo=m}tB=hi;}
  t=Math.max(tY,tB,p.tminS/1000);
  const ringF=x.ring?p.ringMass/100:0;
  wallMass=Math.PI*(p.Di+t)*t*7850*(1+ringF);
  matCost={raw:wallMass/1000*p.cSteel,fab:wallMass/1000*p.cSteel*(p.fabS-1)};
 } else {
  const sa=p.fc*1e6/p.SFc;
  t=Math.max(dp*(Ri+0.2)/sa,p.tminC/1000);
  const vol=Math.PI*(p.Di+t)*t;
  wallMass=vol*2400+vol*p.rebar; // kg/m incl. aço de armadura
  matCost={raw:vol*p.cConc+vol*p.rebar/1000*p.cSteel,fab:vol*p.cConc*(p.fabC-1)+vol*p.rebar/1000*p.cSteel*0.5};
 }
 const Do=p.Di+2*t+0.1; // +revestimento
 const buoy=rw*Math.PI/4*Do*Do; // kg/m
 let mass=wallMass+p.equip*1000;
 const need=buoy/p.BWR; // massa necessária para BWR alvo
 if(mass>buoy/1.02) return null; // afunda: inviável sem flutuadores
 const ballast=Math.max(need-mass,0); mass+=ballast;
 const q=(buoy-mass)*g; // N/m líquido para cima (tração nos cabos)
 // flexão entre cabos
 const Z=Math.PI*Math.pow((Do)/2,2)*t, M=q*x.s*x.s/10, sb=M/Z;
 const sLim=x.mat==='aco'?p.fy*1e6/p.SF:p.fc*1e6*0.15/p.SFc; // concreto protendido: limite baixo
 const sHoop=dp*Ri/t;
 if(x.mat==='aco'? (sb+sHoop>p.fy*1e6/p.SF*1.0):(sb>sLim)) return null;
 // cabos
 const L=Math.max(p.sea-x.h,10);
 const Tper=q*x.s*p.lat; // N por ponto de ancoragem (com fator lateral)
 let tetherCost;
 if(x.teth==='aco'){const sa=p.fwire*1e6/p.SFt, avail=sa-(7850-rw)*g*L; if(avail<=sa*0.1) return null; const A=Tper/avail; tetherCost=A*L*7850/1000*p.cWire;}
 else {const sa=p.fhmpe*1e6/p.SFt, A=Tper/sa; tetherCost=A*L*975/1000*p.cHmpe;}
 const nAnch=1000/x.s;
 // por km, 2 tubos. Curva de aprendizado: só fabricação, instalação, ancoragens e sistemas (matéria-prima não cai)
 const learn=Math.pow(Math.max(p.netKm/p.refKm,1),Math.log2(1-p.LR/100));
 const wallKm=2*1000*(matCost.raw+matCost.fab*learn), ballKm=2*ballast*p.cBall, tethKm=2*nAnch*(tetherCost+p.cAnch*1e6*learn);
 const inst=p.cInst*1e6*learn, sys=p.cSys*1e6*learn;
 const sub=wallKm+ballKm+tethKm+inst+sys, cont=sub*p.cont/100, over=(sub+cont)*p.over/100;
 return {x,t,Do,dp,wallMass,ballast,q,sb,sHoop,tetherKm:tethKm,wallKm,ballKm,inst,sys,cont,over,learn,total:sub+cont+over,nAnch};
}
function optimize(p){
 const out=[];const mats=p.mats;const H=[];for(let h=p.hmin;h<=200;h+=10)H.push(h);
 for(const mat of mats)for(const h of H)for(const ring of (mat==='aco'?[0,1,2,3,5,8]:[0]))for(const teth of p.teths)for(const s of [50,100,150,200,300,400,600,800,1000]){
  const d=design(p,{mat,h,ring,teth,s});if(d)out.push(d);}
 out.sort((a,b)=>a.total-b.total);return out;
}
if(typeof module!=='undefined')module.exports={design,optimize};
