/* Katiana's lotus: a natural flower that opens by itself, petal by petal, then breathes. */
window.lotus3d=function(box,opt){opt=opt||{};

if(!box)return;box.innerHTML='<i class="l3-aura"></i><i class="l3-pool"></i><canvas></canvas>';const cv=box.querySelector('canvas');
const gl=cv.getContext('webgl',{alpha:true,antialias:true,premultipliedAlpha:true});if(!gl)return;
/* Each petal is one curved sheet: narrow base, full middle, soft tip, cupped like a hand. */
const VS=`precision highp float;attribute vec2 uv;uniform mat4 M;uniform vec4 A;uniform vec4 B;uniform vec4 C;uniform float kind;
varying vec2 q;varying vec3 N,W;
vec3 petal(float u,float v){
 float a=A.x,b=A.y,L=A.z,wd=A.w,th=B.x,cup=B.y,seed=B.z,r0=B.w;
 float f=a+b*v,r=r0+L*(cos(a)-cos(f))/b,y=L*(sin(f)-sin(a))/b;
 float w=wd*1.55*(.13+.87*pow(v,.72))*pow(max(1.-pow(v,3.1),0.),.6);
 w*=1.+.035*sin(v*6.+seed*9.);
 float k=cup*(1.-.3*v),x=w*sin(k*u)/k,o=w*(1.-cos(k*u))/k;
 o+=L*(.016*sin(v*7.+seed*20.+u*2.5)*u*u-.05*pow(v,7.)*(1.-u*u));
 x+=L*.03*sin(seed*31.)*v*v;
 r-=cos(f)*o;y+=sin(f)*o;
 return vec3(r*cos(th)-x*sin(th),y+C.y,r*sin(th)+x*cos(th));}
vec3 pod(float u,float v){float t=(u+1.)*3.14159265,s=v<.62?v/.62:1.,k=v<.62?1.:1.-(v-.62)/.38;
 float r=(.015+.19*pow(s,1.1))*k,y=.03+.25*s+.012*(1.-k);return vec3(r*cos(t),y+C.y,r*sin(t));}
vec3 leaf(float u,float v){float t=(u+1.)*3.14159265,r=v*C.z*(1.+.035*sin(t*5.)+.02*sin(t*9.+1.));return vec3(r*cos(t),-.03+.05*v*v+.018*sin(t*6.)*v*v,r*sin(t));}
vec3 P(float u,float v){return kind<.5?petal(u,v):kind<1.5?pod(u,v):leaf(u,v);}
void main(){float e=.012;vec3 p=P(uv.x,uv.y);float vv=min(uv.y,.985),v2=max(uv.y,.0);
 vec3 du=P(uv.x+e,min(v2,.985))-P(uv.x-e,min(v2,.985)),dv=P(uv.x,vv+e)-P(uv.x,max(vv-e,0.));
 N=normalize(cross(du,dv)+1e-6);q=uv;p.xz*=C.x;p.y=C.y+(p.y-C.y)*C.x;W=p;gl_Position=M*vec4(p,1.);}`;
const FS=`precision highp float;varying vec2 q;varying vec3 N,W;uniform float kind,glow,dusk,op,face,seedf;uniform vec3 eye;
float h(float n){return fract(sin(n*91.7)*4375.5);}
float ns(float x){float i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(h(i),h(i+1.),f);}
void main(){
 vec3 V=normalize(eye-W),n=normalize(N);if(dot(n,V)<0.)n=-n;
 vec3 L=normalize(vec3(-.35,.9,.42)),B=normalize(vec3(.35,.5,-.85));
 float d=.5+.5*dot(n,L),back=pow(max(dot(-n,B)*.5+.5,0.),2.);
 vec3 c;float al=1.;
 if(kind<.5){
  float u=q.x,v=q.y,au=abs(u);
  float t=smoothstep(.12,1.,v+.10*au);
  vec3 base=vec3(.995,.945,.80),mid=vec3(.985,.880,.845),tip=vec3(.850,.545,.575);
  c=mix(base,mid,smoothstep(.0,.42,v));c=mix(c,tip,pow(t,2.3)*.88);
  // fine veins that run from the base and gather at the tip
  float g=ns(u*17.+seedf*40.+.6*sin(v*3.))*.6+ns(u*41.+seedf*11.)*.4;
  c*=1.-.105*(g-.35)*smoothstep(.05,.5,v)*(1.-.4*au);
  c=mix(c,c*vec3(.97,.90,.92),(1.-smoothstep(0.,.055,au))*.35*smoothstep(1.,.3,v));
  float sh=mix(.60,1.06,smoothstep(.12,.98,d));
  sh*=mix(.74,1.,smoothstep(.0,.42,v));                       // soft shade where petals meet
  c*=mix(vec3(.84,.69,.71),vec3(1.),smoothstep(.55,1.02,sh))*mix(1.,sh,.55);
  c+=vec3(1.,.80,.70)*back*.16;                                // daylight through the petal
  c+=vec3(1.,.88,.62)*glow*(.27*exp(-3.2*length(W-vec3(0.,.42,0.)))+.06);
  float rim=pow(1.-max(dot(n,V),0.),2.5);c+=vec3(1.,.95,.92)*rim*.13;
  // the edges dissolve
  float wr=.68*(.13+.87*pow(v,.72))*pow(max(1.-pow(v,3.1),0.),.6),edge=min((1.-au)*wr,(1.-v)*.95)+.018*(ns(v*9.+u*4.+seedf*50.)-.5);
  edge+=.22*(1.-smoothstep(.04,.30,v));al=smoothstep(.0,.19,edge)*smoothstep(.0,.24,abs(dot(n,V)))*mix(.97,.93,v);
 }else if(kind<1.5){
  float v=q.y,t=(q.x+1.)*3.14159;c=mix(vec3(.80,.80,.42),vec3(.96,.90,.52),v);
  if(v>.64){float rr=1.-(v-.62)/.38;vec2 z=vec2(cos(t),sin(t))*rr*2.6;vec2 f=fract(z+.5)-.5;c=mix(c,vec3(.66,.60,.28),(1.-smoothstep(.13,.24,length(f)))*.75);}
  c*=.72+.42*d;c+=vec3(1.,.86,.5)*glow*.22;
 }else if(kind<2.5){
  float v=q.y,t=(q.x+1.)*3.14159;float vein=pow(abs(cos(t*7.+.5*sin(t*3.)+.25*sin(v*9.+t*5.))),70.)*(.5+.5*ns(t*3.));
  c=mix(vec3(.60,.62,.45),vec3(.47,.53,.39),v)*(.93+.14*ns(t*4.+v*5.));c+=vec3(.10,.11,.08)*vein*(1.-v*.7);c*=.72+.4*d;
  c*=mix(.62,1.,smoothstep(.12,.8,v));c+=vec3(1.,.86,.6)*glow*.16*(1.-v);
  al=(1.-smoothstep(.45,1.,v))*.82;
 }else{c=mix(vec3(.97,.89,.66),vec3(.93,.72,.38),smoothstep(.74,.88,q.y));c*=.74+.28*q.y;c+=vec3(1.,.86,.62)*glow*.07;al=.92*(1.-smoothstep(.45,1.,abs(q.x)))*(1.-.6*smoothstep(.93,1.,q.y));}
 c=mix(c,c*vec3(1.02,.90,.90)+vec3(.05,.02,.0)*glow,dusk);
 al*=op;gl_FragColor=vec4(min(c,1.)*al,al);}`;
const VS2=VS.replace('attribute vec2 uv;','attribute vec2 uv;attribute vec3 pos;').replace(/void main\(\)\{[\s\S]*$/,'void main(){q=uv;N=vec3(0.,1.,0.);vec3 p=pos*vec3(C.x*C.w,C.x,C.x*C.w);p.y+=C.y;W=p;gl_Position=M*vec4(p,1.);}');
function prog(v,f){const p=gl.createProgram();for(const [t,s] of [[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))console.error(gl.getShaderInfoLog(o));gl.attachShader(p,o)}gl.linkProgram(p);const u={};for(const n of ['M','A','B','C','kind','glow','dusk','op','seedf','eye'])u[n]=gl.getUniformLocation(p,n);return {p,u,uv:gl.getAttribLocation(p,'uv'),pos:gl.getAttribLocation(p,'pos')}}
const G=prog(VS,FS),T=prog(VS2,FS);
const NU=22,NV=34,vb=[],ib=[];
for(let j=0;j<=NV;j++)for(let i=0;i<=NU;i++)vb.push(i/NU*2-1,j/NV);
for(let j=0;j<NV;j++)for(let i=0;i<NU;i++){const a=j*(NU+1)+i;ib.push(a,a+1,a+NU+1,a+1,a+NU+2,a+NU+1)}
const buf=(t,d)=>{const b=gl.createBuffer();gl.bindBuffer(t,b);gl.bufferData(t,d,gl.STATIC_DRAW);return b};
const VB=buf(gl.ARRAY_BUFFER,new Float32Array(vb)),IB=buf(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(ib));
let sd=7;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;
/* golden threads around the heart */
const st=[];for(let s=0;s<230;s++){const th=rnd()*6.283,h=.27+rnd()*.15,o=.13+rnd()*.20,w=.0036+rnd()*.0016,tx=-Math.sin(th),tz=Math.cos(th);const pt=v=>{const r=.10+(o+.05)*Math.pow(v,1.25),W=(v>.78?2.3:1)*w;return [r,h*Math.pow(v,.85),W]};
 for(let k=0;k<6;k++){const a=pt(k/6),b=pt((k+1)/6),f=(p,sg,v)=>st.push(p[0]*Math.cos(th)+tx*p[2]*sg,p[1],p[0]*Math.sin(th)+tz*p[2]*sg,sg,v);f(a,-1,k/6);f(a,1,k/6);f(b,-1,(k+1)/6);f(a,1,k/6);f(b,1,(k+1)/6);f(b,-1,(k+1)/6)}}
const SB=buf(gl.ARRAY_BUFFER,new Float32Array(st)),SN=st.length/5;
/* rows from the heart outwards: how many, length, width, closed pose, open pose, cup closed/open, when it moves */
const R=[[6,.92,.37,.70,-1.50,1.36,-.92,1.7,.92,.26],[7,1.12,.42,.80,-1.70,1.36,-.86,1.6,.90,.18],[8,1.28,.44,.86,-1.85,1.50,-.92,1.5,.86,.10],[8,1.35,.44,.90,-1.95,1.66,-.94,1.45,.78,0]];
const PT=[];R.forEach((r,i)=>{for(let k=0;k<r[0];k++)PT.push({i,r,th:(k+i*.47+(rnd()-.5)*.26)/r[0]*6.2832+.35,L:r[1]*(.93+rnd()*.13),W:r[2]*(.93+rnd()*.15),j:(rnd()-.5)*.13,s:rnd(),d:rnd()*.05})});
const mul=(a,b)=>{const o=new Float32Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++)for(let k=0;k<4;k++)o[c*4+r]+=a[k*4+r]*b[c*4+k];return o};
const el=.45,dist=6.1,eye=[0,.54+Math.sin(el)*dist,Math.cos(el)*dist];
function view(asp){const f=1/Math.tan(.235),n=.1,F=20,p=[f/asp,0,0,0,0,f,0,0,0,0,(F+n)/(n-F),-1,0,0,2*F*n/(n-F),0];
 const c=Math.cos(el),s=Math.sin(el),t=[0,.62,0],v=[1,0,0,0,0,c,s,0,0,-s,c,0,0,-(c*eye[1]-s*eye[2]),-(s*eye[1]+c*eye[2]),1];return mul(new Float32Array(p),new Float32Array(v))}
const ease=x=>{x=Math.min(1,Math.max(0,x));return x*x*x*(x*(x*6-15)+10)},mix=(a,b,t)=>a+(b-a)*t;
const OPEN=11;                                     // seconds for the whole opening
function breath(t){if(t<0)return 0;t%=12;return t<4.4?ease(t/4.4):t<5?1:1-ease((t-5)/6.6)}
let dusk=0,duskTo=0;
function frame(t){
  const w=Math.round(cv.clientWidth*Math.min(devicePixelRatio||1,2)),h=Math.round(cv.clientHeight*Math.min(devicePixelRatio||1,2));
  if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h}
  const o=t/OPEN,br=breath(t-OPEN+.6),grow=ease(o*1.1),g=.18+.42*grow+.40*br;dusk+=(duskTo-dusk)*.06;
  box.style.setProperty('--g',g.toFixed(3));
  gl.viewport(0,0,w,h);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
  if(box.isConnected===false)return;const M=view(w/h),sc=(.90+.10*grow)*(1+.045*br),y0=.16;
  const use=(q,k,op,s)=>{gl.useProgram(q.p);const u=q.u;gl.uniformMatrix4fv(u.M,false,M);gl.uniform3fv(u.eye,eye);gl.uniform1f(u.kind,k);gl.uniform1f(u.glow,g);gl.uniform1f(u.dusk,dusk);gl.uniform1f(u.op,op);gl.uniform1f(u.seedf,s);gl.uniform4f(u.C,sc,k===2?0:y0,1.55,.55+.45*grow)};
  const grid=()=>{gl.bindBuffer(gl.ARRAY_BUFFER,VB);gl.enableVertexAttribArray(G.uv);gl.vertexAttribPointer(G.uv,2,gl.FLOAT,false,0,0);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,IB)};
  const draw=()=>gl.drawElements(gl.TRIANGLES,ib.length,gl.UNSIGNED_SHORT,0);
  grid();if(!opt.bare){use(G,2,1,0);gl.uniform4f(G.u.A,0,1,1,1);gl.uniform4f(G.u.B,0,1,0,0);draw();}if(opt.leaf)return;
  const list=PT.map(p=>{const r=p.r,x=ease((o-r[9]*.62-p.d)/(.72)),a=mix(r[3],r[5],x)+p.j*x+br*(.025+.022*p.i),b=mix(r[4],r[6],x)+br*.03;
    const reach=p.L*Math.sin(Math.max(.2,a+b*.5));return {p,a,b,cup:mix(r[7],r[8],x),z:Math.sin(p.th)*reach*Math.cos(el)+(p.L*Math.cos(a+b*.5))*Math.sin(el)*.0}});
  list.push({z:0});list.sort((a,b)=>a.z-b.z);
  gl.enable(gl.CULL_FACE);
  for(const q of list){
    if(!q.p){gl.disable(gl.CULL_FACE);grid();use(G,1,1,0);draw();
      use(T,3,1,0);gl.bindBuffer(gl.ARRAY_BUFFER,SB);gl.enableVertexAttribArray(T.pos);gl.vertexAttribPointer(T.pos,3,gl.FLOAT,false,20,0);gl.enableVertexAttribArray(T.uv);gl.vertexAttribPointer(T.uv,2,gl.FLOAT,false,20,12);gl.drawArrays(gl.TRIANGLES,0,SN);gl.disableVertexAttribArray(T.pos);grid();gl.enable(gl.CULL_FACE);continue}
    const p=q.p;use(G,0,1,p.s);gl.uniform4f(G.u.A,q.a,q.b,p.L,p.W);gl.uniform4f(G.u.B,p.th,q.cup,p.s,.05+.03*p.i);
    // far side of the cup first, then the near side
    gl.cullFace(gl.FRONT);draw();gl.cullFace(gl.BACK);draw();
  }
  gl.disable(gl.CULL_FACE);
}
const still=matchMedia('(prefers-reduced-motion:reduce)').matches;
let t0=null,held=null,on=true;
function loop(n){requestAnimationFrame(loop);if(held!==null||!on||!gl||gl.isContextLost())return;if(t0===null){frame((opt.from||0)*OPEN);if(opt.now||!window.kcGate)t0=n+(opt.wait||400);return}frame(still?OPEN*1.2:Math.max(0,(n-t0)/1000+(opt.from||0)*OPEN))}
new IntersectionObserver(e=>{on=e[0].isIntersecting}).observe(box);
requestAnimationFrame(loop);
return {at:s=>{held=s;if(s!==null)frame(s)}};
};
