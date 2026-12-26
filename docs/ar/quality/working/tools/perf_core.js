// node perf_core.js <job.json>  : cache order, duplicate vertices, depth complexity and hidden faces of one model.
// Job: {glb, eyes:[[ex,ey,ez,tx,ty,tz]], around:[[x,y,z]], joints:[[r,g,b]], textured}
const fs=require('fs'),zlib=require('zlib');const J=JSON.parse(fs.readFileSync(process.argv[2]));
const B=fs.readFileSync(J.glb),n0=B.readUInt32LE(12),doc=JSON.parse(B.subarray(20,20+n0)),base=28+n0;
function acc(i){const a=doc.accessors[i],v=doc.bufferViews[a.bufferView],w={5120:1,5121:1,5123:2,5125:4,5126:4}[a.componentType],c={SCALAR:1,VEC2:2,VEC3:3,VEC4:4}[a.type];
 const st=v.byteStride||w*c,at=base+(v.byteOffset||0)+(a.byteOffset||0),T={5120:Int8Array,5121:Uint8Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[a.componentType],o=new T(a.count*c);
 const rd={5120:p=>B.readInt8(p),5121:p=>B[p],5123:p=>B.readUInt16LE(p),5125:p=>B.readUInt32LE(p),5126:p=>B.readFloatLE(p)}[a.componentType];
 for(let k=0;k<a.count;k++)for(let j=0;j<c;j++)o[k*c+j]=rd(at+k*st+j*w);return {d:o,c,count:a.count,bytes:v.byteLength,w};}
function fifo(ix,nv,size){const t=new Int32Array(nv).fill(-1e9);let miss=0;for(const v of ix)if(miss-t[v]>=size||t[v]<0){t[v]=miss++;}return miss;}
function forsyth(ix,nv){ // Tom Forsyth, linear-speed vertex cache optimisation, 32 entries
 const nt=ix.length/3,S=32,val=new Int32Array(nv);for(const v of ix)val[v]++;const off=new Int32Array(nv+1);for(let i=0;i<nv;i++)off[i+1]=off[i]+val[i];
 const adj=new Int32Array(ix.length),fill=off.slice();for(let t=0;t<nt;t++)for(let k=0;k<3;k++)adj[fill[ix[t*3+k]]++]=t;
 const pos=new Int32Array(nv).fill(-1),live=val.slice(),sc=new Float32Array(nv),done=new Uint8Array(nt),ts=new Float32Array(nt);
 const score=v=>{if(!live[v])return -1;let s=0;const p=pos[v];if(p>=0)s=p<3?.75:Math.pow(1-(p-3)/(S-3),1.5);return s+2*Math.pow(live[v],-.5);};
 for(let v=0;v<nv;v++)sc[v]=score(v);for(let t=0;t<nt;t++)ts[t]=sc[ix[t*3]]+sc[ix[t*3+1]]+sc[ix[t*3+2]];
 let cache=[],out=new Uint32Array(ix.length),best=-1,scan=0;
 for(let o=0;o<nt;o++){if(best<0){while(done[scan])scan++;best=scan;}
  done[best]=1;const tri=[ix[best*3],ix[best*3+1],ix[best*3+2]];out.set(tri,o*3);
  for(const v of tri){live[v]--;const a=off[v];for(let k=a;k<a+live[v]+1;k++)if(adj[k]===best){adj[k]=adj[a+live[v]];adj[a+live[v]]=best;break;}}
  const next=[...new Set(tri)];for(const v of cache)if(!next.includes(v))next.push(v);
  for(let i=0;i<next.length;i++)pos[next[i]]=i<S?i:-1;best=-1;let bs=-1;
  for(const v of next){const s=score(v),d=s-sc[v];sc[v]=s;for(let k=off[v];k<off[v]+live[v];k++)ts[adj[k]]+=d;}
  cache=next.slice(0,S);for(const v of cache)for(let k=off[v];k<off[v]+live[v];k++){const t=adj[k];if(ts[t]>bs){bs=ts[t];best=t;}}}
 return out;}
const R={lods:[]};let L0;
doc.meshes.forEach((m,li)=>{const p=m.primitives[0],ix=acc(p.indices),P=acc(p.attributes.POSITION),N=p.attributes.NORMAL!==undefined?acc(p.attributes.NORMAL):null,C=p.attributes.COLOR_0!==undefined?acc(p.attributes.COLOR_0):null,U=acc(p.attributes.TEXCOORD_0);
 const nv=P.count,nt=ix.count/3,o={tris:nt,verts:nv,vertexBytes:P.bytes+(N?N.bytes:0)+(C?C.bytes:0)+U.bytes,indexBytes:ix.bytes};o.bpv=o.vertexBytes/nv;
 // merge exact duplicates, then duplicates after packing to 16-bit positions (AO allowed to differ by one step of 1/64)
 const lo=doc.accessors[p.attributes.POSITION].min,hi=doc.accessors[p.attributes.POSITION].max,ext=Math.max(...[0,1,2].map(k=>hi[k]-lo[k]));o.step16mm=ext/65535*1000;
 const merge=key=>{const h=new Map(),map=new Uint32Array(nv);let c=0;for(let i=0;i<nv;i++){const k=key(i);let g=h.get(k);if(g===undefined){g=c++;h.set(k,g);}map[i]=g;}const out=new Uint32Array(ix.count);let w=0;for(let t=0;t<nt;t++){const a=map[ix.d[t*3]],b=map[ix.d[t*3+1]],c2=map[ix.d[t*3+2]];if(a!==b&&b!==c2&&a!==c2){out[w++]=a;out[w++]=b;out[w++]=c2;}}return {count:c,ix:out.subarray(0,w),map};};
 const tail=i=>(N?N.d[i*N.c]+','+N.d[i*N.c+1]+','+N.d[i*N.c+2]:'')+'|'+(C?C.d[i*4]+','+C.d[i*4+1]+','+C.d[i*4+2]+','+C.d[i*4+3]:'');
 const exact=merge(i=>P.d[i*3]+','+P.d[i*3+1]+','+P.d[i*3+2]+'|'+tail(i)+'|'+U.d[i*2]+','+U.d[i*2+1]);
 const q=k=>v=>Math.round((v-lo[k])/ext*65535),qx=q(0),qy=q(1),qz=q(2);
 const near=C?merge(i=>qx(P.d[i*3])+','+qy(P.d[i*3+1])+','+qz(P.d[i*3+2])+'|'+tail(i)+'|'+(U.d[i*2]>>2)+','+U.d[i*2+1]):exact;
 o.vertsExact=exact.count;o.vertsPacked=near.count;o.degenerate16=nt-near.ix.length/3;
 const st=(ix2,nv2)=>({acmr16:fifo(ix2,nv2,16)/(ix2.length/3),acmr32:fifo(ix2,nv2,32)/(ix2.length/3),atvr16:fifo(ix2,nv2,16)/nv2});
 o.before=st(ix.d,nv);const f1=forsyth(ix.d,nv);o.after=st(f1,nv);const f2=forsyth(exact.ix,exact.count);o.afterMerge=st(f2,exact.count);const f3=forsyth(near.ix,near.count);o.afterPack=st(f3,near.count);
 // packed file: 16 bytes per vertex (position 3x16, AO, roughness, normal 3x8+pad, colour 4x8), in first-use order; 16-bit indices in chunks
 {const ord=new Int32Array(near.count).fill(-1),src=new Int32Array(near.count);for(let i=nv-1;i>=0;i--)src[near.map[i]]=i;let c=0;const seq=[];for(const v of f3)if(ord[v]<0){ord[v]=c++;seq.push(src[v]);}
  const V=Buffer.alloc(c*16);seq.forEach((s,i)=>{V.writeUInt16LE(qx(P.d[s*3]),i*16);V.writeUInt16LE(qy(P.d[s*3+1]),i*16+2);V.writeUInt16LE(qz(P.d[s*3+2]),i*16+4);V[i*16+6]=C?U.d[s*2]:0;V[i*16+7]=C?U.d[s*2+1]:0;if(N)for(let k=0;k<3;k++)V.writeInt8(N.d[s*N.c+k],i*16+8+k);if(C)for(let k=0;k<4;k++)V[i*16+12+k]=C.d[s*4+k];});
  // chunks of at most 65535 distinct vertices, base vertex rebased
  let chunks=1,first=0;const I=Buffer.alloc(f3.length*2);let hiV=0;for(let t=0;t<f3.length;t++){const g=ord[f3[t]];if(g-first>65535){chunks++;first=Math.max(0,g-40000);}hiV=Math.max(hiV,g);I.writeUInt16LE((g-first)&65535,t*2);}
  // the same, split into byte planes with deltas: what a decoder in Kotlin of some 20 lines can undo
  const D=Buffer.alloc(c*16);for(let k=0;k<16;k++){let prev=0;for(let i=0;i<c;i++){const x=V[i*16+k];D[k*c+i]=(x-prev)&255;prev=x;}}
  const DI=Buffer.alloc(f3.length*2);let pv=0;for(let t=0;t<f3.length;t++){const d=ord[f3[t]]-pv,z=(d<<1)^(d>>31);pv=ord[f3[t]];DI[t]=z&255;DI[f3.length+t]=(z>>8)&255;}
  o.packed={verts:c,vertexBytes:V.length,indexBytes:I.length,chunks,zip:zlib.deflateSync(V,{level:9}).length+zlib.deflateSync(I,{level:9}).length,zipDelta:zlib.deflateSync(D,{level:9}).length+zlib.deflateSync(DI,{level:9}).length};}
 R.lods.push(o);if(li===0)L0={P,N,C,U,ix,nt,nv};
 if(li===1)R.l1={P,C,ix,nt,nv};
});
R.fileZip=zlib.deflateSync(B,{level:9}).length;
// --- classes of triangle
const {P,N,C,ix,nt}=L0,p=P.d,id=ix.d,ev=t=>C?C.d[id[t*3]*4+3]:255,cen=new Float32Array(nt*3),nrm=new Float32Array(nt*3),area=new Float32Array(nt);
const jset=new Set((J.joints||[]).map(c=>c.join()));let joint=new Uint8Array(nt),thin=0,jt=0,ja=0,ta=0,evc={},small=0;const jv=new Set();
for(let t=0;t<nt;t++){const a=id[t*3]*3,b=id[t*3+1]*3,c=id[t*3+2]*3,e=[p[b]-p[a],p[b+1]-p[a+1],p[b+2]-p[a+2]],f=[p[c]-p[a],p[c+1]-p[a+1],p[c+2]-p[a+2]],g=[p[c]-p[b],p[c+1]-p[b+1],p[c+2]-p[b+2]];
 const x=[e[1]*f[2]-e[2]*f[1],e[2]*f[0]-e[0]*f[2],e[0]*f[1]-e[1]*f[0]],l=Math.hypot(...x);area[t]=l/2;for(let k=0;k<3;k++){nrm[t*3+k]=l?x[k]/l:0;cen[t*3+k]=(p[a+k]+p[b+k]+p[c+k])/3;}
 const long=Math.max(Math.hypot(...e),Math.hypot(...f),Math.hypot(...g)),wide=long?l/long:0;evc[ev(t)]=(evc[ev(t)]||0)+1;ta+=area[t];if(wide<.0265)thin++;
 if(C){const i=id[t*3]*4;if(jset.has(C.d[i]+','+C.d[i+1]+','+C.d[i+2])){joint[t]=1;jt++;ja+=area[t];for(let k=0;k<3;k++)jv.add(id[t*3+k]);}}}
Object.assign(R,{thinTris:thin,jointTris:jt,jointArea:ja,jointVerts:jv.size,area:ta,evidence:evc});
// --- rasteriser: list of layers per pixel is not kept, only counts and nearest depth
const sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],cr=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],un=a=>{const l=Math.hypot(...a)||1;return a.map(v=>v/l);};
function view(eye,dir){const z=un(dir.map(v=>-v)),x=un(cr(Math.abs(z[1])>.99?[0,0,1]:[0,1,0],z)),y=cr(z,x);return {eye,x,y,z};}
function raster(M,cam,W,H,fx,fy,filter,hit){const {P,ix}=M,p=P.d,id=ix.d,nt=M.nt,near=.3,{eye,x,y,z}=cam;let used=0;
 for(let t=0;t<nt;t++){if(!filter(t))continue;const v=[];for(let k=0;k<3;k++){const i=id[t*3+k]*3,d0=p[i]-eye[0],d1=p[i+1]-eye[1],d2=p[i+2]-eye[2];v.push([d0*x[0]+d1*x[1]+d2*x[2],d0*y[0]+d1*y[1]+d2*y[2],-(d0*z[0]+d1*z[1]+d2*z[2])]);}
  let poly=v;if(v[0][2]<near||v[1][2]<near||v[2][2]<near){poly=[];for(let k=0;k<3;k++){const a=v[k],b=v[(k+1)%3];if(a[2]>=near)poly.push(a);if((a[2]>=near)!==(b[2]>=near)){const s=(near-a[2])/(b[2]-a[2]);poly.push([a[0]+(b[0]-a[0])*s,a[1]+(b[1]-a[1])*s,near]);}}if(poly.length<3)continue;}
  const s=poly.map(q=>[W/2+fx*q[0]/q[2],H/2-fy*q[1]/q[2],1/q[2]]);
  for(let k=1;k+1<s.length;k++){let a=s[0],b=s[k],c=s[k+1],ar=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);if(Math.abs(ar)<1e-9)continue;const back=ar>0;if(back){const q=b;b=c;c=q;ar=-ar;}
   const x0=Math.max(0,Math.ceil(Math.min(a[0],b[0],c[0])-.5)),x1=Math.min(W-1,Math.floor(Math.max(a[0],b[0],c[0])-.5)),y0=Math.max(0,Math.ceil(Math.min(a[1],b[1],c[1])-.5)),y1=Math.min(H-1,Math.floor(Math.max(a[1],b[1],c[1])-.5));if(x0>x1||y0>y1)continue;used++;
   for(let Y=y0;Y<=y1;Y++)for(let X=x0;X<=x1;X++){const px=X+.5,py=Y+.5,w0=((b[0]-px)*(c[1]-py)-(b[1]-py)*(c[0]-px))/ar,w1=((c[0]-px)*(a[1]-py)-(c[1]-py)*(a[0]-px))/ar,w2=1-w0-w1;if(w0<0||w1<0||w2<0)continue;hit(Y*W+X,w0*a[2]+w1*b[2]+w2*c[2],t,back);}}}
 return used;}
// phone held upright, 1080x2400 at one quarter; long side of the picture 66 degrees
const W=270,H=600,f=H/2/Math.tan(33*Math.PI/180);R.views=J.eyes.map(e=>{const cam=view(e.slice(0,3),sub(e.slice(3),e.slice(0,3))),D=new Float32Array(W*H),K=new Uint16Array(W*H),Bk=new Uint8Array(W*H);let all=0,order=0,backs=0;const isB=C?t=>ev(t)>=80:()=>true;
 // building
 const used=raster(L0,cam,W,H,f,f,isB,(i,d,t,b)=>{all++;K[i]++;if(b)backs++;if(d>=D[i]){if(d>D[i]*1.00001)order++;D[i]=d;Bk[i]=b?1:0;}});
 let cov=0,mx=0,bv=0;const hist=[];for(let i=0;i<W*H;i++)if(K[i]){cov++;mx=Math.max(mx,K[i]);bv+=Bk[i];}
 // everything, as the depth pass of the app rasterises it, ground included
 let every=0;raster(L0,cam,W,H,f,f,()=>true,()=>{every++;});let gr=0;const G=new Uint8Array(W*H);if(C)raster(L0,cam,W,H,f,f,t=>ev(t)<51,i=>{gr++;G[i]=1;});let gc=0;for(const g of G)gc+=g;
 let one=0;if(R.l1&&C){const X=R.l1;const e1=t=>X.C.d[X.ix.d[t*3]*4+3]>=80;const D1=new Float32Array(W*H),T0=D;raster(X,cam,W,H,f,f,e1,(i,d)=>{if(d>D1[i])D1[i]=d;});let df=0,un_=0;for(let i=0;i<W*H;i++){if((D1[i]>0)!==(D[i]>0))df++;if(D1[i]>0||D[i]>0)un_++;}one=un_?df/un_:0;}
 return {eye:e,cover:cov/(W*H),layers:cov?all/cov:0,maxLayers:mx,shadedInOrder:cov?order/cov:0,backShareRaster:all?backs/all:0,backShareVisible:cov?bv/cov:0,everyPerPixel:every/(W*H),ground:gr/(W*H),groundCover:gc/(W*H),trisTouchingPixels:used,lod1Silhouette:one};});
// --- faces never seen: 4 points of each triangle against depth cubes from many places
if(J.around&&J.around.length){const S=384,seen=new Uint8Array(nt),seenVisit=new Uint8Array(nt),faces=[[0,0,-1],[0,0,1],[1,0,0],[-1,0,0],[0,.9999,.01],[0,-.9999,.01]],w=[[1/3,1/3,1/3],[.7,.15,.15],[.15,.7,.15],[.15,.15,.7]];
 for(const [ex,ey,ez,visit] of J.around)for(const d of faces){const cam=view([ex,ey,ez],d),D=new Float32Array(S*S);raster(L0,cam,S,S,S/2,S/2,t=>!C||ev(t)>=30,(i,q)=>{if(q>D[i])D[i]=q;});
  const {x,y,z}=cam;for(let t=0;t<nt;t++){if(seen[t]&&(!visit||seenVisit[t]))continue;for(const b of w){const q=[0,1,2].map(k=>p[id[t*3]*3+k]*b[0]+p[id[t*3+1]*3+k]*b[1]+p[id[t*3+2]*3+k]*b[2]),r=[q[0]-ex,q[1]-ey,q[2]-ez],c=-(r[0]*z[0]+r[1]*z[1]+r[2]*z[2]);if(c<.1)continue;
    const X=Math.floor(S/2+S/2*(r[0]*x[0]+r[1]*x[1]+r[2]*x[2])/c),Y=Math.floor(S/2-S/2*(r[0]*y[0]+r[1]*y[1]+r[2]*y[2])/c);if(X<0||Y<0||X>=S||Y>=S)continue;
    const l=Math.hypot(...r),cosv=Math.abs(r[0]*nrm[t*3]+r[1]*nrm[t*3+1]+r[2]*nrm[t*3+2])/l,bias=.02+c*2/S*Math.min(4,1/Math.max(cosv,.05))*.75;if(D[Y*S+X]===0||1/D[Y*S+X]>=c-bias){seen[t]=1;if(visit)seenVisit[t]=1;break;}}}}
 let a=0,b=0,nb=0,ar=0,js=0;for(let t=0;t<nt;t++)if(!C||ev(t)>=80){nb++;if(!seen[t]){a++;ar+=area[t];if(joint[t])js++;}if(!seenVisit[t])b++;}
 if(J.list){const h={};for(let t=0;t<nt;t++)if(ev(t)>=80&&!seen[t]){const k=[C.d[id[t*3]*4],C.d[id[t*3]*4+1],C.d[id[t*3]*4+2],'e'+ev(t),'n',...[0,1,2].map(q=>Math.round(nrm[t*3+q])),'x',Math.round(cen[t*3]/6)*6,'y',Math.round(cen[t*3+1]/3)*3,'z',Math.round(cen[t*3+2]/10)*10].join(' ');h[k]=(h[k]||0)+1;}R.list=Object.entries(h).sort((a,b)=>b[1]-a[1]).slice(0,9);}
 R.never={building:nb,anywhere:a/nb,fromVisitor:b/nb,jointsAmongNever:js,places:J.around.length};}
if(J.backs){const e=J.backs,cam=view(e.slice(0,3),sub(e.slice(3),e.slice(0,3))),D=new Float32Array(W*H),Id=new Int32Array(W*H).fill(-1),Bb=new Uint8Array(W*H);raster(L0,cam,W,H,f,f,t=>ev(t)>=80,(i,d,t,b)=>{if(d>D[i]){D[i]=d;Id[i]=t;Bb[i]=b?1:0;}});const h={};for(let i=0;i<W*H;i++)if(Bb[i]){const t=Id[i],k=[C.d[id[t*3]*4],C.d[id[t*3]*4+1],C.d[id[t*3]*4+2],ev(t),'n',...[0,1,2].map(q=>nrm[t*3+q].toFixed(1)),'at',...[0,1,2].map(q=>Math.round(cen[t*3+q]))].join(' ');h[k]=(h[k]||0)+1;}console.log(JSON.stringify(Object.entries(h).sort((a,b)=>b[1]-a[1]).slice(0,8)));process.exit();}
delete R.l1;console.log(JSON.stringify(R));
