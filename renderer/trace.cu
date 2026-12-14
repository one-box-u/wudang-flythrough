#include "shared.h"
#include "weather.h"
#include <optix_device.h>
extern "C" __constant__ Settings P;
constexpr float PI=3.14159265358979f;
struct Hit {float t; unsigned int index,object,inst; float2 uv; float3 n; };
struct Mat {float3 base,n,glow;float rough,metal,trans,spec;int k;};
F float4 sample(int t,float2 uv,float lod=0){
    return tex2DLod<float4>(P.tex[t],uv.x,uv.y,fmaxf(0.f,lod));
}
F float3 tex(int t,float2 uv,float lod=0){return rgb(sample(t,uv,lod));}
F float gnoise(float2 p){return sample(33,p/1024.f).x;}
F float3 skycol(float3 d,float l=0.f){
    float2 st=v2(atan2f(d.y,d.x)*.159154943f+.599362f-atan2f(P.sun.y,P.sun.x)*.159154943f,.5f-asinf(fminf(.9999999f,fmaxf(-.9999999f,d.z)))*.3183098862f
      +(asinf(P.sun.z)-.661131f)*.318309886f);
    float3 t=tex(0,st,l);
    float k=smooth(-.098f,.17f,d.z);
    return mix(P.sky*.91f,t*P.sky*3.02f,k);
}
F float3 clearSky(float3 d){
    float sun=sat(dot(d,P.sun));
    float3 sky=skycol(d,.88f)*.781f;
    float high=smooth(.002f,.413f,d.z);
    float3 horizon=mix(v3(.513f,.658f,.762f),v3(1.203f,.964f,.7f),powf(sun,4.4f));
    sky=mix(sky,horizon,(1.f-high)*.42f);
    float3 clear=sky+P.radiance*(powf(sun,29.f)*.162f+powf(sun,211.f)*.309f+powf(sun,2951.f)*1.114f+smooth(.999916f,.999967f,sun)*12.f);
    return mix(stormSky(P,d),clear,smooth(-83.f,36.f,P.camera.o.z-cloudTop(P.camera.o)));
}
F float3 hemisphere(float3 d){
    return P.sky*mix(v3(.133f,.131f,.087f),v3(.553f,.757f,.959f),smooth(-.61f,.68f,d.z));
}
F bool visible(float3 p,float3 d,float far,unsigned mask=255){
    unsigned a=1,b=0,c=0,e=0,f=0,g=0,h=0,ii=0,jj=0;
    optixTrace(P.scene,p,d,.005f,far,0.f,mask,
        OPTIX_RAY_FLAG_TERMINATE_ON_FIRST_HIT|OPTIX_RAY_FLAG_DISABLE_CLOSESTHIT,
        0,1,1,a,b,c,e,f,g,h,ii,jj);
    return a==0;
}
F Hit query(float3 p,float3 d,float near,float far,unsigned mask=255){
    unsigned a=0,b=0,c=0,e=0,f=0,g=0,h=0,ii=0,jj=0;
    optixTrace(P.scene,p,d,near,far,0.f,mask,OPTIX_RAY_FLAG_NONE,0,1,0,a,b,c,e,f,g,h,ii,jj);
    Hit hit;
    hit.t=__uint_as_float(a);hit.index=b;hit.object=c;hit.inst=e;
    hit.uv=v2(__uint_as_float(f),__uint_as_float(g));
    hit.n=v3(__uint_as_float(h),__uint_as_float(ii),__uint_as_float(jj));
    return hit;
}
extern "C" __global__ void __miss__none(){optixSetPayload_0(0);}
extern "C" __global__ void __miss__visible(){optixSetPayload_0(0);}
extern "C" __global__ void __anyhit__leaf(){
    int id=optixGetInstanceId();
    const Shape mesh=P.meshes[id];
    Tri f=mesh.tris[optixGetPrimitiveIndex()];
    unsigned kind=f.color>>24;
    if(kind<30||kind>=48)return;
    const Vertex* v=mesh.verts;
    float2 uv=optixGetTriangleBarycentrics();
    float2 t=v[f.t.x].uv*(1.f-uv.x-uv.y)+v[f.t.y].uv*uv.x+v[f.t.z].uv*uv.y;
    float dist=optixGetRayTmax();
    float mip=log2f(fmaxf(1.,dist*.015f));
    float alpha=sample(16+kind-30,t,mip).w;
    if(alpha<.334f)optixIgnoreIntersection();
}
extern "C" __global__ void __closesthit__radiance(){
    unsigned idx=optixGetPrimitiveIndex(),id=optixGetInstanceId();
    const Shape mesh=P.meshes[id];Tri f=mesh.tris[idx];
    unsigned kind=f.color>>24;
    float2 uv=optixGetTriangleBarycentrics();
    const Vertex* v=mesh.verts;
    Vertex A=v[f.t.x],B=v[f.t.y],C=v[f.t.z];
    float w=1.f-uv.x-uv.y;
    float3 n=A.n*w+B.n*uv.x+C.n*uv.y;
    if(dot(n,n)<.0001f)n=cross(B.p-A.p,C.p-A.p);
    n=unit(optixTransformNormalFromObjectToWorldSpace(n));
    float2 t=A.uv*w+B.uv*uv.x+C.uv*uv.y;
    optixSetPayload_0(__float_as_uint(optixGetRayTmax()));
    optixSetPayload_1(idx);optixSetPayload_2(id);optixSetPayload_3(optixGetInstanceIndex());
    optixSetPayload_4(__float_as_uint(t.x));optixSetPayload_5(__float_as_uint(t.y));
    optixSetPayload_6(__float_as_uint(n.x));optixSetPayload_7(__float_as_uint(n.y));optixSetPayload_8(__float_as_uint(n.z));
}
F float2 plane(float3 p,float3 n,float3& axis){
    float3 a=v3(fabsf(n.x),fabsf(n.y),fabsf(n.z));
    axis=v3(1,0,0);
    if(a.z>=fmaxf(a.x,a.y))return v2(p.x,p.y);
    if(a.y>a.x)return v2(p.x,p.z);
    axis=v3(0,1,0);return v2(p.y,p.z);
}
F float3 bumped(float3 n,float3 axis,float2 v,float k){
    float3 B=unit(cross(n,axis)),A=cross(B,n);
    return unit(n+(A*v.x+B*v.y)*k);
}
F float3 unpack(unsigned a){return v3(float(a&255),float((a>>8)&255),float((a>>16)&255))*(1.f/255.f);}
F Mat shade(Hit hit,float3 p,float3 view,float footprint,int depth){
    unsigned rg=P.meshes[hit.object].tris[hit.index].color;
    int k=rg>>24;
    float3 col=unpack(rg),n=hit.n;
    if(dot(n,view)<0)n=-n;
    float r=.723f,mt=0,trans=0,spec=.031f;
    float3 glow=v3(0);
    float2 uv=hit.uv;
    float lod=log2f(fmaxf(1.f,footprint*291.f));
    float3 axis;
    float2 st=plane(p,n,axis);
    float2 xy=v2(p.x,p.y);
    if(k>=30&&k<48){
        const float4 info=P.variation[hit.inst];
        float3 leaf=tex(k-14,uv,log2f(fmaxf(1.f,footprint*132.f)));
        col=col*info.x*(.323f+.983f*leaf.y)*v3(1.f+.101f*info.y,1.f,1.f-.114f*info.y);
        float3 pn=hit.n;
        n=unit(pn*.817f+v3(.055f,.019f,.522f));
        if(P.variant==6)n=unit(n+(dot(view,n)<.0f?-n*2.f:v3(0.f))+view*.271f);
        trans=.427f;r=.522f;spec=.016f;
    }else if(k==127){
        float2 raw=v2(p.x+.21f*p.z,p.y+.474f*p.z);
        float3 A=tex(53,raw*.129f,lod);
        float4 rock=sample(3,v2(p.x*.161f+p.y*.086f,p.z*.348f+.049f*p.x),lod);
        float alt=smooth(1190,1690,p.z);
        float grad=col.y;
        float forest=col.z;
        float sl=1.f-smooth(.34f,.797f,n.z+(rock.x-.47f)*.26f);
        float3 plant=mix(v3(.088f,.18f,.119f),v3(.389f,.416f,.202f),sat(.73f*grad+.683f*A.y));
        plant=mix(plant,plant*v3(.817f,.823f,.91f),.72f*alt);
        float3 earth=mix(v3(.305f,.277f,.178f),v3(.509f,.5f,.421f),grad);
        float str=.591f*rock.x+.32f*gnoise(v2(p.x*.287f+p.y*.296f,p.z*.91f))+.126f*grad;
        float3 stone=mix(v3(.217f,.224f,.197f),v3(.61f,.59f,.515f),str);
        float fn=gnoise(raw*.162f);
        float s=col.x;
        col=mix(mix(earth,plant,forest),stone,sl);
        float summit=smooth(1453.f,1548.f,p.z);
        float face=1.f-smooth(0.f,1.f,fabsf(p.x-1134.f)/69.f);
        float cut=face*(1.f-smooth(6.f,23.f,fabsf(p.y-2424.f)));
        if(summit+cut>.001f){
            float2 s0=v2(p.x*.284f+p.y*.173f,p.z*.313f+p.y*.021f+p.x*.018f);
            float4 base=sample(8,s0,lod);
            float3 slate=tex(55,s0*.33f,lod);
            float coarse=gnoise(s0*v2(3.4f,1.73f))*.329f+gnoise(s0*v2(.51f,3.81f))*.267f+.451f*base.x;
            float3 cl=mix(v3(.198f,.201f,.196f),v3(.549f,.531f,.474f),smooth(.281f,.811f,coarse));
            cl*=v3(.442f,.561f,.571f)+slate;
            cl=mix(cl,v3(.169f,.259f,.138f),smooth(.484f,.811f,A.x*.531f+grad*.716f)*.69f);
            col=mix(col,cl,sat(summit+cut));
            n=bumped(n,axis,v2(base.y-.5f,base.z-.5f),1.438f);
        }
        col*= (.759f+fn*.43f)*(.334f+s*.862f);
        n=bumped(n,axis,v2(rock.y-.5f,rock.z-.5f),.794f);
        r=.849f;spec=.013f;
    }else if(k==15){
        float2 uv0=xy*.059f;
        float3 w1=tex(3,uv0+v2(.019f,.005f)*P.clock,lod);
        float3 w2=tex(3,uv0*2.741f-v2(.007f,.037f)*P.clock,lod+.21f);
        n=unit(v3((w1.y-.5f)*.32f+(w2.y-.5f)*.118f,(w1.z-.5f)*.32f+(w2.z-.5f)*.146f,1));
        col=v3(.156f,.289f,.242f)*(.728f+.389f*w1.x);
        r=.094f;mt=.247f;spec=.052f;
    }else if(k==1||k==2||k==3||k==18||k==19||k==21||k==25){
        float2 s=st*(k==19?.84f:.269f);
        float4 A=sample(k==2?2:1,s,lod);
        float4 B=sample(3,s*1.156f,lod+.2f);
        float4 C=sample(6,s*2.597f,lod+1.f);
        float2 bump=v2(A.y-.5f,A.z-.5f)+v2(B.y-.5f,B.z-.5f)*.574f;
        float weather=.329f+.487f*A.x+.483f*B.x+.329f*C.x+.186f*gnoise(s*7.91f);
        if(k==1||k==2){
            bool b=k==2;
            float2 q=st*(b?v2(.864f,2.121f):v2(1.032f,1.657f));
            q.x+=.5f*(float(int(floorf(q.y))&1))+(b?.29f*hash2(1247,int(floorf(q.y))):0.f);
            float2 f=v2(fract(q.x)-.5f,fract(q.y)-.5f);
            float e=fmaxf(fabsf(f.x),fabsf(f.y))+.018f*(A.x-.5f)+.009f*(B.x-.5f);
            float m=hash2(int(floorf(q.x)),int(floorf(q.y)));
            float limit=1.f-smooth(.025f,.183f,footprint);
            float gap=smooth(b?.463f:.48f,.499f,e)*limit;
            weather*=1.f+(m-.5f)*(b?.38f:.189f);
            weather*=1.f-gap*(b?.588f:.416f);
            bump=bump+f*(.612f*limit*smooth(.432f,.49f,e));
            col*=mix(v3(.867f,.964f,.992f),v3(1.115f,1.031f,.913f),m);
            if(b)weather*=.853f+.193f*gnoise(st*v2(5.6f,.511f));
        }
        if(k==18){weather*=.49f+1.01f*C.x;}
        if(k==19){
            weather*=.691f+.614f*B.x;
            bump=bump+v2(C.y-.5f,C.z-.5f)*.315f;
        }
        if(k==21||k==25){
            float2 q=v2(p.x*.173f+p.y*.054f,p.z*.658f-p.x*.065f);
            float band=gnoise(q*.834f)*.55f+gnoise(q*4.02f)*.32f+A.x*.251f;
            weather*=.51f+.897f*band;
            bump=bump+v2(C.y-.5f,C.z-.5f)*.716f;
        }
        float lichen=smooth(.481f,.761f,.437f*B.x+.368f*gnoise(st*.413f)+.31f*C.x);
        col*=weather;
        col=mix(col,col*v3(.523f,.656f,.468f),lichen*(k==1?.288f:.714f));
        n=bumped(n,axis,bump,k==2?.88f:.61f);r=.679f;spec=.032f;
    }else if(k==0||k==4||k==5||k==16||k==20){
        float2 t=k==16?uv:st*v2(.391f,.643f);
        float4 a=sample(k==16?4:(k==0?1:5),t,lod);
        float4 b=sample(3,st*.331f,lod+.34f);
        float wear=.242f*gnoise(st*1.066f)+.50f*a.x+.298f*b.x+.139f*gnoise(st*13.f);
        col*=.436f+wear*.919f;
        if(k==0){
            float stains=gnoise(v2(st.x*2.117f,st.y*.264f));
            float eps=.479f*b.x+.363f*stains+.396f*a.x;
            col=mix(col,col*.564f+v3(.316f,.28f,.216f),smooth(.69f,.927f,eps)*.616f);
            col*=.829f+.343f*stains;
            spec=.026f;r=.725f;
        }else if(k==16){
            col=tex(51,uv,lod)*1.19f;
        }else if(k==20){trans=.29f;r=.665f;}
        else{r=.409f+.231f*a.x;spec=.033f;}
        n=bumped(n,axis,v2(a.y-.5f,a.z-.5f),k==16?1.29f:.461f);
    }else if(k==6||k==12||k==23){
        bool gold=k==23;bool dark=fabsf(col.x-col.y)<.061f&&!gold;
        float4 s=sample(1,st*.24f,lod);
        float noise=gnoise(st*1.93f)*.21f+s.x*.439f+.35f*gnoise(st*.33f);
        float patina=smooth(.52f,.824f,noise);
        r=gold?.246f:(dark?.564f:.24f)+.171f*patina;
        spec=gold?.741f:dark?.036f:.055f;
        mt=gold?.934f:.0f;
        col*=.725f+.523f*noise;
        if(gold)col*=v3(1.013f,.893f,.831f);
        if(!gold&&!dark&&col.y>.213f)col=mix(col,v3(.608f,.494f,.227f),patina*.429f);
        if(k==12||gold){
            float2 f=v2(fract(uv.x+.5f)-.5f,fract(uv.y+.5f)-.5f);
            float gain=1.-smooth(.041f,.208f,footprint);
            float y=smooth(.414f,.497f,fabsf(f.y));
            float m=hash2(int(floorf(uv.x+.5f)),int(floorf(uv.y+.5f)));
            float groove=smooth(.204f,.448f,fabsf(f.x));
            col*=1.f+(.073f*__cosf(f.x*6.283f)-.151f*groove-.351f*y+.25f*(m-.5f))*gain;
            float3 tx=unit(v3(-n.y,n.x,0));
            n=unit(n+(.364f*__sinf(6.283f*f.x)*tx+.182f*copysignf(y,f.y)*cross(n,tx))*gain);
        }
    }else if(k==7||k==8||k==13||k==22){
        float4 a=sample(3,st*.571f,lod);
        float b=gnoise(st*.783f);
        float weather=smooth(.521f,.682f,.537f*a.x+.51f*b);
        mt=k==7?.841f:k==22?.916f:.665f;
        r=(k==7?.284f:k==22?.152f:.387f)+.151f*a.x;
        spec=.41f;
        col*=.709f+.481f*a.x;
        if(k==22)col*=v3(1.01f,.908f,.831f);
        col=mix(col,col*v3(.42f,.718f,.528f),weather*(k==7?.163f:k==22?.44f:.58f));
        n=bumped(n,axis,v2(a.y-.5f,a.z-.5f),.27f);
        if(k==7)glow=col*.084f;
    }else if(k==9){
        glow=sq(col)*.343f+v3(.044f,.003f,0);
        spec=.023f;trans=.295f;
    }else if(k==10||k==11||k==17){
        float3 t=tex(k==10?30:(k==11?31:32),uv,lod+(k==11?4.67f:.36f));
        col=k==11?t*col*1.114f:t;
        col*=.878f+.171f*gnoise(st*12.1f);
    }
    float rain=rainAt(p);
    if(rain>.01f&&k!=7&&k!=9&&k!=10&&k!=15){
        float f=.389f+.712f*gnoise(st*.63f)+.249f*gnoise(st*4.6f);
        float amount=sat(rain*(.733f+.336f*f));
        if(k>=30&&k<=48){
            col*=mix(1.f,.867f,amount);r=mix(r,.302f,amount);spec=.026f;
        }else{
            float wet=sat((.317f+.711f*sat(n.z+.248f))*(f+.051f))*amount;
            if(k==6||k==12)wet*=.721f;
            col*=1.f-.139f*wet;
            r=mix(r,k==0?.387f:.189f,wet);
            if(k==2||k==1||k==3||k==19||k==127){
                float puddle=smooth(.728f,1.067f,f)*sat(n.z)*rain;
                spec=mix(spec,.113f,puddle);
                mt=mix(mt,.219f,puddle);
                r=mix(r,.131f,puddle);
                if(puddle>.019f&&footprint<.039f){
                    float2 xy=st*5.87f;
                    float ripple=rainRing(xy,P.clock*2.39f);
                    float ripple2=rainRing(xy*1.385f+v2(.31f,.45f),P.clock*1.779f);
                    n=unit(n+v3(.114f*ripple,.107f*ripple2,.0f)*puddle);
                }
            }
            if(k==6||k==12){spec=mix(spec,.128f,wet);r=mix(r,.145f,wet);}
        }
    }
    return {max3(v3(.0024f),min3(ps(max3(col,v3(.023f)),2.14f),v3(.963f))),unit(n),glow,r,mt,trans,spec,k};
}
F float3 direct(Mat m,float3 V,float3 L){
    float3 H=unit(V+L);
    float ndl=dot(m.n,L);
    float nl=sat(ndl),nh=sat(dot(m.n,H)),nv=fmaxf(.049f,dot(m.n,V)),vh=sat(dot(V,H));
    float a=m.rough*m.rough;
    float d=sq(a)/fmaxf(1.e-8f,sq(nh*nh*(a*a-1.f)+1.f));
    float k=.5f*a;
    float shadow=nl/(nl*(1.f-k)+k)*nv/(nv*(1.f-k)+k);
    float3 f0=mix(v3(m.spec),m.base,m.metal);
    float3 F0=mix(f0,v3(1),p5(1.f-vh));
    if(m.k>=30&&m.k<48){
        if(P.variant==3)F0=v3(0);
        if(P.variant==4||P.variant==6)F0=v3(.012f+.019f*p5(1.f-vh));
    }
    float3 refl=F0*(d*shadow/(4.f*nv+.0001f))*nl;
    float wrap=m.trans*(.288f+.856f*sat(-ndl)+.237f*sq(sat(-dot(V,L))));
    return (m.base*((1-.87f*m.metal)*nl+wrap)*(v3(1)-F0)+limit(refl,12.f))*P.radiance;
}
F unsigned vismask(float dist){return dist<480.f?255u:dist<1400.f?127u:63u;}
F float3 airlight(float3 pos,float3 d,float distance,float3 col,float sunDot){
    if(distance<1.f)return col;
    float e=P.turbidity*(.000297f+.000171f*sunDot*sunDot);
    float zmid=pos.z+.5f*distance*d.z;
    e*=mix(1.48f,.666f,smooth(270.f,1550.f,zmid));
    float trans=expf(-distance*e);
    float3 haze=mix(v3(.331f,.455f,.53f),v3(.889f,.774f,.639f),powf(sunDot,3.7f));
    float3 extinction=v3(trans,powf(trans,1.135f),powf(trans,1.257f));
    return col*extinction+haze*(v3(1)-extinction);
}
F float3 renderRay(float3 o,float3 rd,unsigned& seed,float angle,float3& alb,float3& nr,float& depth){
    float3 A=v3(0),W=v3(1);
    float total=0,soft=0.f;
    float3 direction=rd;
    float3 primaryOrigin=o;
    float sdot=sat(dot(rd,P.sun));
    for(int i=0;i<P.depth;i++){
        float far=i==0?34500.f:(soft>.456f?146.f:2800.f);
        Hit h=query(o,rd,i==0?.048f:.0075f,far,i==0?255u:(soft>.638f?31u:127u));
        if(h.t==0.f){
            if(i==0){
                A=clearSky(rd);alb=limit(A,1.f);nr=-rd;depth=34000.f;
            }else{
                float3 env=soft>.516f?hemisphere(rd):mix(hemisphere(rd),limit(skycol(rd,soft*6.7f+1.f),1.54f),sat(rd.z*4.f));
                float shine=sunshine(o),rain=rainAt(o);
                float3 cloudy=stormSky(P,rd)*mix(.746f,1.f,sat(rd.z));
                float3 sky=mix(env*(v3(.821f,.936f,1.03f)*(.751f-.147f*rain)),cloudy,.51f);
                A+=W*mix(sky,env,shine);
            }
            break;
        }
        float3 pos=o+h.t*rd;
        total+=h.t;
        Mat m=shade(h,pos,-rd,fmaxf(.000294f,total*angle*(.731f+soft*2.2f)),i);
        float3 g=h.n;if(dot(g,rd)>0)g=-g;
        if(i==0){alb=m.base;nr=m.n;depth=h.t;}
        float eps=fminf(.18f,.0048f+.000033f*h.t);
        float3 rayOrg=pos+eps*g;
        float sunny=sunshine(pos);
        float wet=rainAt(pos);
        float2 q=disc(rand1(seed),rand1(seed))*mix(.222f,.0076f,sunny);
        float3 sun=unit(local(P.sun,q,1.f));
        float3 contribution=m.glow;
        if(dot(m.n,sun)>0.f||m.trans>.0f){
            if(visible(rayOrg,sun,i?675.f:14620.f,i?31u:255u)){
                float3 storm=v3(.193f,.257f,.394f)*(1.22f-.902f*wet);
                contribution+=direct(m,-rd,sun)*mix(storm,v3(1.f),sunny);
            }
        }
        A+=W*contribution;
        float noV=sat(fabsf(dot(rd,m.n)));
        float3 spec=mix(v3(m.spec),m.base,m.metal);
        float3 fres=mix(spec,v3(1),p5(1.f-noV));
        if(m.k>=30&&m.k<48){
            if(P.variant==3)fres=v3(0);
            if(P.variant==4||P.variant==6)fres=v3(.0087f+.022f*p5(1.f-noV));
            if(P.variant==5)fres=spec;
        }
        float3 diffuse=m.base*(1.-m.metal*.953f)*(v3(1)-fres);
        if(i==P.depth-1|| (i==0&&h.t>2520.f)){
            A+=W*(diffuse*hemisphere(m.n)*.573f+fres*hemisphere(reflect(rd,m.n))*.51f)*(1.f-.398f*wet);
            break;
        }
        float choose=fminf(.963f,fmaxf(.044f,lum(fres)/fmaxf(.01f,lum(fres+diffuse))));
        bool refl=rand1(seed)<choose;
        float a=rand1(seed),b=rand1(seed);
        if(refl){
            float r=m.rough*m.rough;
            float nh=sqrtf((1.f-b)/(1.f+(r*r-1.f)*b));
            float2 offset=disc(a,fmaxf(0.f,1.-nh*nh));
            float3 H=local(m.n,offset,nh);
            float3 next=reflect(rd,H);
            if(dot(next,m.n)<.001f)next=reflect(rd,m.n);
            W*=fres*(.958f/choose);
            rd=unit(next);soft=fmaxf(soft,m.rough);
        }else{
            float2 q=disc(a,b);
            float3 next=unit(local(m.n,q,sqrtf(fmaxf(0.f,1.-b))));
            W*=diffuse/(1.f-choose);
            if(m.trans>0.f&&rand1(seed)<m.trans*.45f)next=-next;
            rd=next;soft=.931f;
        }
        if(dot(g,rd)<0.f&&m.trans==0.f){A+=W*hemisphere(rd)*.313f;break;}
        o=pos+copysignf(eps,dot(g,rd))*g;
        if(i>0){
            float prob=fmaxf(.095f,fminf(.919f,maxc(W)*2.23f));
            if(rand1(seed)>prob)break;
            W*=1.f/prob;
        }
    }
    if(P.variant!=1&&depth<32000.f)A=airlight(primaryOrigin,direction,depth,A,sdot);
    if(P.variant!=1)A=applyRainLook(P,A,direction,depth);
    return limit(A,9.9f);
}
extern "C" __global__ void __raygen__main(){
    uint3 ix=optixGetLaunchIndex();
    int id=ix.x+ix.y*P.w;
    unsigned seed=hash32(id+P.frame*18301u+P.sampleOffset*981731u+38171u);
    float3 sum=v3(0),alb=v3(0),nr=v3(0);
    float nearest=48000.f;
    float start=rand1(seed),sx=rand1(seed),sy=rand1(seed);
    float ratio=float(P.h)/P.w;
    for(int j=0;j<P.spp;j++){
        float t=(float(j)+start)/P.spp-.5f;
        float dt=t*P.shutter;
        const Cam& c=dt<0?P.previous:P.following;
        float u=(ix.x+fract(sx+.754877666f*j))/P.w;
        float v=(ix.y+fract(sy+.569840291f*j))/P.h;
        float3 dir=unit(mix(ray(P.camera,u,v,ratio,P.glob),ray(c,u,v,ratio,P.glob),fabsf(dt)));
        float3 pos=mix(P.camera.o,c.o,fabsf(dt));
        if(P.aperture>.00001f&&!P.glob){
            float2 aperture=disc(rand1(seed),rand1(seed))*P.aperture;
            float3 shift=P.camera.r*aperture.x+P.camera.up*aperture.y;
            float focal=P.camera.focus/fmaxf(.25f,dot(dir,P.camera.d));
            dir=unit(dir*focal-shift);pos+=shift;
        }
        float angle=(P.glob?6.283185f:2.f*P.camera.lens)/P.w;
        float3 A,N;float z;
        sum+=renderRay(pos,dir,seed,angle,A,N,z);
        alb+=A;nr+=N;nearest=fminf(z,nearest);
    }
    float inv=1.f/P.spp;
    P.image[id]=rgba(sum*inv);
    P.albedo[id]=rgba(alb*inv);
    P.normal[id]=rgba(unit(nr));
    P.distance[id]=nearest;
}
