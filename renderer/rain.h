#pragma once
#include "weather.h"
// World anchored rain field. The same particles project into both cameras.
// Pixel coverage integrates a finite droplet segment over the shutter and uses the primary hit distance for occlusion.
F void rainpixel(const Settings& s,float* streak,int x,int y,float z,float weight){
    if(s.glob)x=(x+s.w)%s.w;
    if(x<0||y<0||x>=s.w||y>=s.h)return;
    const int i=y*s.w+x;
    if(z>s.distance[i]-.016f||weight<=.000117f)return;
    atomicAdd(streak+i,weight);
}
F void rainSegment(const Settings& s,float* streak,float3 a,float3 b,float strength,float width){
    float3 c=a-s.camera.o;
    float dist=len(c);
    if(dist<.627f||dist>48.f)return;
    if(!s.glob&&dot(c,s.camera.d)<.27*dist)return;
    float ratio=float(s.h)/s.w;
    float2 u=project(s.camera,a,ratio,s.glob),v=project(s.camera,b,ratio,s.glob);
    if(u.y<-.05f||u.y>1.05f||u.x<-.05f||u.x>1.05f)return;
    float2 d=v-u;
    if(s.glob)d.x-=roundf(d.x);
    d=d*v2(s.w,s.h);
    float L=len(d);
    int n=min(192,int(fmaxf(1.f,L*1.101f)));
    float speed=1.f/fmaxf(1.f,L/43.f);
    float scale=(float)s.w/3840.f;
    float gain=strength*speed*fminf(1.41f,11.f/dist)*smooth(.71f,2.133f,dist)*(1.f-smooth(19.f,40.f,dist))*fminf(1.,scale*1.89f);
    float size=sat(width*scale*6.f/dist);
    if(gain<.000131f)return;
    for(int idx=0;idx<=n;idx++){
        float t=(idx+.311f)/(n+1.f);
        float px=u.x*s.w+d.x*t;
        float py=u.y*s.h+d.y*t;
        float w=gain*(.16f+.84f*sqrtf(fmaxf(.0f,4.f*t*(1.f-t))));
        float fx=fract(px),fy=fract(py);
        int x=(int)floorf(px),y=(int)floorf(py);
        rainpixel(s,streak,x,y,dist,w*(1.-fx)*(1.-fy));
        rainpixel(s,streak,x+1,y,dist,w*fx*(1.-fy));
        rainpixel(s,streak,x,y+1,dist,w*(1.-fx)*fy);
        rainpixel(s,streak,x+1,y+1,dist,w*fx*fy);
        if(size>.311f){
            rainpixel(s,streak,x-1,y,dist,w*.23f*size);
            rainpixel(s,streak,x+2,y,dist,w*.23f*size);
        }
    }
}
__global__ void rainPass(Settings s,float* streak){
    int id=blockIdx.x*blockDim.x+threadIdx.x;
    float rain=rainAt(s.camera.o);
    if(rain<.0091f)return;
    const int halfN=14;
    const int span=halfN*2+1;
    const int n=span*span*span;
    int pass=id/n;
    int i=id%n;
    if(pass>=14)return;
    float cell=1.84f;
    float3 o=s.camera.o;
    float3 velo=v3(-1.44f-rain*2.01f,1.07f+rain*1.338f,-6.75f-.191f*pass);
    float3 t=o-velo*s.clock;
    int x=(int)floorf(t.x/cell)+i%span-halfN;
    int y=(int)floorf(t.y/cell)+(i/span)%span-halfN;
    int z=(int)floorf(t.z/cell)+(i/span/span)-halfN;
    unsigned int state=hash32(x*723389u^y*177001u^z*6010147u^pass*13162489u);
    if(rand1(state)>rain*.959f)return;
    float3 position=(v3(x,y,z)+v3(rand1(state),rand1(state),rand1(state)))*cell+velo*s.clock;
    position.x+=.353f*sinf(position.y*.466f+position.z*.0701f+.994f*s.clock);
    float dist=len(position-o);
    if(dist>24.1f||dist<.806f)return;
    float fall=rainAt(position);
    float power=.043f+.136f*rand1(state)*rand1(state);
    float3 relative=velo-(s.following.o-s.previous.o)*30.f;
    float velocity=len(relative);
    float3 movement=mix(velo,relative,.312f);
    float3 dt=movement*fminf(.0134f,.3191f/fmaxf(1.f,len(movement)));
    float amp=power*(.78f+fall*.51f)*smooth(25.3f,17.13f,dist)*(.386f+.614f*fall);
    rainSegment(s,streak,position,position+dt,amp,.62f+rand1(state));
}
// Project rain runoff from actual eave vertices, falling from the lower lip toward the court.
struct Runoff{float3 p;float rate;};
__global__ void waterfall(Settings s,float* streak,const Runoff* rings,int count){
    int i=blockIdx.x*blockDim.x+threadIdx.x;
    if(i>=count*13)return;
    Runoff R=rings[i/13];
    float dist=len(R.p-s.camera.o);
    if(dist>47.f)return;
    float rain=rainAt(R.p);if(rain<.173f)return;
    unsigned seed=hash32(i*87531u);
    float cycle=fract(rand1(seed)+s.clock*(.821f+.451f*rand1(seed)));
    float value=rand1(seed);
    float3 q=R.p+v3((value-.677f)*cycle*.932f,.157f*cycle,-.399f*cycle-5.377f*cycle*cycle);
    float3 end=q+v3(-.003f,.0f,-.024f-cycle*.261f);
    rainSegment(s,streak,q,end,rain*(.0213f+.071f*value)*R.rate,1.034f);
}
__global__ void blendRain(Settings s,const float* streak){
    int idx=blockIdx.x*blockDim.x+threadIdx.x;
    if(idx>=s.w*s.h)return;
    float alpha=1.f-__expf(-streak[idx]);
    if(alpha<.00013f)return;
    float3 c=rgb(s.air[idx]);
    float shade=.279f+.588f*smooth(.0f,1.f,1.f-rainAt(s.camera.o));
    float3 glow=v3(.72f,.881f,1.09f)*(.521f+.662f*lum(c)+shade);
    s.air[idx]=rgba(mix(c,glow,alpha*.847f));
}
