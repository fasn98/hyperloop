// Réplica analítica do FeatureScript (mesmas fórmulas), para conferir os números
const PI=Math.PI;
const TUBES=[79.3,80.8,82.1,83.1,83.3,83.5,84.1,84.4];
const LAY={ECONOMICA:{abreast:5,pitch:0.81,seat:10,front:0,fAb:0,fPitch:0,fSeat:0},MISTA:{abreast:5,pitch:0.81,seat:10,front:6,fAb:4,fPitch:1.0,fSeat:22},PREMIUM:{abreast:3,pitch:1.5,seat:30,front:0,fAb:0,fPitch:0,fSeat:0}};
function vehicle(v){
 const R=v.D/2, Ri=R-v.t;
 const cyl=PI*(R*R-Ri*Ri)*v.Lc;
 const cone=(r1,r2,h)=>PI*h/3*(r1*r1+r1*r2+r2*r2);
 const tipR=0.15*R, k=Ri/R; // cone interno escalado
 const noses=2*(cone(R,tipR,v.Ln)-cone(Ri,tipR*k,v.Ln*k));
 const nFr=Math.floor(v.Lc/v.frameSp)+1, frames=nFr*PI*((Ri)**2-(Ri-v.frameD)**2)*v.frameT;
 const floorY=-0.3*Ri, floorW=2*Math.sqrt(Ri*Ri-floorY*floorY), floor=floorW*v.Lc*v.floorT;
 const shellMass=(cyl+noses+frames)*v.rho, floorMass=floor*v.floorRho;
 const L=LAY[v.layout], cabin=v.Lc-v.service;
 let seats, rowsF=0;
 if(L.front){rowsF=Math.min(L.front,Math.floor(cabin/L.fPitch));}
 const rest=cabin-rowsF*L.fPitch, rows=Math.floor(rest/L.pitch);
 seats=rowsF*L.fAb+rows*L.abreast;
 const seatMass=rowsF*L.fAb*L.fSeat+rows*L.abreast*L.seat;
 const trim=v.trim*floorW*v.Lc, maglev=v.maglev*v.Lc, sys=v.ecs+v.batt+v.ctrl+2*v.door;
 const empty=shellMass+floorMass+seatMass+trim+maglev+sys;
 const full=empty+seats*(v.pax+v.bag)+v.crew*90+v.cargo;
 return {seats,empty,full,shellMass,floorMass,seatMass,trim,maglev,sys,blockage:(v.D/v.Dt)**2};
}
function cost(v,veh,cTube){
 const g=9.81,a=v.acc*g,Lm=v.L*1000,vpk=Math.sqrt(a*Lm),tt=2*Math.sqrt(Lm/a);
 const mAvg=veh.empty+v.LF*(veh.full-veh.empty);
 const KE=0.5*mAvg*vpk*vpk, E=KE*(1/v.etaM-v.etaR)+v.hotel*1000*tt; // J
 const head=60/v.dep, fleet=Math.ceil(2*(tt/60+v.turn)/head*1.15);
 const trips=v.dep*v.hours*365*2, pax=trips*veh.seats*v.LF;
 const r=v.rate/100,n=v.life,crf=r*(1+r)**n/((1+r)**n-1);
 const capex=(v.L-v.land)*cTube*1e6+v.land*v.cLand*1e6+2*v.cSta*1e9+fleet*v.cVeh*1e6;
 const annual=capex*(crf+v.om/100)+trips*E/3.6e9*v.price;
 return {pax,capex,costPax:annual/pax,fleet,tmin:tt/60,kWhPax:E/3.6e6/(veh.seats*v.LF)};
}
const V={D:3.5,Dt:5,Lc:36,Ln:4,t:0.006,rho:2700,frameSp:0.6,frameD:0.08,frameT:0.004,floorT:0.025,floorRho:400,service:6,trim:12,maglev:350,ecs:2500,batt:3000,ctrl:500,door:400,pax:80,bag:20,crew:6,cargo:2000,layout:'ECONOMICA',
 L:5570,land:300,cLand:240,cSta:5,cVeh:50,dep:30,hours:20,LF:0.8,rate:5,life:50,om:1.5,turn:30,acc:0.2,price:80,etaM:0.9,etaR:0.8,hotel:100};
if(typeof module!=='undefined')module.exports={vehicle,cost,V,TUBES};
if(require.main===module){
 for(const lay of ['ECONOMICA','MISTA','PREMIUM']){const veh=vehicle({...V,layout:lay});
  console.log(lay,'seats',veh.seats,'empty',Math.round(veh.empty),'full',Math.round(veh.full),'shell',Math.round(veh.shellMass),'floor',Math.round(veh.floorMass),'seatsM',veh.seatMass,'trim',Math.round(veh.trim),'maglev',veh.maglev,'sys',veh.sys,'block',veh.blockage.toFixed(2));
  TUBES.forEach((c,i)=>{const k=cost(V,veh,c);console.log('  tubo',i+1,c,'cost/pax',Math.round(k.costPax),'pax M',(k.pax/1e6).toFixed(1),'capex bi',(k.capex/1e9).toFixed(0),'fleet',k.fleet,'kWh',k.kWhPax.toFixed(0))});}
}
