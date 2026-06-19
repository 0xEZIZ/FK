const deg = d => d*Math.PI/180;
function radiiAtHeight(h,p){
  const eMaxR=deg(p.eMax);
  const Htop=Math.min(p.hMax,p.rFar*Math.sin(eMaxR));
  if(h<0||h>Htop+1e-6) return null;
  const rO=Math.sqrt(Math.max(p.rFar*p.rFar-h*h,0));
  const innerArc=Math.sqrt(Math.max(p.rNear*p.rNear-h*h,0));
  const innerAngle=h/Math.tan(eMaxR);
  let rI=Math.max(innerArc,innerAngle); if(rI>rO) rI=rO;
  return {rI,rO,Htop};
}
const zoneTop=p=>Math.min(p.hMax,p.rFar*Math.sin(deg(p.eMax)));
const isInside=(R,el,p)=>R>=p.rNear&&R<=p.rFar&&el<=p.eMax+1e-6&&R*Math.sin(deg(el))<=p.hMax+1e-6;
const cruise={rNear:1.2,rFar:11,eMax:65,hMax:9};
const gun={rNear:0.2,rFar:2,eMax:82,hMax:2};
console.log('cruise top',zoneTop(cruise).toFixed(2));
console.log('cruise h0',radiiAtHeight(0,cruise));
console.log('cruise hTop',radiiAtHeight(zoneTop(cruise),cruise));
console.log('in(6,20)',isInside(6,20,cruise),'in(12,20)',isInside(12,20,cruise),'in(6,80)',isInside(6,80,cruise));
console.log('gun top',zoneTop(gun).toFixed(2),'gun h0',radiiAtHeight(0,gun));
// monotonic rI<=rO check across zone
let ok=true;
for(let h=0;h<=zoneTop(cruise);h+=0.3){const r=radiiAtHeight(h,cruise); if(r&&r.rI>r.rO+1e-9){ok=false;}}
console.log('rI<=rO holds:',ok);
