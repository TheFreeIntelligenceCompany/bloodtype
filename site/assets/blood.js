// The blood from the launch film: ray-marched drops, dithered to four reds. The pointer pulls a drop along.
{
const canvas = document.getElementById('blood'), hero = canvas.parentElement
const gl = canvas.getContext('webgl2', { antialias: false, powerPreference: 'low-power' })
const FS = `#version 300 es
precision highp float;uniform float t;uniform vec2 r,at;out vec4 o;
float smin(float a,float b,float s){float h=clamp(.5+.5*(b-a)/s,0.,1.);return mix(b,a,h)-s*h*(1.-h);}
float hash(float n){return fract(sin(n*127.1)*43758.5453);}
vec4 ball[12];
float map(vec3 q){float d=length(q)-.62;for(int i=0;i<12;i++)d=smin(d,length(q-ball[i].xyz)-ball[i].w,.5);return smin(d,length(q-vec3(at,.5))-.3,.6)*.85;}
void main(){vec2 u=(gl_FragCoord.xy-r*vec2(.5,.66))/(r.y*.5);float wide=clamp(r.x/r.y,.62,1.7);
 for(int i=0;i<12;i++){float f=float(i);vec3 v=normalize(vec3(hash(f)-.5,hash(f+20.)-.5,hash(f+40.)-.5));
  v*=(1.15+.55*sin(t*(.21+.1*hash(f+9.))+f*2.4));v.x*=wide;ball[i]=vec4(v.x+.2*sin(t*.4+f),v.y+.2*cos(t*.33+f*1.7),v.z*.6,.16+.32*hash(f+60.));}
 vec3 ro=vec3(0,0,4.6),rd=normalize(vec3(u,-1.9));float d=1.8,h;bool hit=false;
 for(int i=0;i<56;i++){h=map(ro+rd*d);if(h<.004){hit=true;break;}d+=h;if(d>8.)break;}
 float c=.09*exp(-1.3*length(u));
 if(hit){vec3 q=ro+rd*d;vec2 e=vec2(.004,0);vec3 n=normalize(vec3(map(q+e.xyy)-map(q-e.xyy),map(q+e.yxy)-map(q-e.yxy),map(q+e.yyx)-map(q-e.yyx)));
  vec3 l=normalize(vec3(-.6,.8,.7));float df=max(dot(n,l),0.),sp=pow(max(dot(reflect(rd,n),l),0.),24.),fr=pow(1.-max(dot(n,-rd),0.),3.);c=(.13+.62*df+1.1*sp+.35*fr)*exp(-.10*max(d-4.,0.));}
 ivec2 g=ivec2(gl_FragCoord.xy)&7;int b=0;for(int i=0;i<3;i++){int x=(g.x>>i)&1,y=(g.y>>i)&1;b|=((x^y)<<(2*(2-i)+1))|(y<<(2*(2-i)));}
 float k=clamp(floor(c*3.+(float(b)+.5)/64.),0.,3.);
 o=vec4(k<.5?vec3(9.)/255.:k<1.5?vec3(75.,16.,28.)/255.:k<2.5?vec3(220.,31.,58.)/255.:vec3(255.,122.,138.)/255.,1.);}`
const VS = `#version 300 es
void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.-1.,0,1);}`
const start = () => {
  const program = gl.createProgram()
  for (const [kind, source] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]]) {
    const s = gl.createShader(kind); gl.shaderSource(s, source); gl.compileShader(s); gl.attachShader(program, s)
  }
  gl.linkProgram(program)
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) return
  gl.useProgram(program)
  hero.classList.add('live')
  const at = n => gl.getUniformLocation(program, n), T = at('t'), R = at('r'), P = at('at')
  const still = matchMedia('(prefers-reduced-motion:reduce)')
  let aim = [1.3, .5], now = [1.3, .5], seen = true, last = 0
  const draw = ms => {
    now = now.map((v, i) => v + (aim[i] - v) * .07)
    gl.uniform1f(T, 7 + ms / 1000); gl.uniform2f(R, canvas.width, canvas.height); gl.uniform2f(P, ...now)
    gl.drawArrays(gl.TRIANGLES, 0, 3)
  }
  const size = new ResizeObserver(() => {
    const w = hero.clientWidth, h = hero.clientHeight, cell = Math.max(2, Math.sqrt(w * h / 230000))
    canvas.width = Math.round(w / cell); canvas.height = Math.round(h / cell); gl.viewport(0, 0, canvas.width, canvas.height); draw(last)
  })
  size.observe(hero)
  const loop = ms => {
    if (!seen || still.matches || document.hidden) return
    if (ms - last > 32) { last = ms; draw(ms) }
    requestAnimationFrame(loop)
  }
  const wake = () => requestAnimationFrame(loop)
  const watch = new IntersectionObserver(([e]) => { if (e.isIntersecting && !seen) { seen = true; wake() } else seen = e.isIntersecting })
  watch.observe(hero)
  still.onchange = wake
  document.addEventListener('visibilitychange', () => document.hidden || wake())
  hero.addEventListener('pointermove', e => { const b = hero.getBoundingClientRect()
    aim = [((e.clientX - b.left) / b.width - .5) * 2 * b.width / b.height * 2.15, (.34 - (e.clientY - b.top) / b.height) * 2 * 2.15] })
  wake()
}
if (gl) start()
}
