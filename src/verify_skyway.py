"""Verify the saved Blender scene with the production asset set, without saving any changes."""
from pathlib import Path
import math,json,sys,hashlib
import bpy,numpy as np
from mathutils import Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sky_io as io
assert bpy.app.background
SC=bpy.context.scene
root=io.ROOT;QA=root/'qa';QA.mkdir(exist_ok=True)
full=SC['Terrain']=='full'
label='full' if full else 'light'
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def tracks(ob):
    a=ob.animation_data.action
    result={}
    for c in a.layers[0].strips[0].channelbags[0].fcurves:
        data=np.empty((7080,2),'f4');assert len(c.keyframe_points)==len(data)
        c.keyframe_points.foreach_get('co',data.ravel())
        assert np.all(data[:,0]==np.arange(1,7081)),c.data_path
        result.setdefault(c.data_path,{})[c.array_index]=data[:,1].copy()
    return {name:np.column_stack([it[k]for k in range(len(it))])for name,it in result.items()}
def array(data,key,num,dtype='f4'):
    v=np.empty((len(data),num),dtype)
    data.foreach_get(key,v.ravel())
    return v
def verify():
    assert SC.frame_start==1 and SC.frame_end==7080 and SC.render.fps==60 and SC.render.fps_base==1
    assert SC['Camera_SHA256']==io.INPUTS['planet/camera.bin']['sha256']
    assert SC.render.resolution_x==3840 and SC.render.resolution_y==2160
    fpk=sha(Path(bpy.data.filepath))
    report=dict(name=Path(bpy.data.filepath).name,sha256=fpk,frames=SC.frame_end,fps=SC.render.fps,markers=len(SC.timeline_markers),terrain=SC['Terrain'],cameras=[])
    images=[im for im in bpy.data.images if im.source=='FILE']
    assert all(im.packed_file for im in images)
    assert len(bpy.data.sounds)==1
    assert hashlib.sha256(bpy.data.sounds[0].packed_file.data).hexdigest()==sha(root/'inputs'/'audio'/'master.m4a')
    report['packed_images']=len(images);report['packed_master']=True
    a,b=sorted([o for o in SC.objects if o.type=='CAMERA'],key=lambda o:o.name)
    assert a==SC.camera and a.data.type=='PERSP' and b.data.type=='PANO' and b.data.panorama_type=='EQUIRECTANGULAR'
    p=io.CAM
    for tag,cam in enumerate((a,b)):
        keys=tracks(cam)
        loc=keys['location'];quat=keys['rotation_quaternion']
        rot=np.array([Quaternion(v).to_matrix() for v in quat])
        ref=np.empty_like(rot);ref[:,:,0]=p[:,15:18] if tag else p[:,3:6]
        ref[:,:,1]=np.array([0.,0.,1.]) if tag else p[:,6:9]
        ref[:,:,2]=-p[:,12:15]if tag else -p[:,9:12]
        assert np.array_equal(loc,p[:,:3])
        rerr=float(abs(rot-ref).max())
        assert rerr<1.e-5,rerr
        report['cameras'].append(dict(camera=cam.name,position_error_m=0,rotation_peak_element_error=rerr))
    c=tracks(a.data)
    lens=float(abs(c['lens'][:,0]-18./p[:,18]).max())
    assert lens<.00001 and np.allclose(c['dof.focus_distance'][:,0],p[:,19])
    report['lens_error_mm']=lens
    print('7080 camera keys x2, lens, focus and audio OK',flush=True)
    master={ob['Wudang_ID']:ob for ob in SC.objects if ob.type=='MESH'}
    assert set(master.keys())==set(io.INDEX)
    totals={'architecture':0,'terrain':0,'prototypes':0,'tree_instances':0,'meshes':len(master)}
    for key,count in io.INDEX.items():
        obj=master[key]
        if count:
            inst=io.instances(key)
            assert len(obj.data.vertices)==count
            assert np.array_equal(array(obj.data.vertices,'co',3),inst[:,:3])
            assert np.array_equal(array(obj.data.attributes['Rotation'].data,'vector',3)[:,2],inst[:,4])
            assert np.allclose(array(obj.data.attributes['Size'].data,'vector',3),np.c_[inst[:,3]*inst[:,6],inst[:,3]*inst[:,6],inst[:,3]])
            totals['tree_instances']+=count
            mod=obj.modifiers[0]
            assert mod.type=='NODES' and mod.show_render
            obj=mod.properties.inputs.Socket_2.value
            assert obj is not None and obj['Wudang_ID']==key
        geom=obj.data
        v,t=io.geometry(key)
        assert obj['Source_triangles']==len(t)
        ground=key.startswith(('m_','w_','d_'))
        if not full and ground:v,t=io.simplify(key,v,t,io.thin(key))
        assert len(geom.polygons)==len(t) and len(geom.vertices)==len(v)
        assert np.array_equal(array(geom.vertices,'co',3),v[:,:3]),key
        assert np.array_equal(array(geom.loops,'vertex_index',1,'i4').reshape(-1,3),t[:,:3]),key
        attrs=np.asarray([int(m.name[:3])for m in geom.materials])
        assert np.array_equal(attrs[array(geom.polygons,'material_index',1,'i4').ravel()],t[:,3].astype('u4')>>24),key
        if geom.uv_layers:
            coords=array(geom.uv_layers[0].uv,'vector',2)
            assert np.allclose(coords,v[t[:,:3].ravel(),6:]),key
        totals['prototypes' if count else 'terrain' if ground else 'architecture']+=len(t)
    assert totals['tree_instances']==1035406 and totals['architecture']==4828608
    assert totals['terrain']==(9570164 if full else 1120080)
    report['counts']=totals
    print('Production mesh indices, transforms, UVs and material IDs verified',totals,flush=True)
    examples={}
    for j in [0,312,780,2355,3978,4910,5820,6460,7079]:
        SC.frame_set(j+1)
        assert np.max(np.abs(np.array(a.matrix_world.translation)-p[j,:3]))<.001
        assert np.max(np.abs(np.array(b.matrix_world.translation)-p[j,:3]))<.001
        assert abs(a.data.lens-18./p[j,18])<.0001
        g=bpy.context.evaluated_depsgraph_get()
        count=sum(bool(e.is_instance) for e in g.object_instances)
        expected=0
        if j in (0,6460):
            for k,n in io.INDEX.items():
                if not n:continue
                xyz=io.instances(k)[:,:3]
                expected+=int(np.sum(np.linalg.norm(xyz-p[j,:3],axis=1)<180.))
            assert count>0 and abs(count-expected)<=1,(count,expected)
        examples[str(j+1)]=count
    report['preview_instance_counts']=examples
    path=QA/('blender-'+label+'.json');path.write_text(json.dumps(report,indent=2,ensure_ascii=False),'utf8')
    print('Verified',path,flush=True)
if __name__=='__main__':verify()
