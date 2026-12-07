function model(p){
 const g=9.81,R=6371e3,L=p.L*1000,a=p.acc*g,vcap=p.vmax/3.6;
 const rho=p.Pa/(287*288),Av=Math.PI/4*p.Dv**2;
 const mFull=(p.mEmpty+p.cargo)*1000+p.N*p.LF*p.mPax, mEmptyKg=p.mEmpty*1000;
 function trip(m){
  let x=0,v=0,t=0,Ein=0,Eback=0,Pk=0,phase=0,tA=0;const dt=0.5,prof=[];
  const Fd=v=>0.5*rho*v*v*p.Cd*Av+m*Math.max(g-v*v/R,0)/p.LD;
  while(x<L&&t<4e5){
   const dLeft=L-x, dStop=v*v/(2*a);
   if(phase<2&&dLeft<=dStop+v*dt) phase=2;
   if(phase===0&&v>=vcap) {phase=1;tA=t;}
   let acc=0,P;
   if(phase===0){acc=a;P=(m*a+Fd(v))*v;Ein+=P/p.etaM*dt;Pk=Math.max(Pk,P/p.etaM);}
   else if(phase===1){P=Fd(v)*v;Ein+=P/p.etaM*dt;}
   else {const ad=Math.min(v*v/(2*Math.max(dLeft,1)),a*1.2);acc=-ad;const Pr=(m*ad-Fd(v))*v; if(Pr>0)Eback+=Pr*p.etaR*dt; else Ein+=-Pr/p.etaM*dt; if(v<1){t+=dLeft/Math.max(v,0.5);break;}}
   if(phase===0) tA=t;
   v=Math.max(v+acc*dt,0.5);x+=v*dt;t+=dt;
   if(Math.round(t/dt)%60===0)prof.push([t,v]);
  }
  prof.push([t,0]);
  const hotel=p.hotel*1000*t;
  return {t,Ein,Eback,hotel,Enet:Ein-Eback+hotel,Pk,tAcc:tA,vpk:Math.max(...prof.map(q=>q[1])),prof,
   Fa:0.5*rho*vcap**2*p.Cd*Av};
 }
 const F=trip(mFull),E=trip(mEmptyKg+p.cargo*1000);
 const head=60/p.dep; // min
 const fleet=Math.ceil(2*(F.t/60+p.turn)/head*1.15);
 const tripsYr=p.dep*p.hours*365*2, pax=tripsYr*p.N*p.LF;
 const r=p.rate/100,n=p.life,crf=r*(1+r)**n/((1+r)**n-1);
 const Lsea=Math.max(p.L-p.land,0);
 const cap={civLand:p.land*p.cLand*1e6,civSea:Lsea*p.cSea*1e6,sys:p.L*p.cSys*1e6,sta:2*p.cSta*1e9,fleet:fleet*p.cVeh*1e6};
 const capex=Object.values(cap).reduce((s,x)=>s+x,0);
 const kWh=F.Enet/3.6e6;
 const energyYr=tripsYr*kWh*p.price/1000+p.vacMaint*p.L/1000*8760*p.price;
 const yr={capital:capex*crf,om:capex*p.om/100,energy:energyYr};
 const total=yr.capital+yr.om+yr.energy, costPax=total/pax;
 const dPerSea=Lsea*1e6*(crf+p.om/100)/pax; // $/pax per (M$/km)
 const beSea=p.cSea+(p.fare-costPax)/dPerSea;
 const Vt=2*Math.PI/4*p.Dt**2*L, pump=101325*Vt*Math.log(101325/p.Pa)/0.3/3.6e9; // MWh
 const avgMW=tripsYr/(p.hours*3600*365)*F.Enet/1e6, grossMW=tripsYr/(p.hours*3600*365)*F.Ein/1e6;
 return {F,E,head,fleet,tripsYr,pax,crf,cap,capex,yr,total,costPax,beSea,Vt,pump,avgMW,grossMW,kWh,
  kWhPax:kWh/(p.N*p.LF),block:(p.Dv/p.Dt)**2,rho};
}
if(typeof module!=='undefined')module.exports=model;
