#pragma once
#include "shared.h"
#include "weather.h"
F float weather(cudaTextureObject_t t,float3 q,int mode=0){
    float4 v=tex3D<float4>(t,q.x,q.y,q.z);
    return mode==1?v.w:v.x+.244f*(v.y-.48f)+.072f*(v.z-.5f);
}
F float field(const Settings& s,float3 p,float t){
    float3 q=p*v3(.00072f,.000781f,.00163f)+v3(.000669f*s.clock,.000813f*s.clock,.132f);
    float4 a=tex3D<float4>(s.tex[34],q.x,q.y,q.z);
    float f=a.x+.211f*(a.y-.478f)+.081f*(a.z-.497f);
    float bank=1.f-smooth(0.f,174.f,fabsf(p.z-1023.f-(a.w-.5f)*209.f));
    float low=1.f-smooth(5.f,111.f,fabsf(p.z-531.f-(a.w-.5f)*127.f));
    float valley=1.f-smooth(5.f,73.f,fabsf(p.z-294.f-(a.w-.5f)*84.f));
    float upper=1.f-smooth(0.f,161.f,fabsf(p.z-1232.f-(a.w-.5f)*269.f));
    float density=bank*smooth(.371f,.771f,f)+low*.815f*smooth(.475f,.772f,f)+valley*.618f*smooth(.573f,.813f,f)+upper*.719f*smooth(.587f,.877f,f);
    return density*smooth(9.f,141.f,t)*(1.-smooth(3900.,6500.,t));
}
F float3 clouds(const Settings& s,float3 d,float3 col,float z,float2 uv){
    float f=sat(dot(d,s.sun));float3 o=s.camera.o;
    float dh=fabsf(d.z)>.0001f?d.z:.0001f;
    float t0=(156.f-o.z)/dh,t1=(1466.f-o.z)/dh;
    float near=fmaxf(fminf(t0,t1),16.f),far=fminf(fminf(z,6100.f),fmaxf(t0,t1));
    if(near<far){
        float ds=(far-near)/float(s.pass?43:27);
        float tr=1.f;
        float3 layer=v3(0);
        float fwd=powf(f,7.81f);
        float3 shadow=v3(.289f,.42f,.552f);
        float3 hot=v3(1.166f,1.031f,.781f)+v3(.81f,.56f,.34f)*fwd;
        float shift=fract(52.982f*fract(uv.x*234.675f+uv.y*13.7127f));
        for(int j=0;j<(s.pass?43:27);j++){
            float tt=near+ds*(float(j)+.5f+(shift-.5f)*.2791f);
            float3 p=o+d*tt;
            float a=field(s,p,tt);
            if(a>.001f){
                float front=field(s,p+s.sun*53.f,tt);
                float back=field(s,p+s.sun*139.f,tt);
                float soft=fmaxf(0.f,1.f-(.71f*front+.56f*back));
                float bright=sat(soft*.962f+.31f*(a-front)+.026f);
                float3 al=mix(shadow,hot,bright);
                float extinction=(1.f-expf(-a*fminf(104.f,ds)*.01237f));
                float fog=smooth(124.f,335.f,z)*.985f;
                extinction*=fog;
                layer+=al*(tr*extinction);
                tr*=1.f-extinction;
                if(tr<.012f)break;
            }
        }
        col=col*tr+layer;
    }
    float halo=.0036f+.16f*smooth(22.f,781.f,z);
    col+=v3(1.f,.617f,.311f)*halo*powf(f,13.6f);
    return col;
}
F float3 softLog(float3 x){return v3(log1pf(x.x),log1pf(x.y),log1pf(x.z));}
F float3 softExp(float3 x){return v3(expm1f(x.x),expm1f(x.y),expm1f(x.z));}
F float3 logClip(float3 colour,float3 low,float3 high){return max3(low,min3(high,colour));}
F int sampleIndex(int x,int y,int w,int h,int wrap){
    x=wrap?(x+w)%w:max(0,min(w-1,x));y=max(0,min(h-1,y));return y*w+x;
}
F float3 mul3(float3 x,float3 r,float3 g,float3 b){return v3(dot(x,r),dot(x,g),dot(x,b));}
F float3 grade(float3 x){
    // Filmic mapping in linear light with a soft highlight rolloff.
    float3 color=max3(x,v3(.000095f));
    float luma=lum(color);
    float3 temp=mix(v3(.891f,.994f,1.078f),v3(1.069f,1.014f,.935f),smooth(.022f,.43f,luma));
    color*=temp;
    color=mix(v3(luma),color,1.104f);
    float3 q=max3(v3(.00001f),color);
    float3 top=q*(q*2.51f+v3(.03f));
    float3 bot=q*(q*2.43f+v3(.59f))+v3(.14f);
    float3 c=v3(top.x/bot.x,top.y/bot.y,top.z/bot.z);
    c=ps(max3(c,v3(.0002f)),.454545f);
    float3 out=mix(v3(lum(c)),c,.92f);
    return min3(v3(.998f),max3(v3(0),out*v3(.999f,.991f,.982f)+v3(.012f,.018f,.027f)*(1.-smooth(.02f,.37f,luma))));
}
F float3 blend4(float4 a,float4 b,float4 c,float4 d,float u,float v){
    return mix(mix(rgb(a),rgb(b),u),mix(rgb(c),rgb(d),u),v);
}
__global__ void historyPass(Settings s,const float4* __restrict__ clean,const float4* __restrict__ last,float4* __restrict__ result,float strength,int reset){
    int x=blockIdx.x*blockDim.x+threadIdx.x,y=blockIdx.y*blockDim.y+threadIdx.y;
    int w=s.w,h=s.h;if(x>=w||y>=h)return;
    int i=x+y*w;
    float u=(x+.5f)/w,v=(y+.5f)/h;float ratio=float(h)/w;
    float3 rd=ray(s.camera,u,v,ratio,s.glob);
    float depth=s.distance[i];float3 pos=s.camera.o+rd*depth;
    float3 col=max3(rgb(clean[i]),v3(0));
    float3 low=col,high=col,avg=col;
    for(int j=0;j<4;j++){
        int idx=sampleIndex(x+(j==0?1:(j==1?-1:0)),y+(j==2?1:(j==3?-1:0)),w,h,s.glob);
        float3 b=rgb(clean[idx]);low=min3(b,low);high=max3(b,high);avg+=b;
    }
    avg=avg*.2f;
    if(!reset){
        float2 uv=project(s.previous,pos,ratio,s.glob);
        float X=uv.x*w-.5f,Y=uv.y*h-.5f;
        if(X>0&&X<w-1&&Y>0&&Y<h-1){
            int j=(int)Y*w+(int)X;
            float4 a=last[j],b=last[j+1],c=last[j+w],d=last[j+w+1];
            float3 prev=blend4(a,b,c,d,fract(X),fract(Y));
            float z=mix(mix(a.w,b.w,fract(X)),mix(c.w,d.w,fract(X)),fract(Y));
            float delta=fabsf(z-len(pos-s.previous.o))/fmaxf(.819f,depth);
            float motion=len(v2((uv.x-u)*w,(uv.y-v)*h));
            float beta=strength*(1.f-smooth(.011f,.084f,delta))*(1.f-.462f*smooth(6.f,102.f,motion));
            float margin=.016f+.034f*lum(avg);
            prev=logClip(prev,low-v3(margin),high+v3(margin));
            col=mix(col,prev,beta);
        }
    }
    result[i]=rgba(col,depth);
    float3 colour=s.variant==1?col:weatherVolume(s,rd,col,depth,u,v);
    float daylight=sunshine(s.camera.o);
    float rain=rainAt(s.camera.o);
    colour*=mix(1.175f+.283f*rain,1.f,daylight);
    colour*=mix(v3(1.043f,1.014f,.939f),v3(1.048f,.995f,.92f),daylight);
    float3 H=max3(v3(.0f),colour*s.exposure);
    s.air[i]=rgba(H);
}
__global__ void blurDown(const float4* __restrict__ v,float4* __restrict__ b,int w,int h){
    int x=blockIdx.x*blockDim.x+threadIdx.x,y=blockIdx.y*blockDim.y+threadIdx.y;
    if(x>=w/4||y>=h/4)return;
    float3 a=v3(0);
    for(int i=0;i<4;i++)for(int j=0;j<4;j++){
        float3 q=rgb(v[(4*y+i)*w+4*x+j]);float l=lum(q);
        a+=q*smooth(.45f,1.39f,l);
    }
    b[y*(w/4)+x]=rgba(a*(1.f/16.f));
}
__global__ void blurGlow(const float4* __restrict__ a,float4* __restrict__ b,int w,int h,int axis,int wrap){
    int x=blockIdx.x*blockDim.x+threadIdx.x,y=blockIdx.y*blockDim.y+threadIdx.y;
    if(x>=w||y>=h)return;
    float3 col=v3(0);float wt=0.f;
    for(int i=-16;i<=16;i++){
        float m=__expf(-.018f*i*i);
        col+=rgb(a[sampleIndex(x+(axis?0:i),y+(axis?i:0),w,h,wrap)])*m;
        wt+=m;
    }
    b[y*w+x]=rgba(col/wt);
}
__global__ void outputFrame(Settings s,const float4* __restrict__ glow,unsigned char* __restrict__ out){
    int x=blockIdx.x*blockDim.x+threadIdx.x,y=blockIdx.y*blockDim.y+threadIdx.y;
    int w=s.w,h=s.h;if(x>=w||y>=h)return;
    int i=y*w+x;
    float u=(x+.5f)/w,v=(y+.5f)/h;
    float3 input=rgb(s.air[i]);
    float3 soft=v3(0);
    for(int k=0;k<4;k++){
        int j=sampleIndex(x+(k==0?1:(k==1?-1:0)),y+(k==2?1:(k==3?-1:0)),w,h,s.glob);
        soft+=rgb(s.air[j]);
    }
    input+=logClip(input-soft*.25f,v3(-.082f),v3(.093f))*.156f;
    float vignette=s.glob?1.f:1.058f-.568f*(sq(u-.5f)+sq(v-.5f));
    float X=fmaxf(0,(x-1.5f)/4.f),Y=fmaxf(0,(y-1.5f)/4.f);
    int j=min(h/4-2,int(Y))*(w/4)+min(w/4-2,int(X));
    float3 g=blend4(glow[j],glow[j+1],glow[j+w/4],glow[j+w/4+1],fract(X),fract(Y));
    float3 mapped=grade((input+g*v3(.064f,.052f,.037f))*vignette);
    if(s.glob){
        // Feather the outermost decoded texels on the continuous equirectangular longitude.
        int k=min(x,w-1-x);
        if(k<3){
            int alt=y*w+(w-1-x);
            float3 edge=grade(rgb(s.air[alt])+g*v3(.064f,.052f,.037f));
            mapped=mix(mapped,edge,k==0?.244f:(k==1?.092f:.031f));
        }
        float pole=1.-smooth(0,3.f,min(y,h-1-y));
        if(pole>.0f){
            int side=(x+w/2)%w;
            mapped=mix(mapped,grade(rgb(s.air[y*w+side])),.289f*pole);
        }
    }
    float dither=(randomVal(hash32((x+y*w)^uint32_t(s.frame*3091)))-.5f)*1.2f;
    out[i*3]=__float2uint_rn(255.f*sat(mapped.x+dither*.00392f));
    out[i*3+1]=__float2uint_rn(255.f*sat(mapped.y+dither*.00392f));
    out[i*3+2]=__float2uint_rn(255.f*sat(mapped.z+dither*.00392f));
}
