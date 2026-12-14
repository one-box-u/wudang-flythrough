/* Custom two-camera offline renderer, CUDA + NVIDIA OptiX 9.0.
   Model buffers are indexed, the canopy is a true instanced acceleration structure.
   Scene light is evaluated in HDR, denoised using albedo and normal guides.
*/
#include <cuda.h>
#include "shared.h"
#include "post.h"
#include "rain.h"
#include <optix_function_table_definition.h>
#include <optix_stubs.h>
#include <optix_stack_size.h>
#include <algorithm>
#include <fstream>
#include <map>
#include <string>
#include <vector>
#include <iostream>
#include <sstream>
#include <filesystem>
#include <chrono>
#include <cstring>
#include <thread>
#include <future>
#include <iomanip>
#include <stdexcept>
#include <cstdlib>
#include <cstdio>
using namespace std;
namespace fs=std::filesystem;
using Clock=std::chrono::steady_clock;
double seconds(){static auto s=Clock::now();return chrono::duration<double>(Clock::now()-s).count();}
char errlog[8192];
#define CU(call) do{auto ce=(call);if(ce!=cudaSuccess){cerr<<"CUDA "<<#call<<" line "<<__LINE__<<" "<<cudaGetErrorString(ce)<<endl;exit(10);}}while(0)
#define OX(call) do{OptixResult e=(call);if(e!=OPTIX_SUCCESS){cerr<<"OptiX "<<#call<<" line "<<__LINE__<<" "<<optixGetErrorName(e)<<" "<<errlog<<endl;exit(11);}}while(0)
static void logit(unsigned int level,const char* tag,const char* msg,void*){if(level<=2)cerr<<tag<<" "<<msg<<endl;}
template<class T> T* dev(size_t n){T* p=nullptr;CU(cudaMalloc((void**)&p,n*sizeof(T)));return p;}
template<class T> T* push(T* a,size_t n){T* d=dev<T>(n);CU(cudaMemcpy(d,a,sizeof(T)*n,cudaMemcpyHostToDevice));return d;}
template<class T> T* push(vector<T>& v){return push(v.data(),v.size());}
template<class T> void read_n(ifstream& f,T* out,size_t n){f.read((char*)out,n*sizeof(T));if(!f.good())throw runtime_error("truncated data");}
static OptixDeviceContext ctx=nullptr;
static OptixPipeline pipeline=nullptr;
static OptixShaderBindingTable sbt={};
struct alignas(OPTIX_SBT_RECORD_ALIGNMENT) Record {char bytes[OPTIX_SBT_RECORD_HEADER_SIZE];};
static_assert(sizeof(Vertex)==32&&sizeof(Tri)==16&&sizeof(Cam)==80);
void setup(){
    CU(cudaSetDevice(0));CU(cudaFree(0));OX(optixInit());
    OptixDeviceContextOptions o={};o.logCallbackFunction=&logit;o.logCallbackLevel=2;
    OX(optixDeviceContextCreate(0,&o,&ctx));
    ifstream input("flight.ptx");string ptx((istreambuf_iterator<char>(input)),istreambuf_iterator<char>());
    if(ptx.size()<1024)throw runtime_error("PTX missing");
    OptixModuleCompileOptions mo={};mo.optLevel=OPTIX_COMPILE_OPTIMIZATION_LEVEL_3;mo.debugLevel=OPTIX_COMPILE_DEBUG_LEVEL_NONE;
    OptixPipelineCompileOptions po={};
    po.usesMotionBlur=0;po.traversableGraphFlags=OPTIX_TRAVERSABLE_GRAPH_FLAG_ALLOW_SINGLE_LEVEL_INSTANCING;
    po.numPayloadValues=9;po.numAttributeValues=2;po.pipelineLaunchParamsVariableName="P";po.usesPrimitiveTypeFlags=OPTIX_PRIMITIVE_TYPE_FLAGS_TRIANGLE;
    OptixModule m;
    size_t len=sizeof(errlog);
    OX(optixModuleCreate(ctx,&mo,&po,ptx.c_str(),ptx.size(),errlog,&len,&m));
    OptixProgramGroupDesc d[4]={};
    d[0].kind=OPTIX_PROGRAM_GROUP_KIND_RAYGEN;d[0].raygen.module=m;d[0].raygen.entryFunctionName="__raygen__main";
    d[1].kind=OPTIX_PROGRAM_GROUP_KIND_MISS;d[1].miss.module=m;d[1].miss.entryFunctionName="__miss__none";
    d[2].kind=OPTIX_PROGRAM_GROUP_KIND_MISS;d[2].miss.module=m;d[2].miss.entryFunctionName="__miss__visible";
    d[3].kind=OPTIX_PROGRAM_GROUP_KIND_HITGROUP;d[3].hitgroup.moduleCH=m;d[3].hitgroup.entryFunctionNameCH="__closesthit__radiance";
    d[3].hitgroup.moduleAH=m;d[3].hitgroup.entryFunctionNameAH="__anyhit__leaf";
    OptixProgramGroup groups[4];OptixProgramGroupOptions go={};len=sizeof(errlog);
    OX(optixProgramGroupCreate(ctx,d,4,&go,errlog,&len,groups));
    OptixPipelineLinkOptions link={};link.maxTraceDepth=1;
    len=sizeof(errlog);
    OX(optixPipelineCreate(ctx,&po,&link,groups,4,errlog,&len,&pipeline));
    OptixStackSizes ss={};
    for(auto group:groups)OX(optixUtilAccumulateStackSizes(group,&ss,pipeline));
    unsigned a,b,c;OX(optixUtilComputeStackSizes(&ss,1,0,0,&a,&b,&c));OX(optixPipelineSetStackSize(pipeline,a,b,c,2));
    Record records[4]={};
    for(int i=0;i<4;i++)OX(optixSbtRecordPackHeader(groups[i],&records[i]));
    Record* base=push(records,4);
    sbt.raygenRecord=CUdeviceptr(base);sbt.missRecordBase=CUdeviceptr(base+1);sbt.missRecordStrideInBytes=sizeof(Record);
    sbt.missRecordCount=2;sbt.hitgroupRecordBase=CUdeviceptr(base+3);sbt.hitgroupRecordStrideInBytes=sizeof(Record);sbt.hitgroupRecordCount=1;
}
void stats(){
    size_t avail,total;CU(cudaMemGetInfo(&avail,&total));
    cout<<"VRAM used "<<(total-avail)/(1024*1024)<<" MB of "<<total/(1024*1024)<<", elapsed "<<seconds()<<endl;
}
OptixTraversableHandle accel(OptixBuildInput& in){
    OptixAccelBuildOptions opts={};
    opts.buildFlags=OPTIX_BUILD_FLAG_PREFER_FAST_TRACE;
    opts.operation=OPTIX_BUILD_OPERATION_BUILD;
    OptixAccelBufferSizes sizes;OX(optixAccelComputeMemoryUsage(ctx,&opts,&in,1,&sizes));
    auto scratch=dev<char>(sizes.tempSizeInBytes);
    auto out=dev<char>(sizes.outputSizeInBytes);
    OptixTraversableHandle handle;
    OX(optixAccelBuild(ctx,0,&opts,&in,1,CUdeviceptr(scratch),sizes.tempSizeInBytes,CUdeviceptr(out),sizes.outputSizeInBytes,&handle,nullptr,0));
    CU(cudaFree(scratch));
    return handle;
}
struct Plant {float x,y,z,h,r,light,w,phase;};
void world(Settings& S){
    ifstream lst("planet/world.lst");if(!lst)throw runtime_error("world data missing");
    vector<OptixInstance> all;vector<Shape> meshes;vector<float4> info;
    int count=0;string name;size_t total=0,instanced=0;
    while(lst>>name>>count){
        string file="planet/"+name;
        ifstream a(file+".mesh",ios::binary);
        if(!a)throw runtime_error("mesh "+name);
        unsigned nv,nf;read_n(a,&nv,1);read_n(a,&nf,1);
        if(!nf)continue;
        vector<Vertex> vertices(nv);vector<Tri> faces(nf);read_n(a,vertices.data(),nv);read_n(a,faces.data(),nf);
        Vertex* v=push(vertices);Tri* t=push(faces);
        unsigned flag=count?OPTIX_GEOMETRY_FLAG_NONE:OPTIX_GEOMETRY_FLAG_DISABLE_ANYHIT;
        CUdeviceptr vptr=CUdeviceptr(v);
        OptixBuildInput in={};in.type=OPTIX_BUILD_INPUT_TYPE_TRIANGLES;
        auto& tri=in.triangleArray;tri.vertexBuffers=&vptr;tri.numVertices=nv;
        tri.vertexFormat=OPTIX_VERTEX_FORMAT_FLOAT3;tri.vertexStrideInBytes=sizeof(Vertex);
        tri.indexBuffer=CUdeviceptr(t);tri.numIndexTriplets=nf;tri.indexFormat=OPTIX_INDICES_FORMAT_UNSIGNED_INT3;tri.indexStrideInBytes=sizeof(Tri);
        tri.flags=&flag;tri.numSbtRecords=1;
        auto h=accel(in);unsigned id=meshes.size();meshes.push_back({v,t});total+=nf;instanced+=size_t(max(count,1))*nf;
        if(count>0){
            vector<Plant> q(count);
            ifstream pts(file+".inst",ios::binary);read_n(pts,q.data(),count);
            for(auto& p:q){
                float c=cosf(p.r)*p.h*p.w,s=sinf(p.r)*p.h*p.w;
                OptixInstance obj={};
                float T[12]={c,-s,0,p.x,s,c,0,p.y,0,0,p.h,p.z};memcpy(obj.transform,T,sizeof(T));
                obj.instanceId=id;obj.sbtOffset=0;obj.visibilityMask=2;obj.traversableHandle=h;
                all.push_back(obj);info.push_back(make_float4(p.light,sinf(p.phase+p.x*.31f),p.phase,p.h));
            }
        }else{
            OptixInstance obj={};
            obj.transform[0]=obj.transform[5]=obj.transform[10]=1.f;obj.traversableHandle=h;
            obj.instanceId=id;obj.visibilityMask=1;all.push_back(obj);info.push_back(make_float4(1,0,0,0));
        }
    }
    OptixInstance* d=push(all);
    OptixBuildInput input={};input.type=OPTIX_BUILD_INPUT_TYPE_INSTANCES;input.instanceArray.instances=CUdeviceptr(d);input.instanceArray.numInstances=all.size();
    S.scene=accel(input);S.meshes=push(meshes);S.variation=push(info);
    CU(cudaFree(d));
    cout<<"world "<<meshes.size()<<" meshes, "<<all.size()<<" instances, "<<total<<" unique and "<<instanced<<" expanded triangles"<<endl;
    stats();
}
void textureSet(Settings& S){
    for(int id=0;id<64;id++){
        char name[128];snprintf(name,128,"textures/%02d.bin",id);
        ifstream f(name,ios::binary);if(!f)continue;
        int sz[4];read_n(f,sz,4);int w=sz[0],h=sz[1],levels=sz[2],hdr=sz[3];
        cudaChannelFormatDesc ch=hdr?cudaCreateChannelDesc(16,16,16,16,cudaChannelFormatKindFloat):cudaCreateChannelDesc<uchar4>();
        cudaMipmappedArray_t arr;
        CU(cudaMallocMipmappedArray(&arr,&ch,make_cudaExtent(w,h,0),levels));
        for(int n=0;n<levels;n++){
            int pitch=w*(hdr?8:4);
            vector<char> tmp(size_t(pitch)*h);read_n(f,tmp.data(),tmp.size());
            cudaArray_t m;CU(cudaGetMipmappedArrayLevel(&m,arr,n));
            CU(cudaMemcpy2DToArray(m,0,0,tmp.data(),pitch,pitch,h,cudaMemcpyHostToDevice));
            w=max(1,w/2);h=max(1,h/2);
        }
        cudaResourceDesc rs={};rs.resType=cudaResourceTypeMipmappedArray;rs.res.mipmap.mipmap=arr;
        cudaTextureDesc td={};td.normalizedCoords=1;td.filterMode=cudaFilterModeLinear;td.mipmapFilterMode=cudaFilterModeLinear;
        td.readMode=hdr?cudaReadModeElementType:cudaReadModeNormalizedFloat;
        td.addressMode[0]=cudaAddressModeWrap;td.addressMode[1]=id==0?cudaAddressModeClamp:cudaAddressModeWrap;
        td.minMipmapLevelClamp=0;td.maxMipmapLevelClamp=levels-1;td.maxAnisotropy=2;
        CU(cudaCreateTextureObject(&S.tex[id],&rs,&td,nullptr));
    }
    int N=384;
    ifstream f("sky.rgba",ios::binary);if(!f)throw runtime_error("missing sky");
    vector<uchar4> bytes(N*N*N);read_n(f,bytes.data(),bytes.size());
    cudaChannelFormatDesc desc=cudaCreateChannelDesc<uchar4>();cudaArray_t arr;
    auto size=make_cudaExtent(N,N,N);CU(cudaMalloc3DArray(&arr,&desc,size));
    cudaMemcpy3DParms params={};params.srcPtr=make_cudaPitchedPtr(bytes.data(),N*sizeof(uchar4),N,N);
    params.dstArray=arr;params.extent=size;params.kind=cudaMemcpyHostToDevice;CU(cudaMemcpy3D(&params));
    cudaResourceDesc rs={};rs.resType=cudaResourceTypeArray;rs.res.array.array=arr;
    cudaTextureDesc td={};td.normalizedCoords=1;td.filterMode=cudaFilterModeLinear;
    td.addressMode[0]=cudaAddressModeWrap;td.addressMode[1]=cudaAddressModeWrap;td.addressMode[2]=cudaAddressModeWrap;td.readMode=cudaReadModeNormalizedFloat;
    CU(cudaCreateTextureObject(&S.tex[34],&rs,&td,nullptr));
}
OptixImage2D image(int w,int h,float4* ptr){
    OptixImage2D a={};a.width=w;a.height=h;a.data=CUdeviceptr(ptr);a.rowStrideInBytes=w*sizeof(float4);a.pixelStrideInBytes=sizeof(float4);a.format=OPTIX_PIXEL_FORMAT_FLOAT4;
    return a;
}
struct CameraPass{
    Settings s={};Settings* d=nullptr;
    int w,h;
    OptixDenoiser denoise=nullptr;
    OptixDenoiserSizes sizes={};
    CUdeviceptr state,work;
    float4 *prev,*result,*clean,*blur0,*blur1;
    unsigned char* packed;
    float* lum;
    float* streak;Runoff* runoff=nullptr;int droplets=0;
    unsigned char* host[3]={};
    future<void> writer;
    FILE* pipe=nullptr;
    fs::path file;
    int last=-27;
    int frames=0;
    bool saveSamples=false;
    void init(Settings common,int W,int H,int globe,bool denoiseOn){
        w=W;h=H;size_t np=w*h;
        s=common;s.w=w;s.h=h;s.glob=globe;d=dev<Settings>(1);
        s.image=dev<float4>(np);s.albedo=dev<float4>(np);s.normal=dev<float4>(np);s.distance=dev<float>(np);s.air=dev<float4>(np);
        clean=dev<float4>(np);prev=dev<float4>(np);result=dev<float4>(np);blur0=dev<float4>(np/16);blur1=dev<float4>(np/16);packed=dev<unsigned char>(np*3);
        for(int i=0;i<2;i++)CU(cudaMallocHost((void**)&host[i],w*h*3));
        streak=dev<float>(np);
        if(fs::exists("planet/runoff.bin")){
            droplets=int(fs::file_size("planet/runoff.bin")/sizeof(Runoff));
            vector<Runoff> e(droplets);
            ifstream ra("planet/runoff.bin",ios::binary);read_n(ra,e.data(),droplets);
            if(droplets)runoff=push(e);
        }
        if(denoiseOn){
            OptixDenoiserOptions o={};o.guideAlbedo=1;o.guideNormal=1;o.denoiseAlpha=OPTIX_DENOISER_ALPHA_MODE_COPY;
            OX(optixDenoiserCreate(ctx,OPTIX_DENOISER_MODEL_KIND_HDR,&o,&denoise));
            OX(optixDenoiserComputeMemoryResources(denoise,w,h,&sizes));
            state=CUdeviceptr(dev<char>(sizes.stateSizeInBytes));
            work=CUdeviceptr(dev<char>(sizes.withoutOverlapScratchSizeInBytes));
            OX(optixDenoiserSetup(denoise,0,w,h,state,sizes.stateSizeInBytes,work,sizes.withoutOverlapScratchSizeInBytes));
            lum=dev<float>(1);
        }
    }
    void filter(){
        OptixDenoiserGuideLayer guide={};
        guide.albedo=image(w,h,s.albedo);guide.normal=image(w,h,s.normal);
        OptixDenoiserLayer layer={};layer.input=image(w,h,s.image);layer.output=image(w,h,clean);
        OptixDenoiserParams par={};par.hdrIntensity=CUdeviceptr(lum);
        par.blendFactor=s.spp>=28?.121f:(s.spp>=16?.082f:.042f);
        OX(optixDenoiserComputeIntensity(denoise,0,&layer.input,CUdeviceptr(lum),work,sizes.withoutOverlapScratchSizeInBytes));
        OX(optixDenoiserInvoke(denoise,0,&par,state,sizes.stateSizeInBytes,&guide,&layer,1,0,0,work,sizes.withoutOverlapScratchSizeInBytes));
    }
    void start(string fn,int cq){
        file=fn;
        stringstream a;
        a<<"ffmpeg -nostdin -v error -y -f rawvideo -pix_fmt rgb24 -s "<<w<<"x"<<h<<" -r 60 -i pipe:0 -an -filter_threads 3 -vf 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p' -c:v h264_nvenc -gpu 0 -preset p7 -tune hq -rc vbr -cq "<<cq<<" -b:v 0 -maxrate 225M -bufsize 300M -spatial_aq 1 -temporal_aq 1 -aq-strength 8 -rc-lookahead 20 -g 60 -bf 3 -multipass fullres -profile:v high -level 5.2 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -video_track_timescale 60000 "<<fn;
        pipe=popen(a.str().c_str(),"w");if(!pipe)throw runtime_error("encoder launch");
    }
    void finish(){
        if(writer.valid())writer.get();
        if(pipe){int code=pclose(pipe);pipe=nullptr;if(code)throw runtime_error("encode failure");}
    }
    void frame(int idx,const vector<Cam>& cams,int spp,float assume,bool emit,bool prof){
        s.camera=cams[idx];s.previous=cams[max(0,idx-1)];s.following=cams[min(int(cams.size())-1,idx+1)];
        s.frame=idx;s.clock=idx/60.f;s.spp=spp;s.exposure=assume;
        double t0=seconds();
        CU(cudaMemcpyAsync(d,&s,sizeof(s),cudaMemcpyHostToDevice,0));
        OX(optixLaunch(pipeline,0,CUdeviceptr(d),sizeof(Settings),&sbt,w,h,1));
        if(prof)CU(cudaDeviceSynchronize());
        double t1=seconds();
        if(denoise&&s.variant!=2)filter();
        if(prof)CU(cudaDeviceSynchronize());
        double t2=seconds();
        dim3 group(32,8),num((w+31)/32,(h+7)/8),small((w/4+31)/32,(h/4+7)/8);
        historyPass<<<num,group>>>(s,denoise&&s.variant!=2?clean:s.image,prev,result,s.spp>=10?.519f:.648f,last!=idx-1);
        if(s.camera.o.z<1478.f){
            CU(cudaMemsetAsync(streak,0,w*h*sizeof(float),0));
            rainPass<<<(29*29*29*14+255)/256,256>>>(s,streak);
            if(droplets)waterfall<<<(droplets*13+255)/256,256>>>(s,streak,runoff,droplets);
            blendRain<<<(w*h+255)/256,256>>>(s,streak);
        }
        blurDown<<<small,group>>>(s.air,blur0,w,h);
        blurGlow<<<small,group>>>(blur0,blur1,w/4,h/4,0,s.glob);
        blurGlow<<<small,group>>>(blur1,blur0,w/4,h/4,1,s.glob);
        outputFrame<<<num,group>>>(s,blur0,packed);CU(cudaGetLastError());
        swap(prev,result);last=idx;
        auto ptr=host[frames%2];size_t size=w*h*3;
        CU(cudaMemcpy(ptr,packed,size,cudaMemcpyDeviceToHost));
        double t3=seconds();
        if(prof)cout<<"PROFILE "<<idx<<" "<<s.glob<<" "<<spp<<" trace "<<t1-t0<<" denoise "<<t2-t1<<" grade "<<t3-t2<<endl;
        if(emit&&pipe){
            if(writer.valid())writer.get();
            FILE* stream=pipe;
            writer=std::async(std::launch::async,[stream,ptr,size](){
                size_t wrote=fwrite(ptr,1,size,stream);
                if(wrote!=size)throw runtime_error("encoding pipe");
            });frames++;
        }else if(emit){
            string path="proof/s"+to_string(idx+(getenv("WUDANG_DIAG")?10000*s.variant:0))+(s.glob?"p":"f")+".ppm";
            ofstream out(path,ios::binary);out<<"P6\n"<<w<<" "<<h<<"\n255\n";
            out.write((char*)ptr,size);
        }
    }
};
int main(int argc,char** argv){
    if(argc<2){cerr<<"Supply shot list"<<endl;return 1;}
    double tstart=seconds();
    setup();
    Settings S={};
    textureSet(S);
    world(S);
    float az=-.923f,el=.553f;
    S.sun=make_float3(cosf(az)*cosf(el),sinf(az)*cosf(el),sinf(el));
    S.radiance=make_float3(1.835f,1.307f,.791f);S.sky=make_float3(.773f,.991f,1.19f);
    S.turbidity=1.;S.depth=3;S.clock=0;S.pass=1;
    fs::create_directories("proof");fs::create_directories("output");
    vector<Cam> cams(fs::file_size("planet/camera.bin")/sizeof(Cam));
    ifstream file("planet/camera.bin",ios::binary);read_n(file,cams.data(),cams.size());
    ifstream cfg(argv[1]);
    int width,fpv,pano,den,depth,quality,pass;
    float exp;
    cfg>>width>>fpv>>pano>>den>>depth>>quality>>exp>>pass;
    if(!cfg || width<128 || width>8192 || width%64 || !(fpv||pano) || quality<1 || quality>50 || depth<1 || depth>16)throw runtime_error("invalid control file");
    S.depth=depth;S.pass=pass;S.variant=4;
    CameraPass cam[2];
    if(fpv){cam[0].init(S,width,width*9/16,0,den);cam[0].s.shutter=.359f;cam[0].s.aperture=.0031f;}
    if(pano){cam[1].init(S,width,width/2,1,den);cam[1].s.shutter=.261f;cam[1].s.aperture=0.f;}
    stats();cout<<"READY "<<cams.size()<<" cameras, "<<width<<" x 60 fps"<<endl;
    int start,end,ns,nsp;
    string prefix;
    while(cfg>>start>>end>>ns>>nsp>>prefix){
        if(prefix.empty() || prefix.size()>64 || prefix.find_first_not_of("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-")!=string::npos)
            throw runtime_error("invalid shot name");
        if(fs::exists("stop-after-segment")){cout<<"PAUSED before "<<start<<endl;return 0;}
        if(end>start&&fs::exists("output/"+prefix+".checked")){cout<<"checked earlier "<<prefix<<endl;continue;}
        if(ns<1 || nsp<1 || ns>4096 || nsp>4096)throw runtime_error("invalid sample count");
        if(start<0||start>=int(cams.size())||end>int(cams.size()))throw runtime_error("bad range");
        bool test=end<=start;
        int var=prefix[0]=='v'?atoi(prefix.c_str()+1):4;
        if(fpv)cam[0].s.variant=var;
        if(pano)cam[1].s.variant=var;
        if(test)end=start+1;
        double ts=seconds(),check=ts;
        if(!test){
            if(fpv)cam[0].start("output/"+prefix+"_A.mp4",quality);
            if(pano)cam[1].start("output/"+prefix+"_B.mp4",quality+1);
        }
        int from=(!test&&cam[fpv?0:1].last!=start-1)?max(0,start-5):start;
        for(int i=from;i<end;i++){
            bool prof=test||i==start||i==start+10;
            if(fpv)cam[0].frame(i,cams,ns,exp,i>=start,prof);
            if(pano)cam[1].frame(i,cams,nsp,exp,i>=start,prof);
            if((i-start+1)%20==0||i==end-1){
                cout<<"FRAME "<<i+1<<" / "<<end<<" elapsed "<<seconds()-ts<<" s, latest "<<seconds()-check<<" s"<<endl;
                check=seconds();
            }
        }
        if(!test){
            if(fpv)cam[0].finish();
            if(pano)cam[1].finish();
            ofstream marker("output/"+prefix+".done");marker<<start<<" "<<end<<" "<<ns<<" "<<nsp<<" "<<seconds()-ts<<endl;marker.close();
            cout<<"DONE "<<prefix<<" "<<seconds()-ts<<" s"<<endl;
        }
    }
    cout<<"ALL DONE "<<seconds()-tstart<<" s"<<endl;
    return 0;
}
