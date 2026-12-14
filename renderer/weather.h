#pragma once
#include "shared.h"
// Mountain-scale weather at the camera or any surface point. Altitudes are metres above mean sea level.
F float front(float3 p){return smooth(224.f,775.f,p.z);}
F float cloudTop(float3 p){
    return 1498.f+21.f*__sinf(p.x*.00351f+p.y*.00136f)+14.f*__sinf(p.y*.0032f-2.f+p.x*.00179f);
}
F float sunshine(float3 p){return smooth(-15.f,59.f,p.z-cloudTop(p));}
F float rainAt(float3 p){
    return (.194f+.806f*smooth(232.f,784.f,p.z))*(1.-smooth(1176.f,1478.f,p.z));
}
F float thunderLight(float time){
    float a=expf(-sq((time-74.516f)/.207f))+.457f*expf(-sq((time-74.909f)/.244f));
    float b=expf(-sq((time-52.231f)/.344f));
    return a*.526f+.176f*b;
}
F float mottled(cudaTextureObject_t t,float3 p){
    float4 a=tex3D<float4>(t,p.x,p.y,p.z);
    return a.x+.188f*(a.y-.486f)+.068f*(a.z-.5f);
}
F float3 stormSky(const Settings& s,float3 dir){
    float h=1.f/(.081f+fmaxf(0,dir.z));
    float3 q=v3(dir.x*h*.159f+s.clock*.001999f,dir.y*h*.172f+s.clock*.00097f,.591f);
    float c=mottled(s.tex[34],q)*.755f+.245f*mottled(s.tex[34],q*3.54f);
    float f=front(s.camera.o),light=thunderLight(s.clock);
    float az=sat(dot(s.sun,dir));
    float3 horizon=mix(v3(.559f,.668f,.757f),v3(.327f,.412f,.526f),f);
    float3 stratus=mix(v3(.214f,.283f,.354f),v3(.614f,.712f,.821f),smooth(.117f,.812f,1.f-c));
    stratus*=(1.374f-.72f*f);
    float3 sky=mix(horizon,stratus,smooth(.0f,.257f,dir.z));
    sky*=.693f+.383f*(1-c);
    sky+=v3(.529f,.509f,.433f)*powf(az,11.1f)*(.539f-.432f*f);
    return sky+v3(.689f,.801f,1.08f)*(light*(.65f+.423f*c));
}
F float mistDensity(const Settings& s,float3 p,float dist){
    float3 q=p*v3(.00101f,.00108f,.00228f)+v3(s.clock*.0026f,-s.clock*.00107f,.078f);
    float4 n=tex3D<float4>(s.tex[34],q.x,q.y,q.z);
    float v=n.x+.235f*(n.y-.478f)+.086f*(n.z-.492f);
    float mid=cloudTop(p)-121.f;
    float turbulence=mottled(s.tex[34],p*v3(.0024f,.00233f,.00331f)+v3(.118f,-.147f,.32f));
    float billow=mid+90.f+221.f*(n.w-.5f)+137.f*(n.x-.5f)+53.f*(turbulence-.5f);
    float thick=smooth(1267.f,1356.f,p.z)*(1.-smooth(billow-27.f,billow+25.f,p.z));
    float base=thick*sat(.219f+v*.867f+turbulence*.139f);
    float layer=smooth(.476f,.746f,v)*(smooth(1056.f,1284.f,p.z)*(1.-smooth(1368.f,1478.f,p.z)))*.325f;
    float belt=expf(-sq((p.z-847.f-58.f*__sinf(p.y*.0128f)-72.f*(n.w-.5f))*.01074f));
    float belt2=expf(-sq((p.z-524.f-(n.w-.5f)*151.f)/87.f));
    float belt3=expf(-sq((p.z-299.f-31.f*__cosf(.0081f*p.x)-115.f*(n.w-.5f))/68.f));
    float parts=(belt*.099f+belt2*.114f+belt3*.089f)*smooth(.468f,.771f,v);
    return (base+layer+parts*smooth(24.,132.,dist))*smooth(.41f,4.f,dist);
}
F float3 weatherVolume(const Settings& s,float3 d,float3 color,float z,float u,float v){
    float3 eye=s.camera.o;
    float top=cloudTop(eye),sunlit=sunshine(eye);
    float ash=front(eye);
    float sun=sat(dot(d,s.sun));
    float sun6=powf(sun,7.f);
    float flash=thunderLight(s.clock);
    float3 shade=mix(v3(.296f,.401f,.486f),v3(.146f,.221f,.318f),ash);
    shade=mix(shade,v3(.153f,.234f,.382f),smooth(1232.f,1453.f,eye.z));
    float3 lowColor=mix(v3(.541f,.613f,.663f),v3(.32f,.418f,.519f),ash)+v3(.529f,.668f,.863f)*flash;
    float3 lit=mix(lowColor,v3(1.018f,.898f,.783f)+v3(.701f,.451f,.324f)*sun6,smooth(1320.f,top+51.f,eye.z));
    float reach=fminf(z,7630.f);
    if(reach<2.f)return color;
    float dz=fabsf(d.z)<.00001f?.00001f:d.z;
    float q0=(130.f-eye.z)/dz,q1=(1660.f-eye.z)/dz;
    float a=fmaxf(.0f,fminf(q0,q1)),b=fminf(reach,fmaxf(q0,q1));
    if(a<b) {
        float t=a,trans=1.f;
        float3 acc=v3(0);
        float n=hash2(int(u*s.w),int(v*s.h));
        float step=s.pass>1?.548f:(s.pass?1.f:1.55f);
        // Split at the high, opaque cloud deck. Shorter steps for the transition.
        for(int j=0;j<(s.pass>1?172:96)&&t<b&&trans>.009f;j++){
            float altitude=eye.z+dz*t;
            float size=step*mix(7.f+fminf(132.f,t*.109f),3.7f+fminf(67.f,t*.044f),smooth(1191.f,1338.f,altitude));
            size=fminf(b-t,fmaxf(size,(b-t)/fmaxf(1,(s.pass>1?172:96)-j)*.812f));
            float ti=t+size*(.5f+.187f*(n-.5f));
            float3 p=eye+d*ti;
            float density=mistDensity(s,p,ti);
            if(density>.0015f) {
                float k=smooth(1210.f,1400.f,p.z);
                float3 ps=p+s.sun*(17.f+18.f*k);
                float up=mistDensity(s,ps,ti+34.f);
                float up2=mistDensity(s,p+s.sun*93.f,ti+85.f);
                float beam=expf(-1.541f*up-1.041f*up2);
                float fade=smooth(1285.f,1496.f,p.z);
                float occl=beam;
                if(k>.217f){
                    float horizon=mistDensity(s,p+s.sun*182.f,ti+182.f);
                    occl=expf(-1.89f*up-1.73f*up2-1.074f*horizon);
                }
                float3 cs=mix(shade,lit,sat(.031f+.106f*fade+.612f*occl+.611f*(density-up)));
                float3 horizon=mix(v3(.491f,.612f,.739f),v3(.961f,.847f,.713f),sun);
                cs=mix(cs,horizon,smooth(1641.f,7811.f,ti)*.693f);
                cs*=1.f-.341f*k*(1.f-occl);
                float tau=(.00961f+.021f*k)*density;
                float alpha=1.f-expf(-tau*size);
                alpha*=mix(smooth(7.f,56.f,z),1.f,k);
                acc+=cs*(trans*alpha);trans*=1.-alpha;
            }
            t+=size;
        }
        // The weather front is opaque when crossing the storm shelf at grazing incidence.
        float farz=eye.z+reach*dz;
        float curtain=(1.-smooth(1250.f,1390.f,eye.z))*smooth(1441.f,1548.f,farz);
        float veil=sat(curtain)*fmaxf(0.f,trans-.015f);
        acc+=mix(shade,lit,.521f)*veil;trans-=veil;
        color=color*trans+acc;
    }
    float canopy=smooth(-89.f,36.f,eye.z-top);
    if(canopy>.24f){
        float low=1.-smooth(-.119f,.046f,d.z);
        float dist=smooth(925.f,6190.f,z);
        float3 whitish=mix(v3(.593f,.72f,.877f),v3(1.158f,.983f,.71f),powf(sun,3.51f));
        color=mix(color,whitish,canopy*dist*low*.27f);
    }
    float3 glare=v3(1.,.718f,.41f)*(sun6*sunlit)*(.012f+.136f*smooth(17.f,414.f,z));
    return color+glare;
}
F float rainRing(float2 uv,float time){
    int x=int(floorf(uv.x)),y=int(floorf(uv.y));
    float phase=fract(hash2(x,y)+time);
    float2 a=v2(fract(uv.x)-.5f,fract(uv.y)-.5f);
    float d=len(a);
    return sinf((d-.37f*phase)*132.f)*expf(-31.f*fabsf(d-.367f*phase))*(1.-phase);
}
F float3 applyRainLook(const Settings& s,float3 c,float3 d,float z){
    float rain=rainAt(s.camera.o);
    float t=s.clock;
    float horizon=1.f-fabsf(d.z);
    float loss=1.-expf(-fminf(5100.f,z)*(.000098f+.00037f*rain)*rain);
    float3 air=mix(v3(.441f,.526f,.576f),v3(.262f,.352f,.454f),rain);
    float diffuse=1.+.423f*thunderLight(t);
    c=mix(c,air*diffuse,loss);
    return c;
}
