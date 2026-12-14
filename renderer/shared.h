#pragma once
#include <cuda_runtime.h>
#include <optix.h>
#include <stdint.h>

struct Vertex { float3 p; float3 n; float2 uv; };
struct Tri { uint3 t; uint32_t color; };
struct Shape { const Vertex* verts; const Tri* tris; };
struct Cam {
    float3 o;
    float3 r;
    float3 up;
    float3 d;
    float3 forward;
    float3 east;
    float lens;
    float focus;
};
struct Settings {
    OptixTraversableHandle scene;
    const Shape* meshes;
    const float4* variation;
    cudaTextureObject_t tex[64];
    Cam camera,previous,following;
    int w,h,glob,spp,depth,frame,sampleOffset,pass;
    int variant;
    float shutter;
    float clock;
    float3 sun;
    float3 radiance;
    float3 sky;
    float exposure;
    float turbidity;
    float aperture;
    float4* image;
    float4* albedo;
    float4* normal;
    float* distance;
    float4* air;
};
#ifdef __CUDACC__
#define F __device__ __forceinline__
F float3 v3(float x){return make_float3(x,x,x);}
F float3 v3(float x,float y,float z){return make_float3(x,y,z);}
F float2 v2(float x,float y){return make_float2(x,y);}
F float2 v2(float x){return make_float2(x,x);}
F float3 rgb(float4 a){return make_float3(a.x,a.y,a.z);}
F float4 rgba(float3 a,float v=1){return make_float4(a.x,a.y,a.z,v);}
F float3 operator+(float3 x,float3 y){return v3(x.x+y.x,x.y+y.y,x.z+y.z);}
F float3 operator-(float3 x,float3 y){return v3(x.x-y.x,x.y-y.y,x.z-y.z);}
F float3 operator-(float3 x){return v3(-x.x,-x.y,-x.z);}
F float3 operator*(float3 x,float3 y){return v3(x.x*y.x,x.y*y.y,x.z*y.z);}
F float3 operator*(float x,float3 y){return v3(x*y.x,x*y.y,x*y.z);}
F float3 operator*(float3 x,float y){return y*x;}
F float3 operator/(float3 x,float y){return (1.f/y)*x;}
F void operator+=(float3&x,float3 y){x=x+y;}
F void operator*=(float3&x,float3 y){x=x*y;}
F void operator*=(float3&x,float y){x=x*y;}
F float2 operator+(float2 x,float2 y){return v2(x.x+y.x,x.y+y.y);}
F float2 operator-(float2 x,float2 y){return v2(x.x-y.x,x.y-y.y);}
F float2 operator*(float2 x,float y){return v2(x.x*y,x.y*y);}
F float2 operator*(float y,float2 x){return x*y;}
F float2 operator*(float2 x,float2 y){return v2(x.x*y.x,x.y*y.y);}
F float2 operator/(float2 x,float y){return x*(1.f/y);}
F float3 min3(float3 a,float3 b){return v3(fminf(a.x,b.x),fminf(a.y,b.y),fminf(a.z,b.z));}
F float3 max3(float3 a,float3 b){return v3(fmaxf(a.x,b.x),fmaxf(a.y,b.y),fmaxf(a.z,b.z));}
F float dot(float3 x,float3 y){return x.x*y.x+x.y*y.y+x.z*y.z;}
F float dot(float2 x,float2 y){return x.x*y.x+x.y*y.y;}
F float3 cross(float3 a,float3 b){return v3(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
F float len(float3 x){return sqrtf(dot(x,x));}
F float len(float2 x){return sqrtf(dot(x,x));}
F float3 unit(float3 x){return x*rsqrtf(fmaxf(1.e-23f,dot(x,x)));}
F float3 mix(float3 x,float3 y,float f){return x+(y-x)*f;}
F float mix(float x,float y,float f){return x+(y-x)*f;}
F float2 mix(float2 x,float2 y,float f){return x+(y-x)*f;}
F float fract(float a){return a-floorf(a);}
F float sat(float x){return __saturatef(x);}
F float smooth(float a,float b,float x){float t=sat((x-a)/(b-a));return t*t*(3.f-2.f*t);}
F float sq(float x){return x*x;}
F float p5(float x){return x*x*x*x*x;}
F float3 sq(float3 a){return a*a;}
F float3 ps(float3 a,float p){return v3(powf(a.x,p),powf(a.y,p),powf(a.z,p));}
F float maxc(float3 a){return fmaxf(a.x,fmaxf(a.y,a.z));}
F float lum(float3 a){return dot(a,v3(.219f,.703f,.078f));}
F float3 limit(float3 a,float hi){return a*fminf(1.f,hi/fmaxf(1.e-5f,maxc(a)));}
F float3 reflect(float3 d,float3 n){return d-2.f*dot(d,n)*n;}
F unsigned hash32(unsigned x){x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;x^=x>>16;return x;}
F float randomVal(unsigned n){return __uint2float_rn(n>>8)*5.960464477539063e-8f;}
F float hash2(int x,int y){return randomVal(hash32(unsigned(x)*13721u+unsigned(y)*2654435761u));}
F float rand1(unsigned& n){
    n=n*747796405u+2891336453u;
    unsigned word=((n>>((n>>28u)+4u))^n)*277803737u;
    return randomVal((word>>22u)^word);
}
F float2 disc(float a,float b){
    float s,c;__sincosf(6.283185307f*a,&s,&c);
    return sqrtf(b)*v2(c,s);
}
F float3 local(float3 n,float2 q,float z){
    float s=copysignf(1.f,n.z),a=-1.f/(s+n.z),b=n.x*n.y*a;
    return q.x*v3(1.f+s*n.x*n.x*a,s*b,-s*n.x)+q.y*v3(b,s+n.y*n.y*a,-n.y)+n*z;
}
F float3 ray(const Cam& c,float a,float b,float aspect,int pano){
    if(pano){
        float sy,cy,sx,cx;
        __sincosf((a-.5f)*6.283185307f,&sx,&cx);
        __sincosf((.5f-b)*3.14159265f,&sy,&cy);
        return c.east*(cy*sx)+c.forward*(cy*cx)+v3(0,0,sy);
    }
    return unit(c.d+c.r*((2*a-1)*c.lens)+c.up*((1-2*b)*aspect*c.lens));
}
F float2 project(const Cam& c,float3 p,float aspect,int pano){
    float3 q=unit(p-c.o);
    if(pano)return v2(fract(.5f+atan2f(dot(q,c.east),dot(q,c.forward))*.1591549431f),.5f-asinf(fmaxf(-1.f,fminf(1.f,q.z)))*.318309886f);
    float d=dot(q,c.d)*c.lens;
    if(d<=0)return v2(-1,-1);
    return v2(.5f+.5f*dot(q,c.r)/d,.5f-.5f*dot(q,c.up)/(aspect*d));
}
#endif
