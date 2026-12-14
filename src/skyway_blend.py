"""Blender 5.2 companion for the final Wudang flight. Run in a separate background session."""
import bpy,sys,time,math,os,gc,json
from pathlib import Path
from mathutils import Matrix,Vector
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sky_io as io
ROOT=io.ROOT;V3=ROOT/'inputs'
TEST='--sample' in sys.argv
FULL='--full-terrain' in sys.argv
TARGET=ROOT/'projects'/('Wudang-Full.blend' if FULL else 'Wudang-Lite.blend')
if TEST:TARGET=ROOT/'work'/'staging-test.blend'
TARGET.parent.mkdir(exist_ok=True,parents=True)
if not bpy.app.background:raise RuntimeError('This builder is for --background only')
if TARGET.exists():raise FileExistsError(TARGET)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.edit.use_global_undo=False
bpy.context.preferences.filepaths.save_version=0
D=bpy.data
SC=bpy.context.scene
SC.name='雨霁金顶 · 118 秒'
def coll(label,parent=None):
    group=D.collections.new(label)
    (SC.collection if parent is None else parent).children.link(group)
    return group
LENSES=coll('01　摄影机与灯光')
HALLS=coll('02　宫观与山门')
GROUND=coll('03　山体与水系')
TREES=coll('04　林木 · 按相机距离显示')
BANK=D.collections.new('原型库 · 针阔混交林');BANK.use_fake_user=True
ZONES={'gate':'01　玄岳门','yuzhen':'02　玉真宫','huilong':'03　回龙观','well':'04　磨针井','laojun':'05　老君堂','fuzhen':'06　太子坡 · 复真观','bridge':'07　剑河','zixiao':'08　紫霄宫','nanyan':'09　南岩','langmei':'10　榔梅祠','chaotian':'11　朝天宫','tian1':'12　一天门','tian2':'13　二天门','tian3':'14　三天门','jinding':'15　金顶 · 太和宫'}
halls={k:coll(v,HALLS) for k,v in ZONES.items()}
mount={k:coll(v,GROUND) for k,v in [('w','01　天际山脊'),('m','02　航线沿途'),('d','03　景区细部')]}
labels={'xuanyue':'玄岳门牌坊与山道','plaque':'治世玄岳 · 匾','yuzhen':'玉真宫建筑群','courts':'院落与主殿','river':'剑河与桥','winding':'九曲黄河墙','cloudtower':'五云楼与庭院','banks':'坡岸','overhang':'绝壁与栈道','stone_shrine':'南岩石殿与龙头香','courtyard':'南岩宫院落','layers':'崖壁岩层','sky_gate':'天门与石阶','gilded_bronze':'金殿 · 铜铸鎏金','ramparts':'紫金城 · 城垣与磴道','lower_precinct':'太和宫下院','strata':'天柱峰 · 岩体','bronze_relief':'金殿 · 浮雕'}
forestnames=['栎类','阔叶','杉形','山松','灌丛','初秋叶','柱柏','高干杉']
palette={0:'朱墙灰泥',1:'青石路面',2:'条石砌体',3:'石雕与望柱',4:'朱漆',5:'木作',6:'琉璃飞檐',7:'匾上金字',8:'青铜',9:'宫灯',10:'梁枋彩绘',11:'木格花窗',12:'瓦垄',13:'檐下浮雕',15:'溪流池水',16:'树皮',17:'影壁',18:'林下土壤',19:'细部石刻',20:'石隙苔草',21:'山岩',22:'鎏金青铜',23:'金殿铜瓦',25:'南岩岩层',127:'远山林地'}
materials={}
def mat(k):
    k=int(k)
    if k in materials:return materials[k]
    m=D.materials.new(f'{k:03}　'+palette.get(k,f'叶簇 {k-30:02}'))
    if not m.node_tree:m.use_nodes=True
    materials[k]=m
    nt=m.node_tree;ns=nt.nodes;ln=nt.links.new
    bs=next(n for n in ns if n.type=='BSDF_PRINCIPLED')
    bs.location=(250,100);next(n for n in ns if n.type=='OUTPUT_MATERIAL').location=(595,180)
    def node(t,x,y):
        a=ns.new(t);a.location=(x,y);return a
    def image(path,x,y):
        a=node('ShaderNodeTexImage',x,y);a.image=D.images.load(str(path),check_existing=True)
        return a
    def mod(a,b,f=.32,x=-82):
        z=node('ShaderNodeMixRGB',x,160);z.blend_type='MULTIPLY';z.inputs[0].default_value=f
        ln(a,z.inputs[1]);ln(b,z.inputs[2]);return z.outputs[0]
    pig=node('ShaderNodeAttribute',-980,340);pig.attribute_name='Pigment'
    albedo=pig.outputs['Color']
    shiny=k in (7,8,13,22,23);leaf=30<=k<48
    bs.inputs['Roughness'].default_value={1:.398,4:.413,5:.447,6:.253,7:.303,8:.416,12:.311,15:.088,22:.207,23:.245}.get(k,.738)
    if shiny or k==15:bs.inputs['Metallic'].default_value={7:.84,8:.66,13:.68,22:.91,23:.935,15:.236}[k]
    if k in (9,7):
        ln(pig.outputs['Color'],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=.34 if k==9 else .058
    if k in (10,11,17) or leaf:
        name='needles_%02d.png'%(k-30) if leaf else 'art_%02d.png'%{10:0,11:1,17:2}[k]
        tex=image(V3/'common'/name,-600,-62)
        if leaf:
            tex.extension='CLIP'
            ln(tex.outputs['Alpha'],bs.inputs['Alpha'])
            albedo=mod(albedo,tex.outputs['Color'],.46)
            bs.inputs['Roughness'].default_value=.643
            bs.inputs['Specular IOR Level'].default_value=.138
        elif k==11:albedo=mod(albedo,tex.outputs['Color'],.91)
        else:albedo=tex.outputs['Color']
    surface={0:('grey_plaster_02',3.7),1:('monastery_stone_floor',3.3),2:('old_stone_wall_02',3.45),3:('mossy_rock',1.34),4:('dark_wood',1.12),5:('weathered_brown_planks',2.27),8:('mossy_rock',.56),12:('grey_plaster_02',.98),15:('mossy_rock',7.98),16:('chinese_cedar_bark',1.91),18:('forest_ground_04',3.),19:('old_sandstone_02',1.9),21:('mossy_rock',4.1),22:('mossy_rock',1.2),23:('grey_plaster_02',.89),25:('rock_pitted_mossy',4.2),127:('forest_ground_04',7.1)}
    if k in surface:
        name,sz=surface[k]
        tex=image(V3/'data'/'surfaces'/(name+'_Diffuse.jpg'),-785,-67)
        coord=node('ShaderNodeTexCoord',-1280,-70);unit=node('ShaderNodeVectorMath',-1070,-73)
        unit.operation='SCALE';unit.inputs['Scale'].default_value=1/sz
        ln(coord.outputs['Object'],unit.inputs[0]);ln(unit.outputs[0],tex.inputs[0])
        tex.projection='BOX';tex.projection_blend=.205
        bw=node('ShaderNodeRGBToBW',-478,-134);ln(tex.outputs[0],bw.inputs[0])
        boost=node('ShaderNodeMath',-272,-89);boost.operation='MULTIPLY';boost.inputs[1].default_value=3.83
        ln(bw.outputs[0],boost.inputs[0]);albedo=mod(albedo,boost.outputs[0],.127 if shiny else .33)
        bump=node('ShaderNodeBump',-8,-265);bump.inputs['Strength'].default_value=.16 if shiny else .246
        bump.inputs['Distance'].default_value=.017 if shiny else .142 if k in (15,21,25,127) else .043
        ln(bw.outputs[0],bump.inputs['Height']);ln(bump.outputs[0],bs.inputs['Normal'])
    ln(albedo,bs.inputs['Base Color'])
    return m
def mesh_object(name,container,points,faces=None,color=None,types=None,uv=None):
    m=D.meshes.new(name)
    m.vertices.add(len(points))
    m.vertices.foreach_set('co',np.ascontiguousarray(points,dtype='f4').ravel())
    if faces is not None and len(faces):
        f=np.ascontiguousarray(faces,'i4')
        m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.ravel())
        m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i4'))
    m.update()
    if faces is not None and len(faces):
        if uv is not None:
            layer=m.uv_layers.new(name='Pattern')
            layer.uv.foreach_set('vector',np.ascontiguousarray(uv[f],dtype='f4').ravel())
        if color is not None:
            layer=m.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='CORNER')
            values=np.ones((len(f),4),'f4');values[:,:3]=np.minimum(color,1.)**2.18
            layer.data.foreach_set('color',np.repeat(values,3,axis=0).ravel())
            m.color_attributes.active_color=layer
        if types is not None:
            vals,ids=np.unique(types,return_inverse=True)
            for k in vals:m.materials.append(mat(k))
            m.polygons.foreach_set('material_index',np.asarray(ids,'i4').ravel())
    ob=D.objects.new(name,m);container.objects.link(ob)
    return ob
def identity(ob,k,count):
    ob['Wudang_ID']=k
    ob['Source_triangles']=int(count)
    ob['OptiX_SHA256']=io.INPUTS['planet/'+k+'.mesh']['sha256']
def build_sites():
    pal=json.loads((V3/'common'/'palace.json').read_text('utf8'))
    for k in io.INDEX:
        if not k.startswith(('build_','zx_')):continue
        if TEST and k not in ('build_jinding_gilded_bronze','build_gate_plaque','zx_000'):continue
        if k.startswith('zx_'):
            n=int(k[3:]);zone='zixiao'
            name=f'{n+1:02}　'+pal[n]['name'].split(' /')[0]
        else:
            zone,part=k[6:].split('_',1)
            name=ZONES[zone].split('　')[1]+' · '+labels.get(part,part)
        v,t=io.geometry(k);c,q=io.color(t)
        ob=mesh_object(name,halls[zone],v[:,:3],t[:,:3],c,q,v[:,6:]if np.isin(q,[10,11,17,12,23]).any()else None)
        identity(ob,k,len(t))
        if k=='build_jinding_gilded_bronze':bpy.context.view_layer.objects.active=ob
    print('Sites complete',len(D.meshes),flush=True)
def build_ground():
    for k in io.INDEX:
        if not k.startswith(('w_','m_','d_')):continue
        if TEST and k not in ('d_jinding','m_002','w_0_1920'):continue
        v,t=io.geometry(k)
        count=len(t)
        if not FULL:v,t=io.simplify(k,v,t,io.thin(k))
        if not len(t):continue
        c,q=io.ground_colors(t,v)
        label={'w':'远山','m':'谷地','d':'近景'}[k[0]]
        name=label+' · '+ZONES.get(k[2:],k[2:])
        ob=mesh_object(name,mount[k[0]],v[:,:3],t[:,:3],c,q)
        identity(ob,k,count)
        ob.data.polygons.foreach_set('use_smooth',np.ones(len(t),bool))
    print('Terrain complete',len(D.meshes),flush=True)
def animate(id,tracks):
    a=D.actions.new(id.name+' · 60 fps')
    slot=a.slots.new(id_type=id.id_type,name=id.name)
    layer=a.layers.new('武当山 · 连续轨迹')
    strip=layer.strips.new(type='KEYFRAME')
    bag=strip.channelbags.new(slot)
    ad=id.animation_data_create();ad.action=a;ad.action_slot=slot
    for path,values in tracks:
        values=np.asarray(values,dtype='f4')
        if values.ndim==1:values=values[:,None]
        for i,val in enumerate(values.T):
            f=bag.fcurves.new(data_path=path,index=i)
            pair=np.column_stack((np.arange(len(val),dtype='f4')+1,val))
            f.keyframe_points.add(len(val))
            f.keyframe_points.foreach_set('co',pair.ravel())
            for pt in f.keyframe_points:pt.interpolation='LINEAR'
            f.update()
def cameras():
    p=io.CAM
    for b in (False,True):
        name='B · 360° 3840×1920' if b else 'A · FPV 3840×2160'
        d=D.cameras.new(name);ob=D.objects.new(name,d);LENSES.objects.link(ob)
        if b:d.type='PANO';d.panorama_type='EQUIRECTANGULAR'
        else:SC.camera=ob
        d.clip_start=.06;d.clip_end=62000;d.display_size=.52;d.sensor_fit='HORIZONTAL';d.sensor_width=36.
        d.passepartout_alpha=1.
        ob.rotation_mode='QUATERNION'
        basis=np.empty((len(p),3,3),'f4')
        basis[:,0]=p[:,15:18]if b else p[:,3:6]
        basis[:,1]=np.array([0.,0.,1.])if b else p[:,6:9]
        basis[:,2]=-p[:,12:15]if b else -p[:,9:12]
        rot=[];last=None
        for v in basis:
            q=Matrix(v.T.tolist()).to_quaternion()
            if last is not None and last.dot(q)<0:q.negate()
            rot.append(list(q));last=q
        animate(ob,[('location',p[:,:3]),('rotation_quaternion',rot)])
        if not b:animate(d,[('lens',18./p[:,18]),('dof.focus_distance',p[:,19])])
    for sec,title in [(0,'雨入山门'),(5.2,'穿玄岳门'),(11.8,'玉真宫'),(19.3,'回龙观'),(25.2,'磨针井'),(29.9,'老君堂'),(34,'太子坡'),(38.2,'九曲黄河墙'),(43.92,'复真观'),(49.83,'剑河'),(57,'暴雨 · 紫霄宫'),(61.75,'碑亭'),(66.57,'紫霄殿'),(77,'南岩绝壁'),(81.92,'龙头香'),(89,'榔梅祠'),(93.7,'朝天宫'),(96.5,'云心'),(99,'破云'),(104.5,'太和宫'),(107.7,'金殿'),(114.7,'回望')]:
        SC.timeline_markers.new(title,frame=round(sec*60)+1)
    print('Two camera animations ready',flush=True)
def tree_group():
    g=D.node_groups.new('山林实例 · 限距预览','GeometryNodeTree')
    g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    src=g.interface.new_socket(name='树木原型',in_out='INPUT',socket_type='NodeSocketObject')
    for name,default in [('视图半径',180.),('离线半径',560.)]:
        s=g.interface.new_socket(name=name,in_out='INPUT',socket_type='NodeSocketFloat')
        s.default_value=default;s.min_value=0.;s.max_value=65000.
    def node(t,x,y):
        n=g.nodes.new(t);n.location=(x,y);return n
    ln=g.links.new
    inp=node('NodeGroupInput',-935,295);dst=node('NodeGroupOutput',581,254)
    inst=node('GeometryNodeInstanceOnPoints',308,255)
    proto=node('GeometryNodeObjectInfo',-250,408);proto.inputs['As Instance'].default_value=True
    ln(inp.outputs['树木原型'],proto.inputs['Object'])
    ln(inp.outputs[0],inst.inputs['Points']);ln(proto.outputs['Geometry'],inst.inputs['Instance'])
    for j,(key,socket) in enumerate([('Rotation','Rotation'),('Size','Scale')]):
        n=node('GeometryNodeInputNamedAttribute',14,-135-197*j)
        n.data_type='FLOAT_VECTOR';n.inputs['Name'].default_value=key
        ln(n.outputs['Attribute'],inst.inputs[socket])
    cam=node('GeometryNodeObjectInfo',-930,-276);cam.inputs['Object'].default_value=SC.camera
    xyz=node('GeometryNodeInputPosition',-922,-182)
    dist=node('ShaderNodeVectorMath',-672,-207);dist.operation='DISTANCE'
    ln(cam.outputs['Location'],dist.inputs[0]);ln(xyz.outputs[0],dist.inputs[1])
    view=node('GeometryNodeIsViewport',-926,12)
    switch=node('GeometryNodeSwitch',-666,74);switch.input_type='FLOAT'
    ln(view.outputs[0],switch.inputs['Switch']);ln(inp.outputs['视图半径'],switch.inputs['True']);ln(inp.outputs['离线半径'],switch.inputs['False'])
    less=node('ShaderNodeMath',-319,33);less.operation='LESS_THAN'
    ln(dist.outputs['Value'],less.inputs[0]);ln(switch.outputs[0],less.inputs[1])
    ln(less.outputs[0],inst.inputs['Selection'])
    ln(inst.outputs['Instances'],dst.inputs[0])
    return g,src.identifier
def add_trees():
    g,ident=tree_group()
    import hashlib
    def signature(p,f):
        return hashlib.sha256(p.astype('<f4').tobytes()+f.astype('<i4').tobytes()).digest()
    prototypes={}
    for item in json.loads((V3/'common'/'trees.json').read_text('utf8')):
        with np.load(V3/'common'/item['file'])as ref:
            sig=signature(ref['v'][:,:3],ref['f'])
        prototypes.setdefault(sig,[]).append(item)
    for j,(k,count) in enumerate((i for i in io.INDEX.items()if i[1])):
        if TEST and j not in (0,2,6,48):continue
        v,t=io.geometry(k);c,q=io.color(t);pt=io.instances(k)
        proto=prototypes[signature(v[:,:3],t[:,:3])].pop(0)
        assert proto['tri']==len(t)
        label=f"{j+1:02}　{forestnames[proto['species']]} L{proto['level']} · {count:,} 株"
        src=mesh_object('原型 '+k,BANK,v[:,:3],t[:,:3],c,q,v[:,6:])
        identity(src,k,len(t))
        ob=mesh_object(label,TREES,pt[:,:3])
        ob['Wudang_ID']=k;ob['OptiX_SHA256']=io.INPUTS['planet/'+k+'.inst']['sha256']
        scale=np.column_stack([pt[:,3]*pt[:,6],pt[:,3]*pt[:,6],pt[:,3]])
        rot=np.zeros_like(scale);rot[:,2]=pt[:,4]
        for field,value in [('Size',scale),('Rotation',rot)]:
            attr=ob.data.attributes.new(field,'FLOAT_VECTOR','POINT')
            attr.data.foreach_set('vector',np.ascontiguousarray(value,'f4').ravel())
        mod=ob.modifiers.new('种植 · 两档距离','NODES')
        mod.node_group=g
        getattr(mod.properties.inputs,ident).value=src
    print('Forest batches',len(TREES.objects),flush=True)
def lights():
    world=D.worlds.new('雨过天晴 · 环境光')
    if not world.node_tree:world.use_nodes=True
    SC.world=world
    nt=world.node_tree;background=next(n for n in nt.nodes if n.type=='BACKGROUND')
    tex=nt.nodes.new('ShaderNodeTexEnvironment');tex.location=(-560,150)
    tex.image=D.images.load(str(V3/'data'/'kloofendal_38d_partly_cloudy_puresky.hdr'))
    tint=nt.nodes.new('ShaderNodeMixRGB');tint.location=(-239,160);tint.blend_type='MIX'
    nt.links.new(tex.outputs['Color'],tint.inputs[1]);nt.links.new(tint.outputs[0],background.inputs[0])
    tint.inputs[2].default_value=(.284,.366,.402,1.)
    sun=D.lights.new('破云 · 日照','SUN');sun.color=(1.,.809,.585);sun.angle=.028
    lamp=D.objects.new('金顶日光',sun);LENSES.objects.link(lamp)
    s=Vector((math.cos(-.923)*math.cos(.553),math.sin(-.923)*math.cos(.553),math.sin(.553)))
    lamp.location=s*1700;lamp.rotation_euler=(-s).to_track_quat('-Z','Y').to_euler()
    for second,energy,overcast,strength in [(0,.78,.89,1.13),(31,.48,.94,.88),(60,.24,.96,.69),(87,.22,.98,.63),(96,.09,.99,.75),(98,.56,.81,.93),(100,4.0,.14,.53),(102,5.4,.04,.61),(118,5.4,.04,.61)]:
        frame=1+second*60
        sun.energy=energy;sun.keyframe_insert('energy',frame=frame)
        for socket,val in [(tint.inputs[0],overcast),(background.inputs[1],strength)]:
            socket.default_value=val;socket.keyframe_insert('default_value',frame=frame)
def setup():
    SC.render.engine='CYCLES';SC.cycles.samples=24;SC.cycles.max_bounces=5;SC.cycles.use_denoising=True
    SC.render.resolution_x=3840;SC.render.resolution_y=2160;SC.render.resolution_percentage=100
    SC.render.fps=60;SC.render.fps_base=1.;SC.render.filepath='//stills/wudang_'
    SC.render.image_settings.file_format='PNG';SC.frame_start=1;SC.frame_end=7080
    SC.unit_settings.system='METRIC';SC.view_settings.view_transform='AgX'
    SC['Project']='Wudang Flythrough | one-box-u | CC BY 4.0'
    SC['Camera_SHA256']=io.INPUTS['planet/camera.bin']['sha256']
    SC['Terrain']='full'if FULL else 'light'
    SC['Render_source']='production/skyway.zip'
    sound=ROOT/'inputs'/'audio'/'master.m4a'
    ed=SC.sequence_editor_create()
    strip=ed.strips.new_sound('雨霁金顶 · 声轨',str(sound),1,1)
    strip.sound.pack();strip.sound.filepath='//inputs/audio/master.m4a'
    SC.render.use_sequencer=False
    notes=D.texts.new('阅读我 · 雨霁金顶')
    notes.write('Wudang Flythrough — one-box-u / CC BY 4.0. See CREDITS.md for third-party terms and attribution.\n')
    notes.write('雨霁金顶  /  武当山  /  60 fps  /  7,080 帧\n\n')
    notes.write('A 为穿越机镜头，B 为水平全景。全景输出需改选 B，并将尺寸改为 3840 × 1920。两台摄影机的位置完全相同。时间轴标出了主要游览点。音频已打包。\n\n')
    notes.write('建筑和林木位置取自成片的光追数据。编辑时按镜头距离显示林木，半径可在几何节点修改器调整。大型林地在近处可恢复原型的细节。\n')
    notes.write('地形使用原始三角网。\n' if FULL else '为便于编辑，远山和地表沿用原数据的抽稀网格。高密度原始网格保存在 production/skyway.zip。\n')
    notes.write('本工程可编辑相机、几何、灯光和近似材质。最终影片使用独立的 OptiX 渲染器制作，雨丝、云层、檐下水流和光学处理请在原渲染源中调整。编辑本文件不会自动改变 MP4。\n')
    notes.write('数字地表、地表覆盖和树高资料的许可与署名见项目 README。片中飞行时间经过压缩，不用于实飞导航。')
def finish():
    SC.frame_set(6461)
    for screen in D.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                v=area.spaces.active;v.region_3d.view_perspective='CAMERA'
                v.clip_end=64000;v.clip_start=.06
                v.region_3d.view_camera_zoom=8.
                v.overlay.show_overlays=False;v.shading.type='SOLID';v.shading.color_type='VERTEX'
                v.shading.show_cavity=True;v.shading.cavity_type='SCREEN'
    for im in D.images:
        if im.source=='FILE' and not im.packed_file:
            im.pack();im.filepath='//packed/'+Path(im.filepath).name
    for area in [area for screen in D.screens for area in screen.areas]:
        for sp in area.spaces:
            if sp.type=='FILE_BROWSER' and sp.params is not None:sp.params.directory=b'//'
    tmp=TARGET.with_name(TARGET.stem+'.staging.blend')
    if tmp.exists():raise FileExistsError(tmp)
    result=bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress="--uncompressed" not in sys.argv,relative_remap=False)
    assert 'FINISHED' in result and tmp.is_file()
    tmp.rename(TARGET)
    print('SAVED',TARGET,TARGET.stat().st_size,'objects',len(D.objects),'packed',sum(1 for im in D.images if im.packed_file),flush=True)
os.chdir(ROOT)
setup();cameras();lights();build_sites();gc.collect();build_ground();gc.collect();add_trees();finish()

