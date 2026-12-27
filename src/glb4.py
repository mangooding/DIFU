"""Export the animated wardens to glTF 2.0 using only DIFU's pinned libraries.

python -B src/glb4.py --out work/bronze/models [--layers 1 8 14]
Each .glb contains one six-second clip, with Actor, Tools and Mechanism
grouped independently. Geometry uses metres, +Y up and +Z forward.
"""
import argparse, json, os, struct, time, zipfile
from pathlib import Path

os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
from bronze4 import Model, np
from cinema4 import animate, masks4, vestments4, implements4, dais4
from players import NAMES
from edit import levels
from scipy.spatial.transform import Rotation

SLUGS=('ChangSheGui HongXianNiang ShanXiao BaiWuChang ZhangZengPo HanBa '
       'MaMian HeiWuChang EGui NiuTou FuBeiGui YeCha ShuiGui ZhongKui '
       'ZhuiYuGui LuoCha MoGui CuiPanGuan').split()
FPS=24
LAST=6*FPS
TIMES=np.arange(LAST+1,dtype='<f4')/FPS
TYPES={'<f4':5126,'<u4':5125,'<u2':5123,'|u1':5121}
DTYPES={v:np.dtype(k) for k,v in TYPES.items()}
ARITY={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
IDENTITY=np.eye(4)
HELD={2:{1,3},8:set(range(21)),9:{0},16:set(range(18))}

def linear(c):
    a=np.clip(c,0.,1.)
    return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)

def append(a,obj):
    a.append(obj)
    return len(a)-1

def parent(b):
    """Use the nearest unscaled joint for the two-link IK segments.
    Local coordinates on both sides of a scaled skirt/lid matrix eliminate
    the otherwise non-decomposable shear of its secondary animation.
    """
    if b in ('head','upperL','upperR','foreL','foreR','handL','handR'):return 'chest'
    if b in ('chest','skirt') or b.startswith(('thigh','shin','foot')):return 'hips'
    if b.startswith(('tie','hem')):return 'skirt'
    if b.startswith('digit'):return 'hand'+b[5]
    if b.startswith('iris'):return 'lid'+b[-1]
    if b.startswith('beard'):return 'jaw'
    if b.startswith(('lid','arch','ear','tress','hinge')) or b in ('jaw','cavity','millcrown'):
        return 'head'
    return None

def split_trs(m):
    pos=m[:,:3,3]
    rs=m[:,:3,:3]
    size=np.linalg.norm(rs,axis=1)
    assert np.all(size>1.e-8)
    size[:,2]*=np.sign(np.linalg.det(rs))
    quat=Rotation.from_matrix(rs/size[:,None,:]).as_quat()
    # The two representations q and -q must be selected continuously.
    flips=np.sum(quat[1:]*quat[:-1],axis=1)<0
    quat[1:]*=np.cumprod(np.where(flips,-1.,1.))[:,None]
    return dict(translation=pos,rotation=quat,scale=size)

def scene(n):
    m=Model()
    masks4.build(m,n)
    vestments4.build(m,n)
    prop_start=len(m.v)
    implements4.build(m,n)
    prop_end=len(m.v)
    if n==1:dais4.build(m,n)    # retain the speaking ribbon only
    vertices,faces=m.bake()
    names=list(m.bones)
    sets={}
    for idx,(part,f) in enumerate(zip(m.v,m.f)):
        name=names[int(part[0,10])]
        if idx>=prop_end and not name.startswith('ribbon'):continue
        if idx<prop_start:group='Actor'
        elif name in ('prop','second','chest') or name.startswith('ribbon'):group='Tools'
        elif name.startswith('mechanism') and int(name[9:]) in HELD.get(n,set()):group='Tools'
        else:group='Mechanism'
        # Keep the joint-weighted skull a single mesh across the mandible.
        if np.ptp(part[:,10])>0:
            assert group=='Actor' and name in ('head','jaw')
            name='Skin'
        sets.setdefault((group,name),[]).append(f)
    del m,faces
    sets={k:np.concatenate(chunks) for k,chunks in sets.items()}
    return vertices,names,sets

def sample(n):
    # Frame 143 occupies [143/24, 6). The last key closes that interval.
    keys=[animate(n,j/FPS) for j in range(LAST)]
    keys.append(keys[-1])
    return {key:np.array([b[key] for b in keys]) for key in keys[0]}

def pad(data,byte=b'\x00'):
    return data+byte*((-len(data))%4)

class GLB:
    def __init__(self,n,motion):
        self.motion=motion
        self.n=n
        self.blob=bytearray()
        self.materials={}
        self.idx={}
        self.title=f'{n:02} {levels[n-1]} · {NAMES[n-1]}'
        self.animation={'name':self.title,'channels':[],'samplers':[]}
        self.doc={
            'asset':{'version':'2.0','generator':'DIFU · Bronze / glb4',
                     'extras':{'source':'https://github.com/mangooding/DIFU',
                     'layer':n,'resident':NAMES[n-1],'fps':FPS,'frames':LAST}},
            'scene':0, 'scenes':[{'name':self.title,'nodes':[]}],
            'animations':[self.animation],'nodes':[],'meshes':[],'materials':[],
            'bufferViews':[],'accessors':[]}
        self.clock=self.put(TIMES,'SCALAR',bounds=True)

    def put(self,data,form,kind='<f4',target=None,bounds=False,normalized=False):
        a=np.ascontiguousarray(data,dtype=kind).reshape(-1,ARITY[form])
        assert len(a)>0 and np.isfinite(a).all()
        view=dict(buffer=0,byteOffset=len(self.blob),byteLength=a.nbytes)
        if target:view['target']=target
        self.blob.extend(pad(a.tobytes()))
        desc=dict(bufferView=append(self.doc['bufferViews'],view),
                  componentType=TYPES[kind],count=len(a),type=form)
        if normalized:desc['normalized']=True
        if bounds:
            desc.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
        return append(self.doc['accessors'],desc)

    def material(self,code):
        # Non-emissive paint varies by vertex; metalness and roughness by group.
        if code in self.materials:return self.materials[code]
        lit=code>=256
        metal=.10 if lit else code*.125
        pbr=dict(baseColorFactor=[1.,1.,1.,1.],metallicFactor=metal,
                 roughnessFactor=.63-.34*metal)
        mat=dict(doubleSided=True,pbrMetallicRoughness=pbr,name=f'Alloy {metal:.3f}')
        if lit:
            c=code%16777216
            strength=code//16777216/100.
            mat['name']=f'Light {c:06x}'
            mat['emissiveFactor']=linear(np.array([c>>16,(c>>8)&255,c&255])/255.).tolist()
            ext='KHR_materials_emissive_strength'
            self.doc['extensionsUsed']=[ext]
            mat['extensions']={ext:{'emissiveStrength':strength}}
        self.materials[code]=append(self.doc['materials'],mat)
        return self.materials[code]

    def node(self,name,up=None):
        index=append(self.doc['nodes'],{'name':name})
        if up is None:self.doc['scenes'][0]['nodes'].append(index)
        else:self.doc['nodes'][up].setdefault('children',[]).append(index)
        return index

    def joint(self,group,bone):
        key=group,bone
        if key in self.idx:return self.idx[key]
        par=parent(bone) if group=='Actor' else None
        up=self.joint(group,par) if par else self.groups[group]
        i=self.node(bone if group!='Tools' or bone!='chest' else 'Stele',up)
        self.idx[key]=i
        local=self.motion[bone]
        if par:local=np.linalg.inv(self.motion[par])@local
        obj=self.doc['nodes'][i]
        obj['extras']={'bone':bone}
        for attr,v in split_trs(local).items():
            obj[attr]=v[0].tolist()
            if np.max(np.abs(v-v[:1]))<2.e-7:continue
            out=self.put(v,'VEC4' if attr=='rotation' else 'VEC3')
            ref=append(self.animation['samplers'],dict(input=self.clock,output=out,interpolation='LINEAR'))
            self.animation['channels'].append({'sampler':ref,'target':dict(node=i,path=attr)})
        return i

    def mesh(self,v,tri,group,bone,bones):
        if bone=='Skin':
            # glTF ignores a skinned mesh's own transform. The root-level
            # geometry is driven by head-local skin joints, just as in GLSL.
            i=self.node('Portrait · animated jaw')
            joints=np.unique(v[np.unique(tri),10]).astype('i4')
            nodes=[self.joint(group,bones[p]) for p in joints]
            assert len(nodes)<256
            inverse=self.put(np.tile(IDENTITY,(len(nodes),1,1)),'MAT4')
            skin=dict(name='Mandible',joints=nodes,skeleton=self.joint(group,'head'),
                      inverseBindMatrices=inverse)
            self.doc['nodes'][i]['skin']=append(self.doc.setdefault('skins',[]),skin)
        else:i=self.joint(group,bone)
        shape=dict(name=bone,primitives=[])
        self.doc['nodes'][i]['mesh']=append(self.doc['meshes'],shape)
        metal=v[tri[:,0],9]
        code=np.rint(np.minimum(1.,metal)*8).astype('i8')
        lit=metal>1.02
        if lit.any():
            col=np.rint(v[tri[lit,0],6:9]*255).astype('i8')
            code[lit]=np.rint(metal[lit]*100).astype('i8')*16777216+col@np.array([65536,256,1])
        for c in np.unique(code):
            subset=tri[code==c]
            index,local=np.unique(subset.ravel(),return_inverse=True)
            q=v[index]
            color=np.ones((len(q),4),dtype='<u2')*65535
            color[:,:3]=np.rint(linear(q[:,6:9])*65535)
            attributes={'POSITION':self.put(q[:,:3],'VEC3',target=34962,bounds=True),
                        'NORMAL':self.put(q[:,3:6],'VEC3',target=34962),
                        'COLOR_0':self.put(color,'VEC4','<u2',34962,normalized=True)}
            if bone=='Skin':
                j=np.zeros((len(q),4),dtype='u1')
                j[:,0]=np.searchsorted(joints,q[:,10])
                attributes['JOINTS_0']=self.put(j,'VEC4','|u1',34962)
                j[:,0]=255
                attributes['WEIGHTS_0']=self.put(j,'VEC4','|u1',34962,normalized=True)
            ref=self.put(local,'SCALAR','<u2' if len(q)<65536 else '<u4',34963)
            shape['primitives'].append(dict(attributes=attributes,indices=ref,material=self.material(int(c))))

    def pack(self,vertices,bones,sets):
        self.groups={g:self.node(g) for g in ('Actor','Tools','Mechanism')
                     if any(k[0]==g for k in sets)}
        for (g,b),tri in sets.items():self.mesh(vertices,tri,g,b,bones)
        self.doc['buffers']=[{'byteLength':len(self.blob)}]
        js=pad(json.dumps(self.doc,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode('utf8'),b' ')
        size=28+len(js)+len(self.blob)
        return (struct.pack('<4sIII4s',b'glTF',2,size,len(js),b'JSON')+js+
                struct.pack('<I4s',len(self.blob),b'BIN\0')+self.blob)

def verify(file,motion):
    """Parse the emitted binary, evaluate each hierarchy and compare every key."""
    data=file.read_bytes()
    magic,version,size,jlen,tag=struct.unpack_from('<4sIII4s',data)
    assert (magic,version,size,tag)==(b'glTF',2,len(data),b'JSON')
    obj=json.loads(data[20:20+jlen])
    blen,btag=struct.unpack_from('<I4s',data,20+jlen)
    stream=memoryview(data)[28+jlen:]
    assert blen==len(stream)==obj['buffers'][0]['byteLength'] and btag==b'BIN\0'
    def read(i):
        a=obj['accessors'][i]
        view=obj['bufferViews'][a['bufferView']]
        offset=view['byteOffset']
        assert not offset%4 and offset+view['byteLength']<=blen
        kind=DTYPES[a['componentType']]
        z=np.frombuffer(stream[offset:offset+view['byteLength']],dtype=kind)
        return z.reshape(a['count'],ARITY[a['type']])
    anim=obj['animations'][0]
    nodes=obj['nodes']
    curves={}
    for ch in anim['channels']:
        target=ch['target']
        s=anim['samplers'][ch['sampler']]
        assert np.array_equal(read(s['input']).ravel(),TIMES)
        vals=read(s['output'])
        assert len(vals)==len(TIMES)
        curves[target['node'],target['path']]=vals
    seen=set()
    errors=[]
    def walk(i,world):
        assert i not in seen
        seen.add(i)
        node=nodes[i]
        if 'extras' in node:
            def track(name):
                return curves.get((i,name),np.broadcast_to(node[name],(len(TIMES),len(node[name]))))
            local=np.tile(IDENTITY,(len(TIMES),1,1))
            local[:,:3,3]=track('translation')
            rot=track('rotation')
            assert np.max(np.abs(np.linalg.norm(rot,axis=1)-1))<.00001
            local[:,:3,:3]=Rotation.from_quat(rot).as_matrix()*track('scale')[:,None,:]
            world=world@local
            bone=node['extras']['bone']
            err=float(np.max(abs(world-motion[bone])))
            assert err<.00001,(bone,err)
            errors.append(err)
        if 'mesh' in node:
            for primitive in obj['meshes'][node['mesh']]['primitives']:
                q=primitive['attributes']
                pts=read(q['POSITION'])
                assert read(primitive['indices']).max()<len(pts)
                assert all(len(read(k))==len(pts) for k in q.values())
                assert np.max(abs(np.linalg.norm(read(q['NORMAL']),axis=1)-1))<.0001
                if 'skin' in node:
                    sk=obj['skins'][node['skin']]
                    assert np.array_equal(read(sk['inverseBindMatrices']).reshape(-1,4,4),np.tile(IDENTITY,(len(sk['joints']),1,1)))
                    assert read(q['JOINTS_0']).max()<len(sk['joints'])
                    assert np.all(read(q['WEIGHTS_0']).sum(axis=1)==255)
        for j in node.get('children',[]):walk(j,world)
    for i in obj['scenes'][0]['nodes']:walk(i,IDENTITY)
    assert len(nodes)==len(seen) and len(curves)>10 and len(TIMES)==145
    return len(nodes),len(curves),max(errors)

def export(n,folder):
    out=folder/f'{n:02}_{SLUGS[n-1]}.glb'
    start=time.perf_counter()
    vertices,names,sets=scene(n)
    samples=sample(n)
    pack=GLB(n,samples)
    binary=pack.pack(vertices,names,sets)
    tmp=out.with_suffix('.pending')
    tmp.write_bytes(binary)
    count,channels,error=verify(tmp,samples)
    tmp.replace(out)
    print(f'{n:02} {len(binary):,} B, {count} nodes, {channels} channels, max error {error:.2g}, {time.perf_counter()-start:.1f}s',flush=True)
    return out

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=Path('work/bronze/models'))
    parser.add_argument('--layers',type=int,nargs='+',choices=range(1,19))
    parser.add_argument('--reuse',action='store_true',help='Reuse previously verified GLBs after interruption')
    opt=parser.parse_args()
    opt.out.mkdir(parents=True,exist_ok=True)
    models=[]
    for n in opt.layers or range(1,19):
        file=opt.out/f'{n:02}_{SLUGS[n-1]}.glb'
        if not (opt.reuse and file.exists()):export(n,opt.out)
        models.append(file)
    if not opt.layers:
        path=opt.out.parent/'DIFU_Bronze_Characters.zip'
        tmp=path.with_suffix('.pending')
        with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as bundle:
            for f in models:bundle.write(f,arcname=f.name)
        with zipfile.ZipFile(tmp) as bundle:
            assert len(bundle.namelist())==18 and bundle.testzip() is None
        tmp.replace(path)
        print(path,path.stat().st_size,'bytes',flush=True)

if __name__=='__main__':main()
