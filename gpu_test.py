"""Compare High fog density and sunlight on two local packs. GPL-3.0-only."""
from zipfile import ZipFile
import sys, statistics

import moderngl as gl,numpy as np
ctx=gl.create_standalone_context(require=430)
print(ctx.info['GL_RENDERER'])

from PIL import Image
import io
tex=ctx.texture((256,256),4,Image.open(io.BytesIO(ZipFile(sys.argv[1]).read('shaders/texture/Noise2D_256x.png'))).convert('RGBA').tobytes())
tex.use()

def compile_test(path):
    z=ZipFile(path)
    f=z.read('shaders/lib/Atmosphere/VolumetricFog.glsl').decode()
    n=z.read('shaders/lib/Head/Noise.inc').decode()
    noise=n[n.index('float Get3DNoiseSmooth'):].split('}')[0]+'}'
    density=f.split('#elif FOG_TYPE == 2')[1].split('#else')[0]
    loop=f.split('float fogDensity = airDensity;')[1].split('#ifdef DYNAMIC_WEATHER')[0].split('#ifdef VOLUMETRIC_FOG')[1]
    light=f.split('#if defined VOLUMETRIC_FOG && FOG_TYPE > 1')[1].split('float stepTransmittance')[0]
    return ctx.program(vertex_shader="""#version 430
void main(){gl_Position=vec4(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.,0.,1.);}""",fragment_shader="""#version 430
 #define FOG_TYPE 2
 out vec4 result;

 uniform sampler2D noisetex;
 uniform float height;
 const float noiseTexturePixelSize=1./256.,SEA_LEVEL=63.,rLOG2=1.4426950408889634;
 const vec3 volFogWind=vec3(.32,.21,.77);
 #define saturate(x) clamp((x),0.,1.)
 #define expf(x) exp2((x)*rLOG2)
 #define oneMinus(x) (1.-(x))
 vec3 curve(vec3 x){return x*x*(3.-2.*x);}
 """+noise+density+"""
 void main(){
 uint k=uint(gl_FragCoord.x)+1024u*uint(gl_FragCoord.y);
 vec2 uv=vec2(k%1024u,k/1024u)/1024.;
 vec3 rayPosition=vec3(uv.x*720.-360.,height+uv.y*120.,uv.y*320.);
 vec3 worldLightVector=normalize(vec3(.5,height>0.?1.:-1.,.2));
 float LdotV01=uv.x,phases1=.35,phases2=.21,phases3=.1,phases4=.065,airDensity=.001,mistDensity=.002;
 vec3 shadow=uv.x<.25?vec3(0.):(uv.x<.5?vec3(.2,.5,0.):vec3(1.));
 """+loop+"""
 float raw=density;
 density=(density+.35)*mistDensity;
 """+light+"""
 result=vec4(shadow,raw);
 }""")
a,b=map(compile_test,sys.argv[1:3])
fb=ctx.simple_framebuffer((1024,1024),components=4,dtype='f4')
fb.use()
vaos=[ctx.vertex_array(p,[]) for p in (a,b)]
for mip in [False,True]:
    if mip:tex.build_mipmaps()
    for h in [-120.,0.,60.,100.,180.]:
        times=[[],[]]
        for i in range(14):
            for j in [i%2,1-i%2]:
                p=[a,b][j]
                p['height'].value=h
                q=ctx.query(time=True)
                with q:vaos[j].render(vertices=3)
                ctx.finish()
                if i>2:times[j].append(q.elapsed/1e6)
                if i==0:
                    x=np.frombuffer(fb.read(components=4,dtype='f4'),dtype='f4')
                    if j==0:ref=x
                    elif not np.array_equal(x,ref): raise ValueError((mip,h,np.count_nonzero(ref!=x),np.max(abs(ref-x))))
        print(mip,h,'matched, median ms',*[statistics.median(t) for t in times])
