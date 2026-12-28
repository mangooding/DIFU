"""Export the 18 three-dimensional DIFU courts to self-contained glTF 2.0.

python -B src/glb5.py [--nocturne] --out work/world/models [--layers 1 8 14] [--reuse]
Meshes and transforms come from the film. The animated camera uses a fixed
median FOV in core glTF; cameras[0].extras.yfov stores exact per-frame radians.
Film-only effects (procedural sky, grading, shadows, atmospheric fog, sparks,
material weathering and text) require cinema5.py. Units are metres, +Y up.
"""
import argparse
import json
from pathlib import Path
import struct
import time
import zipfile

from glb4 import (GLB, Model, np, Rotation, IDENTITY, TIMES, LAST, SLUGS, FPS,
                  DTYPES, ARITY, HELD, append, pad, parent, split_trs)
from cinema5 import animate, actors5, implements4, court5, realm5, descent5


def geometry(n,nocturne=False):
    m = Model()
    sets = {}
    if nocturne:
        from cinema6 import portrait6,court6,procession6
        modules=(('Actor',portrait6),('Mechanism',implements4),('Court',court6),
                 ('Horizon',realm5),('Procession',procession6))
    else:
        modules=(('Actor',actors5), ('Mechanism',implements4),('Court',court5),('Horizon',realm5))
    for group,module in modules:
        first = len(m.v)
        module.build(m,n)
        bones = list(m.bones)
        for i in range(first,len(m.v)):
            part = m.v[i]
            bone = bones[int(part[0,10])]
            g = group
            if g == 'Actor':
                if np.ptp(part[:,10]) > 0:
                    # Preserve connected faces across mandible, finger joints,
                    # shoulders of silk and interlaced locks.
                    bone = 'Skin'
            elif g == 'Mechanism':
                if (bone in ('prop','second','chest') or
                    (bone.startswith('mechanism') and int(bone[9:]) in HELD.get(n,set()))):
                    g = 'Tools'
            elif g == 'Court':
                if bone.startswith('ribbon'):
                    if nocturne:
                        g,bone='Actor','Skin'
                    else:g='Tools'
                elif part[0,9] in (-2,-5):
                    assert bone == 'world'
                    g = 'Water' if part[0,9] == -2 else 'Silk'
            sets.setdefault((g,bone),[]).append(m.f[i])
    vertices,faces = m.bake()
    count = len(faces)
    del m,faces
    sets = {k:np.concatenate(f) for k,f in sets.items()}
    assert sum(map(len,sets.values())) == count
    v = vertices[:,9]
    # Special shader surfaces -> portable metallic/roughness approximations.
    # Basalt, liquid, lava, ice, silk, well, gold inlay.
    for a,b in ((-1,.13),(-2,.81),(-3,1.3),(-4,.64),(-5,.05),(-7,.88),(-8,1.48)):
        v[np.rint(v) == a] = b
    assert v.min() >= 0
    np.clip(vertices[:,6:9],0.,1.,out=vertices[:,6:9])
    return vertices,bones,sets,count


def sample(n,nocturne=False):
    if nocturne:
        from cinema6 import animate as pose,route6 as lens_track
    else:
        pose,lens_track=animate,descent5
    motion = {}
    fovs = []
    for j in range(LAST):
        t = j/FPS
        b = pose(n,t)
        eye,view,lens,_ = lens_track.camera(n,t,b)
        h = np.linalg.norm(lens[:,1])
        fovs.append(float(2*np.arctan(h)))
        # The off-screen film framebuffer stores rows top-down. glTF's +Y
        # points up. Its optical axis is -Z, and its basis has determinant +1.
        camera = IDENTITY.copy()
        camera[:3,3] = eye
        camera[:3,:3] = lens @ np.diag([.5625/h,-1/h,-1.])
        assert np.isclose(np.linalg.det(camera[:3,:3]),1.)
        assert np.allclose((view@camera)[:2,:],np.diag([.5625/h,-1/h,1.,1.])[:2,:])
        b['Camera'] = camera
        for key,value in b.items():
            if getattr(value,'shape',None) == (4,4):
                motion.setdefault(key,[]).append(value)
    # Hold the final exposure until exactly six seconds.
    for k,v in motion.items():
        assert len(v) == LAST
        motion[k] = np.stack([*v,v[-1]])
    return motion,fovs+[fovs[-1]]


def upstream(bone):
    if bone.startswith('pendent'):
        return 'skirt'
    if bone.startswith('middigit'):
        return bone[3:]
    if bone.startswith('tipdigit'):
        return 'mid'+bone[3:]
    if bone.startswith(('tie','hem','tress','beard')) and bone[-1].isdigit():
        j = int(bone[-1])
        return bone[:-1] + (str(j-1) if j else '')
    return parent(bone)


class World(GLB):
    def channel(self,node,path,values):
        form = {'rotation':'VEC4','weights':'SCALAR'}.get(path,'VEC3')
        sampler = dict(input=self.clock,output=self.put(values,form),interpolation='LINEAR')
        ref = append(self.animation['samplers'],sampler)
        self.animation['channels'].append(dict(sampler=ref,target=dict(node=node,path=path)))

    def joint(self,group,bone):
        key = group,bone
        if key in self.idx:
            return self.idx[key]
        up = upstream(bone) if group == 'Actor' else None
        container = self.joint(group,up) if up else self.groups[group]
        node = self.node(bone,container)
        self.idx[key] = node
        local = self.motion[bone]
        if up:
            local = np.linalg.inv(self.motion[up])@local
        target = self.doc['nodes'][node]
        target['extras'] = dict(bone=bone)
        for attr,values in split_trs(local).items():
            target[attr] = values[0].tolist()
            if np.max(abs(values-values[:1])) >= 2e-7:
                self.channel(node,attr,values)
        return node

    def waves(self,group,bone):
        # Decompose sin(phi-wt) into two spatial morph targets with animated
        # cos/sin weights. This reproduces sculpt5.vert without vertex caches.
        node = self.idx[group,bone]
        mesh = self.doc['meshes'][self.doc['nodes'][node]['mesh']]
        for primitive in mesh['primitives']:
            loc = self.doc['accessors'][primitive['attributes']['POSITION']]
            offset = self.doc['bufferViews'][loc['bufferView']]['byteOffset']
            xyz = np.frombuffer(self.blob,'<f4',loc['count']*3,offset).copy().reshape(-1,3)
            x,y,z = xyz.T
            if group == 'Water':
                terms = [(1,.017,13*np.hypot(x,z),5.),(1,.013,4*x+np.pi/2,-2.)]
            else:
                terms = [(2,.155,2.4*y+x,2.24),(2,.073,8*x,3.),(0,.116,1.67*y+np.pi/2,1.93)]
            weights,targets = [],[]
            for axis,amp,phase,rate in terms:
                clock = np.minimum(TIMES,TIMES[-2])*rate
                for f,w in ((np.sin(phase),np.cos(clock)),(-np.cos(phase),np.sin(clock))):
                    delta = np.zeros_like(xyz)
                    delta[:,axis] = amp*f
                    pos = self.put(delta,'VEC3',target=34962,bounds=True)
                    targets.append(dict(POSITION=pos))
                    weights.append(w)
            primitive['targets'] = targets
        mesh['weights'] = [float(w[0]) for w in weights]
        self.channel(node,'weights',np.stack(weights,axis=1).ravel())

    def pack_world(self,v,bones,sets,fovs,nocturne=False):
        asset = self.doc['asset']
        asset['generator'] = 'DIFU · World / glb5'
        asset['extras']['notes'] = ('Editable 3D meshes, sampled animation, median vertical FOV. '
            'See camera extras for exact yfov. Atmosphere, lighting, procedural surface details, '
            'sparks, typography and color grading are applied in cinema5.py.')
        if nocturne:
            asset['generator']='DIFU · Nocturne / glb5'
            asset['extras']['notes']=asset['extras']['notes'].replace('cinema5','cinema6')
        self.groups = {group:self.node(group) for group in dict.fromkeys(g for g,_ in sets)}
        for (group,bone),tri in sets.items():
            self.mesh(v,tri,group,bone,bones)
            if bone == 'Skin':
                skin = self.doc['skins'][-1]
                skin.update(name='Linked surfaces',skeleton=self.groups['Actor'])
                self.doc['meshes'][-1]['name'] = 'Linked surfaces'
            if group in ('Water','Silk'):
                self.waves(group,bone)
        for node in self.doc['nodes']:
            if 'skin' in node:
                node['name'] = 'Portrait · hands · trailing cloth and hair'
        self.groups['Lens'] = self.node('Descent')
        cam = self.joint('Lens','Camera')
        self.doc['nodes'][cam]['camera'] = 0
        self.doc['cameras'] = [dict(name=self.title,type='perspective',
            perspective=dict(aspectRatio=16/9,znear=.075,zfar=210.,yfov=float(np.median(fovs))),
            extras=dict(yfov=fovs,fps=FPS,unit='rad'))]
        self.doc['buffers'] = [dict(byteLength=len(self.blob))]
        js = pad(json.dumps(self.doc,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode(),b' ')
        return struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(self.blob),len(js),b'JSON')+js+struct.pack('<I4s',len(self.blob),b'BIN\0')+self.blob


def verify(path,motion,count):
    data = path.read_bytes()
    hdr,ver,size,n,tag = struct.unpack_from('<4sIII4s',data)
    assert (hdr,ver,size,tag) == (b'glTF',2,len(data),b'JSON')
    d = json.loads(data[20:20+n])
    stream = memoryview(data)[28+n:]
    assert struct.unpack_from('<I4s',data,20+n) == (len(stream),b'BIN\0')
    assert len(stream) == d['buffers'][0]['byteLength']

    def read(i):
        a = d['accessors'][i]
        view = d['bufferViews'][a['bufferView']]
        pos,end = view['byteOffset'],view['byteOffset']+view['byteLength']
        assert not pos%4 and end <= len(stream)
        return np.frombuffer(stream[pos:end],DTYPES[a['componentType']]).reshape(a['count'],ARITY[a['type']])

    curves = {}
    anim = d['animations'][0]
    for c in anim['channels']:
        target = c['target']
        s = anim['samplers'][c['sampler']]
        assert np.array_equal(read(s['input']).ravel(),TIMES)
        curves[target['node'],target['path']] = read(s['output']).reshape(len(TIMES),-1)
    assert len(d['cameras'][0]['extras']['yfov']) == len(TIMES)
    nodes = d['nodes']
    seen,errors = set(),[]
    triangles = 0

    def check(i,world):
        nonlocal triangles
        assert i not in seen
        seen.add(i)
        node = nodes[i]
        if 'extras' in node:
            def track(k):
                return curves.get((i,k),np.broadcast_to(node[k],(len(TIMES),len(node[k]))))
            local = np.tile(IDENTITY,(len(TIMES),1,1))
            local[:,:3,3] = track('translation')
            rot = track('rotation')
            assert abs(np.linalg.norm(rot,axis=1)-1.).max() < 1e-5
            local[:,:3,:3] = Rotation.from_quat(rot).as_matrix()*track('scale')[:,None,:]
            world = world@local
            bone = node['extras']['bone']
            err = float(abs(world-motion[bone]).max())
            assert err < 1e-5,(bone,err)
            errors.append(err)
        if 'mesh' in node:
            for p in d['meshes'][node['mesh']]['primitives']:
                q = p['attributes']
                size = len(read(q['POSITION']))
                assert all(len(read(x)) == size for x in q.values())
                assert abs(np.linalg.norm(read(q['NORMAL']),axis=1)-1).max() < .0001
                indices = read(p['indices'])
                assert len(indices)%3 == 0 and indices.max() < size
                triangles += len(indices)//3
                if 'skin' in node:
                    sk = d['skins'][node['skin']]
                    assert np.array_equal(read(sk['inverseBindMatrices']).reshape(-1,4,4),np.tile(IDENTITY,(len(sk['joints']),1,1)))
                    assert read(q['JOINTS_0']).max() < len(sk['joints'])
                    assert np.all(read(q['WEIGHTS_0']).sum(axis=1) == 255)
                if 'targets' in p:
                    assert all(len(read(x['POSITION'])) == size for x in p['targets'])
                    assert len(p['targets']) == curves[i,'weights'].shape[1]
        for j in node.get('children',[]):
            check(j,world)
    for root in d['scenes'][0]['nodes']:
        check(root,IDENTITY)
    assert len(nodes) == len(seen) and len(curves)>10 and triangles == count
    return len(nodes),len(curves),max(errors)


def export(n,path,nocturne=False):
    start = time.perf_counter()
    vertices,bones,sets,count = geometry(n,nocturne)
    motion,fovs = sample(n,nocturne)
    packet = World(n,motion).pack_world(vertices,bones,sets,fovs,nocturne)
    del vertices,bones,sets
    pending = path.with_suffix('.pending')
    pending.write_bytes(packet)
    del packet
    nodes,tracks,err = verify(pending,motion,count)
    pending.replace(path)
    print(f'{n:02} {count:,} triangles, {nodes} nodes, {tracks} tracks, max error {err:.2g}, {path.stat().st_size:,} bytes, {time.perf_counter()-start:.1f}s',flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--nocturne',action='store_true')
    parser.add_argument('--layers',type=int,nargs='+',choices=range(1,19))
    parser.add_argument('--reuse',action='store_true',help='Resume a verified export from identical sources')
    options = parser.parse_args()
    if not options.out:
        options.out=Path('work/nocturne/models' if options.nocturne else 'work/world/models')
    options.out.mkdir(parents=True,exist_ok=True)
    names = []
    for n in options.layers or range(1,19):
        path = options.out/f'{n:02}_{SLUGS[n-1]}.glb'
        if not (options.reuse and path.is_file()):
            export(n,path,options.nocturne)
        names.append(path)
    if not options.layers:
        bundle = options.out.parent/('DIFU_Nocturne_Scenes.zip' if options.nocturne else 'DIFU_World_Scenes.zip')
        temp = bundle.with_suffix('.pending')
        with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
            for path in names:
                z.write(path,arcname=path.name)
        with zipfile.ZipFile(temp) as z:
            assert len(z.namelist()) == 18 and z.testzip() is None
        temp.replace(bundle)
        print(bundle,bundle.stat().st_size,'bytes',flush=True)


if __name__ == '__main__':
    main()
