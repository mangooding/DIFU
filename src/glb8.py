"""DIFU / Embodied. Animated glTF figures and held objects, without sets or cameras.

python -B src/glb8.py
python -B src/glb8.py --tails [--layers 1 15]

Default clips span the 144 exposures of a chapter. --tails also bakes the
outgoing performance under the next brush transition (10-16 more exposures,
zero on the last layer). Both modes use the film's time map and hold the
final sample up to the exact end of the clip. Metres, Y up, 24 fps.
"""
import argparse
import json
import os
from pathlib import Path
import struct
import time
import zipfile

os.environ['OPENBLAS_NUM_THREADS'] = os.environ['OMP_NUM_THREADS'] = '1'
from glb4 import (ARITY, DTYPES, FPS, LAST, TIMES, SLUGS, IDENTITY, Model,
                  Rotation, np, split_trs)
from glb5 import World
from ink7 import LAPS, cue
import portrait8
import props8


def geometry(n):
    m = Model()
    groups = {}
    for group, module in [('Actor', portrait8), ('Tools', props8)]:
        first = len(m.v)
        module.build(m, n)
        names = list(m.bones)
        for part, faces in zip(m.v[first:], m.f[first:]):
            # A single connected strip may span several mandible, lip,
            # eyelid, finger, ribbon or thread joints. Keep it together.
            name = 'Skin' if np.ptp(part[:, 10]) else names[int(part[0, 10])]
            groups.setdefault((group, name), []).append(faces)
    vertices, faces = m.bake()
    assert 'world' not in names and np.min(vertices[:, 9]) >= 0
    np.clip(vertices[:, 6:9], 0., 1., out=vertices[:, 6:9])
    groups = {key: np.concatenate(parts) for key, parts in groups.items()}
    assert sum(map(len, groups.values())) == len(faces)
    return vertices, names, groups, len(faces)


def sample(n, frames):
    tracks = {}
    for j in range(frames):
        t = cue(n+10, j)/FPS
        bones = portrait8.pose(n, t)
        props8.animate(n, t, bones)
        for name, matrix in bones.items():
            if getattr(matrix, 'shape', None) == (4, 4):
                tracks.setdefault(name, []).append(matrix)
    return {name: np.stack([*values, values[-1]]) for name, values in tracks.items()}


class Figure(World):
    """Re-use Bronze's indexed material writer and World's distal joint hierarchy."""
    def __init__(self, n, motion, frames):
        self.times = np.arange(frames+1, dtype='<f4')/FPS
        super().__init__(n, motion)
        self.root = self.node(self.title)
        self.doc['asset']['generator'] = 'DIFU / Embodied / glb8'
        self.doc['asset']['extras'].update(
            frames=frames, chapterFrames=LAST, overlapFrames=frames-LAST,
            filmStartFrame=864+(n-1)*LAST,
            sourceFrames=[cue(n+10, j) for j in range(frames)],
            notes='Editable body and props. Background, camera, lights, ink and lettering are film passes.')

    def put(self, data, *args, **kwargs):
        return super().put(self.times if data is TIMES else data, *args, **kwargs)

    def node(self, name, up=None):
        if name in ('Actor', 'Tools'):
            up = self.root
        return super().node(name, up)

    def joint(self, group, bone):
        # The original skin writer requests 'head' as the default skeleton.
        # Flexible implements use their own root, with no duplicate face.
        if group == 'Tools' and bone == 'head':
            return self.groups[group]
        if not bone.startswith(('lip', 'ala')):
            return super().joint(group, bone)
        if (group, bone) not in self.idx:
            idx = self.node(bone, self.joint(group, 'head'))
            self.idx[group, bone] = idx
            node = self.doc['nodes'][idx]
            node['extras'] = {'bone': bone}
            local = np.linalg.inv(self.motion['head']) @ self.motion[bone]
            for path, values in split_trs(local).items():
                node[path] = values[0].tolist()
                if np.max(np.abs(values-values[:1])) >= 2e-7:
                    self.channel(idx, path, values)
        return self.idx[group, bone]

    def mesh(self, vertices, tri, group, bone, names):
        start = len(self.doc['nodes'])
        super().mesh(vertices, tri, group, bone, names)
        if bone == 'Skin':
            label = 'Face, fingers and cloth' if group == 'Actor' else (
                'Mouth silk' if self.n == 1 else 'Needle thread')
            self.doc['nodes'][start]['name'] = label
            self.doc['meshes'][-1]['name'] = label
            self.doc['skins'][-1].update(name=label, skeleton=self.groups[group])


def verify(data, times, motion, names, count):
    """Re-evaluate every emitted animation key, including the optional tail."""
    magic, version, size, n, tag = struct.unpack_from('<4sIII4s', data)
    assert (magic, version, size, tag) == (b'glTF', 2, len(data), b'JSON')
    doc = json.loads(data[20:20+n])
    assert 'cameras' not in doc and len(doc['animations']) == 1
    blob = memoryview(data)[28+n:]
    assert len(blob) == doc['buffers'][0]['byteLength']
    assert struct.unpack_from('<I4s', data, 20+n) == (len(blob), b'BIN\0')

    def read(i):
        a = doc['accessors'][i]
        v = doc['bufferViews'][a['bufferView']]
        pos, end = v['byteOffset'], v['byteOffset']+v['byteLength']
        assert not pos%4 and end <= len(blob)
        return np.frombuffer(blob[pos:end], DTYPES[a['componentType']]).reshape(a['count'], ARITY[a['type']])

    anim = doc['animations'][0]
    curves = {}
    for chan in anim['channels']:
        target = chan['target']
        sampler = anim['samplers'][chan['sampler']]
        assert np.array_equal(read(sampler['input']).ravel(), times)
        vals = read(sampler['output'])
        assert len(vals) == len(times)
        curves[target['node'], target['path']] = vals

    nodes = doc['nodes']
    seen, joints, errors = set(), set(), []
    triangles = 0

    def walk(i, world):
        nonlocal triangles
        assert i not in seen
        seen.add(i)
        node = nodes[i]
        if 'extras' in node:
            name = node['extras']['bone']
            joints.add(name)
            def track(key):
                return curves.get((i, key), np.broadcast_to(node[key], (len(times), len(node[key]))))
            local = np.tile(IDENTITY, (len(times), 1, 1))
            local[:, :3, 3] = track('translation')
            rot = track('rotation')
            assert np.abs(np.linalg.norm(rot, axis=1)-1.).max() < 1e-5
            local[:, :3, :3] = Rotation.from_quat(rot).as_matrix()*track('scale')[:, None, :]
            world = world @ local
            error = float(np.max(np.abs(world-motion[name])))
            assert error < 1e-5, (name, error)
            errors.append(error)
        if 'mesh' in node:
            for p in doc['meshes'][node['mesh']]['primitives']:
                attr = p['attributes']
                xyz, idx = read(attr['POSITION']), read(p['indices'])
                assert len(idx)%3 == 0 and np.isfinite(xyz).all() and idx.max() < len(xyz)
                assert all(len(read(x)) == len(xyz) for x in attr.values())
                assert np.max(abs(np.linalg.norm(read(attr['NORMAL']), axis=1)-1.)) < .0001
                triangles += len(idx)//3
                if 'skin' in node:
                    skin = doc['skins'][node['skin']]
                    j = skin['joints']
                    assert np.array_equal(read(skin['inverseBindMatrices']).reshape(-1,4,4),
                                          np.tile(IDENTITY, (len(j),1,1)))
                    assert read(attr['JOINTS_0']).max() < len(j)
                    assert np.all(read(attr['WEIGHTS_0']).sum(axis=1) == 255)
        for child in node.get('children', []):
            walk(child, world)

    for root in doc['scenes'][0]['nodes']:
        walk(root, IDENTITY)
    # Release the recursive closure (including the binary and animation data)
    # before the next actor is baked on a shared-memory rendering machine.
    del walk
    assert len(seen) == len(nodes) and triangles == count, (len(seen), len(nodes), triangles, count)
    assert set(names) <= joints, set(names)-joints
    return len(curves), max(errors)


def export(n, tails):
    started = time.perf_counter()
    frames = LAST + (LAPS[n] if tails and n < 18 else 0)
    vertices, names, sets, count = geometry(n)
    # The former mouth cavity now belongs to the individual lip joints.
    # Count only joints referenced by triangles, one group at a time.
    referenced = np.zeros(len(vertices), dtype=bool)
    for tri in sets.values():
        referenced[tri] = True
    used = {names[i] for i in np.unique(vertices[referenced, 10]).astype(int)}
    motion = sample(n, frames)
    writer = Figure(n, motion, frames)
    packet = writer.pack(vertices, names, sets)
    times = writer.times
    del writer, vertices, sets
    tracks, error = verify(packet, times, motion, used, count)
    print(f'{n:02} {count} triangles, {len(used)} joints, {tracks} tracks, {frames} frames, '
          f'max error {error:.3g}, {time.perf_counter()-started:.1f}s', flush=True)
    return packet


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=Path(os.environ.get(
        'DIFU_CACHE', Path(__file__).resolve().parents[1]/'output')))
    parser.add_argument('--tails', action='store_true', help='Include the full outgoing overlap')
    parser.add_argument('--layers', type=int, nargs='+', choices=range(1,19),
                        help='Write individual GLBs only, without an archive')
    opt = parser.parse_args()
    opt.out.mkdir(parents=True, exist_ok=True)
    filename = lambda n: f'{n:02}_{SLUGS[n-1]}.glb'
    if opt.layers:
        for n in opt.layers:
            (opt.out/filename(n)).write_bytes(export(n, opt.tails))
        return
    suffix = '_Tails' if opt.tails else ''
    path = opt.out/f'DIFU_Embodied_Characters{suffix}.zip'
    temp = path.with_suffix('.pending')
    with zipfile.ZipFile(temp, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=5) as z:
        for n in range(1,19):
            info = zipfile.ZipInfo(filename(n))
            z.writestr(info, export(n, opt.tails), compress_type=zipfile.ZIP_DEFLATED, compresslevel=5)
    with zipfile.ZipFile(temp) as z:
        assert len(z.namelist()) == 18 and z.testzip() is None
    temp.replace(path)
    print(path, path.stat().st_size, 'bytes', flush=True)


if __name__ == '__main__':
    main()
