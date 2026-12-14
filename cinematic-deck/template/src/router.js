const S=[];
const ARCH={};
let SC=null;
const ISS=[];
const DR=[[0,-1],[0,1],[-1,0],[1,0]];
const FRC=[.5,.3,.7,.15,.85];
const PORT=(r,s,f)=>s<2?[r.x+r.w*f,s?r.y+r.h:r.y]:[s<3?r.x:r.x+r.w,r.y+r.h*f];
const HIT=(o,a,b)=>Math.max(a[0],b[0])>o.x+.5&&Math.min(a[0],b[0])<o.x+o.w-.5&&Math.max(a[1],b[1])>o.y+.5&&Math.min(a[1],b[1])<o.y+o.h-.5;
const OVL=(used,a,b)=>used.some(u=>u.h===(a[1]===b[1])&&u.c===(a[1]===b[1]?a[1]:a[0])&&Math.min(Math.max(a[a[1]===b[1]?0:1],b[a[1]===b[1]?0:1]),u.hi)-Math.max(Math.min(a[a[1]===b[1]?0:1],b[a[1]===b[1]?0:1]),u.lo)>.5);
const MARK=(used,a,b)=>{const h=a[1]===b[1];used.push({h,c:h?a[1]:a[0],lo:Math.min(h?a[0]:a[1],h?b[0]:b[1]),hi:Math.max(h?a[0]:a[1],h?b[0]:b[1])})};
const onB=(v,o)=>(Math.abs(v[0]-o.x)<.01||Math.abs(v[0]-o.x-o.w)<.01)&&v[1]>=o.y-.01&&v[1]<=o.y+o.h+.01||(Math.abs(v[1]-o.y)<.01||Math.abs(v[1]-o.y-o.h)<.01)&&v[0]>=o.x-.01&&v[0]<=o.x+o.w+.01;
const dv=(a,b)=>[Math.sign(b[0]-a[0]),Math.sign(b[1]-a[1])];
const regN=(t,x,y,w,h)=>{if(!SC)return;let k=t,i=2;while(SC.n[k])k=t+'#'+i++;SC.n[k]={x,y,w,h,u:[0,0,0,0]};SC.o.push(SC.n[k])};
const regT=(t,x,y,w)=>{if(!SC)return;const tw=t.length*9+24;SC.o.push({x:x+w/2-tw/2,y:y+6,w:tw,h:30})};
const ROUTE=(ctx,p,q)=>{
const G=12,M=10,TP=30,OP=2000,O=ctx.o;
const k2=v=>+v.toFixed(2);
const ports=r=>[0,1,2,3].map(s=>PORT(r,s,FRC[r.u[s]%5]).map(k2));
const P=ports(p),Q=ports(q);
const st=P.map((v,s)=>[k2(v[0]+DR[s][0]*G),k2(v[1]+DR[s][1]*G)]);
const en=Q.map((v,s)=>[k2(v[0]+DR[s][0]*G),k2(v[1]+DR[s][1]*G)]);
const xs=[...new Set([...st,...en].map(v=>v[0]).concat(O.flatMap(o=>[o.x-M,o.x+o.w+M]).map(k2)))].sort((a,b)=>a-b);
const ys=[...new Set([...st,...en].map(v=>v[1]).concat(O.flatMap(o=>[o.y-M,o.y+o.h+M]).map(k2)))].sort((a,b)=>a-b);
const NY=ys.length,NS=xs.length*NY*4;
const free=(x,y)=>!O.some(o=>HIT(o,[x,y],[x,y]));
const clear=(a,b)=>!O.some(o=>HIT(o,a,b));
const pos=s=>{const n=(s-s%4)/4;return [xs[Math.floor(n/NY)],ys[n%NY]]};
const dist=new Map(),par=new Map(),H=[];
const push=(c,s)=>{H.push([c,s]);let i=H.length-1;while(i>0){const j=(i-1)>>1;if(H[j][0]<=H[i][0])break;[H[i],H[j]]=[H[j],H[i]];i=j}};
const pop=()=>{const top=H[0],last=H.pop();if(H.length){H[0]=last;let i=0;for(;;){let m=i;const a=2*i+1,b=a+1;if(a<H.length&&H[a][0]<H[m][0])m=a;if(b<H.length&&H[b][0]<H[m][0])m=b;if(m===i)break;[H[i],H[m]]=[H[m],H[i]];i=m}}return top};
st.forEach((v,s)=>{const i=xs.indexOf(v[0]),j=ys.indexOf(v[1]);if(free(v[0],v[1])&&clear(P[s],v)){const k=(i*NY+j)*4+s;dist.set(k,0);push(0,k)}});
let end=-1;
while(H.length){
const [c,s]=pop();
if(c>dist.get(s))continue;
if(s>=NS){end=s;break}
const d=s%4,n=(s-d)/4,i=Math.floor(n/NY),j=n%NY,a=[xs[i],ys[j]];
for(let e=0;e<4;e++){
if(e===(d^1))continue;
const ni=i+DR[e][0],nj=j+DR[e][1];
if(ni<0||nj<0||ni>=xs.length||nj>=NY)continue;
const b=[xs[ni],ys[nj]];
if(!free(b[0],b[1])||!clear(a,b))continue;
const t=en.findIndex(v=>v[0]===b[0]&&v[1]===b[1]);
let nx=(ni*NY+nj)*4+e,cost=c+Math.abs(b[0]-a[0])+Math.abs(b[1]-a[1])+(e!==d?TP:0)+(OVL(ctx.used,a,b)?OP:0);
if(t>=0){nx=NS+t;cost+=e!==(t^1)?TP:0}
if(cost<(dist.get(nx)??Infinity)){dist.set(nx,cost);par.set(nx,s);push(cost,nx)}
}
}
if(end<0)return null;
const seq=[];for(let c=end;c!==undefined;c=par.get(c))seq.unshift(c);
const t=end-NS,s0=seq[0]%4;
const pts=[P[s0],...seq.slice(0,-1).map(pos),en[t],Q[t]];
const out=[pts[0]];
for(let k=1;k<pts.length-1;k++){const a=out[out.length-1],b=pts[k],c=pts[k+1];if(!(a[0]===b[0]&&b[0]===c[0]||a[1]===b[1]&&b[1]===c[1]))out.push(b)}
out.push(pts[pts.length-1]);
return {pts:out,s:s0,t};
};
const FLUSH=ctx=>{
const R=ctx.e.map(e=>{
const p=ctx.n[e.a],q=ctx.n[e.b],r=p&&q&&ROUTE(ctx,p,q);
if(!r){ISS.push(`${ctx.id}: ${e.a} to ${e.b}: no route`);return ''}
const pts=r.pts,L=pts.length,w=[];
if(!onB(pts[0],p))w.push('start off edge');
if(!onB(pts[L-1],q))w.push('end off edge');
if(dv(pts[0],pts[1]).join()!==DR[r.s].join())w.push('wrong exit direction');
if(dv(pts[L-2],pts[L-1]).join()!==DR[r.t^1].join())w.push('wrong entry direction');
for(let k=0;k<L-1;k++){
if(ctx.o.some(o=>HIT(o,pts[k],pts[k+1])))w.push('crosses a component');
if(OVL(ctx.used,pts[k],pts[k+1]))w.push('overlaps another arrow');
MARK(ctx.used,pts[k],pts[k+1]);
}
w.forEach(m=>ISS.push(`${ctx.id}: ${e.a} to ${e.b}: ${m}`));
p.u[r.s]++;q.u[r.t]++;
const d='M'+pts.map(v=>v.join(' ')).join(' L');
return `<path d="${d}" fill="none" stroke="${e.c}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" pathLength="1" class="draw"${A(e.at)} style="--d:${e.delay}s" marker-end="url(#arr-${AM[e.c]||'c'})"/>${F(d,e.at,null,e.c,650+e.delay*160,e.dur,e.r)}`;
});
const N=Object.entries(ctx.n);
for(let i=0;i<N.length;i++)for(let j=i+1;j<N.length;j++){const a=N[i][1],b=N[j][1];if(a.x<b.x+b.w&&b.x<a.x+a.w&&a.y<b.y+b.h&&b.y<a.y+a.h)ISS.push(`${ctx.id}: components overlap ${N[i][0]} / ${N[j][0]}`)}
return R;
};
const A=(s,e,k)=>(s!=null?` data-s="${s}"`:'')+(e!=null?` data-e="${e}"`:'')+(k?` data-k="${k}"`:'');
const F=(d,s,e,col,gap=700,dur=1800,r=5)=>`<path class="fl" d="${d}" stroke="${col}"${A(s,e)} data-gap="${gap}" data-dur="${dur}" data-r="${r}"/>`;
const AM={'#4fd1e8':'c','#9b7bea':'p','#3ddc97':'g','#f5c451':'y','#ff5a6a':'r','#5472ad':'b','#2bb8a3':'t','#ff8a4c':'o','#c77dde':'p'};
const AN=(x,y,w,h,t,sub='',col='#4fd1e8')=>(regN(t,x,y,w,h),`<g><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="13" fill="#101c37" stroke="${col}" stroke-width="2"/><text x="${x+w/2}" y="${y+h*.42}" text-anchor="middle" fill="#fff" font-size="18">${t}</text><text x="${x+w/2}" y="${y+h*.72}" text-anchor="middle" fill="#9fb0d0" font-size="12.5">${sub}</text></g>`);
const AE=(a,b,c='#4fd1e8',at=1,delay=0,dur=1500,r=4)=>(SC.e.push({a,b,c,at,delay,dur,r}),`@@${SC.e.length-1}@@`);
const scene=(id,title,n,body,cam='')=>{const ctx={id,n:{},o:[],e:[],used:[]};SC=ctx;const b=ARCH[id]?ARCH[id]():body;SC=null;const R=FLUSH(ctx);S.push(`<g class="scene" id="${id}" data-n="${n}" data-title="${title}" data-cam="${cam}">${b.replace(/@@(\d+)@@/g,(_,k)=>R[k])}</g>`)};
