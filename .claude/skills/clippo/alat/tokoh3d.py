"""Tokoh 3D siap main untuk Blender (bpy). Dipakai dari skrip adegan:

  sys.path.insert(0, '.../alat'); from tokoh3d import *
  a = kartun('Knight'); main(a, 'Sit_Chair_Idle', 1)              tokoh kartun KayKit, 76 gerakan
  b = orang('Military_Male_02'); main(b, 'm_cell_phone_textmessage', 1); bicara(b, 'mulut.json', 1); kedip(b, 1, 200); raut(b, 'AK_44_MouthSmileLeft', .4, 1)
  b.akar.location = (1, 0, 0)

Pasang dulu dengan pasang-3d.sh. Semua detik dihitung dalam nomor gambar (FPS adegan). KayKit CC0, Rocketbox MIT: boleh dipakai cari uang, sebut Microsoft Rocketbox di keterangan video.
"""
import glob, json, math, os, random
import bpy, bmesh
from mathutils import Matrix, Quaternion, Vector

D = os.path.expanduser('~/.cache/clippo/orang3d/'); KK = D + 'kaykit/addons/kaykit_character_pack_adventures/Characters/gltf/'
class Tokoh: pass


def _kurva(a): return a.layers[0].strips[0].channelbags[0].fcurves


def _baru(f, **k):
    lama, lama_a = set(bpy.data.objects), set(bpy.data.actions); f(**k)
    return [o for o in bpy.data.objects if o not in lama], [a for a in bpy.data.actions if a not in lama_a]


def _tokoh(o, nama):
    t = Tokoh(); t.laju = {}; t.semua = o; t.nama = nama; t.tulang = next(x for x in o if x.type == 'ARMATURE'); t.daging = [x for x in o if x.type == 'MESH']
    t.akar = bpy.data.objects.new(nama, None); bpy.context.scene.collection.objects.link(t.akar)
    for x in o:
        if x.parent is None: m = x.matrix_world.copy(); x.parent = t.akar; x.matrix_world = m
    return t


def kartun(nama, pegang=(), helm=True):      # Knight, Barbarian, Mage, Rogue, Rogue_Hooded; pegang = benda yang tetap terlihat
    o, g = _baru(bpy.ops.import_scene.gltf, filepath=KK + nama + '.glb'); t = _tokoh([x for x in o if x.name.split('.')[0] != 'Icosphere'], nama); t.gerak = {a.name.split('.')[0]: a for a in g}; bpy.data.objects.remove(next(x for x in o if x.name.startswith('Icosphere')), do_unlink=True); t.semua = [x for x in t.semua]
    for x in t.daging:
        if x.parent_type == 'BONE' and x.parent_bone.startswith('handslot') and x.name.split('.')[0] not in pegang: x.hide_render = x.hide_viewport = True
        for p in x.data.polygons: p.use_smooth = True
    if t.tulang.animation_data:
        for n in list(t.tulang.animation_data.nla_tracks): t.tulang.animation_data.nla_tracks.remove(n)
    fps = bpy.context.scene.render.fps / bpy.context.scene.render.fps_base; t.laju = {n: fps for n in t.gerak}; k = next(x for x in t.daging if '_Head' in x.name); _mata(k); t.daging.append(_mulut(k, t))
    for x in t.daging:
        if 'Helmet' in x.name and not helm: x.hide_render = x.hide_viewport = True
    return t


def _mata(k):      # kelopak: dua pulau mata di kepala dipipihkan
    b = bmesh.new(); b.from_mesh(k.data); b.verts.ensure_lookup_table(); k.shape_key_add(name='Basis', from_mix=False)
    for nama, sisi in (('AK_09_EyeBlinkLeft', 1), ('AK_10_EyeBlinkRight', -1)):
        q = k.shape_key_add(name=nama, from_mix=False); q.value = 0; V = [v for v in b.verts if .13 < v.co.x * sisi < .285 and v.co.y < -.33 and 1.53 < v.co.z < 1.69 and all(w.co.z < 1.684 for f in v.link_faces for w in f.verts) and _gelap(k, v)]; z = sum(v.co.z for v in V) / max(1, len(V)) - .015
        for v in V: q.data[v.index].co.z = z + (v.co.z - z) * .1
    b.free()


_px = {}
def _gelap(k, v):
    if not v.link_loops: return False
    g = next(n.image for n in k.data.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE' and n.image); W, H = g.size
    if g.name not in _px: _px[g.name] = g.pixels[:]
    u = k.data.uv_layers[0].data[v.link_loops[0].index].uv; i = (int(u.y * H) % H * W + int(u.x * W) % W) * 4; return sum(_px[g.name][i:i + 3]) < .75


BUKA = {'aa': (.085, .075), 'E': (.11, .042), 'I': (.115, .028), 'O': (.058, .068), 'U': (.042, .045), 'FF': (.075, .013), 'TH': (.075, .022), 'DD': (.075, .024), 'KK': (.078, .03), 'CH': (.055, .032), 'SS': (.085, .018), 'nn': (.078, .024), 'RR': (.062, .03)}
def _mulut(k, t, z=1.375):      # mulut bulat gelap dengan lidah, menempel di lengkung muka; tertutup = tidak terlihat
    N, R = 28, 6; me = bpy.data.meshes.new('mulut'); P = [(0, 0)] + [(j / R * math.cos(i / N * math.tau), j / R * math.sin(i / N * math.tau)) for j in range(1, R + 1) for i in range(N)]; F = [(0, 1 + i, 1 + (i + 1) % N) for i in range(N)] + [(1 + (j - 1) * N + i, 1 + j * N + i, 1 + j * N + (i + 1) % N, 1 + (j - 1) * N + (i + 1) % N) for j in range(1, R) for i in range(N)]
    bpy.context.view_layer.update(); dg = [k.data.vertices[i].co.copy() for i in range(len(k.data.vertices))]; from mathutils.bvhtree import BVHTree; T = BVHTree.FromPolygons(dg, [tuple(p.vertices) for p in k.data.polygons])
    def tempel(w, h, maju):
        o = []
        for x, y in P: X, Z = x * w, z - .012 + y * h * (1 if y < 0 else .75); p = T.ray_cast(Vector((X, -3, Z)), Vector((0, 1, 0)))[0]; o.append((X, (p.y if p else -.4) - maju, Z))
        return o
    me.from_pydata(tempel(.02, .002, -.004), [], F); o = bpy.data.objects.new('Mulut', me); bpy.context.scene.collection.objects.link(o); o.parent = t.tulang; o.matrix_parent_inverse = k.matrix_parent_inverse.copy(); o.matrix_basis = k.matrix_basis.copy()
    for n, w, r in (('mulut', (.09, .012, .015, 1), .6), ('lidah', (.75, .16, .15, 1), .45)): m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = w; b.inputs['Roughness'].default_value = r; me.materials.append(m)
    for p in me.polygons: c = [sum(P[i][a] for i in p.vertices) / len(p.vertices) for a in (0, 1)]; p.material_index = int((c[0] / .62) ** 2 + ((c[1] + .95) / .6) ** 2 < 1); p.use_smooth = True
    o.shape_key_add(name='Basis', from_mix=False)
    for n, (w, h) in BUKA.items():
        q = o.shape_key_add(name='AA_VI_' + n, from_mix=False); q.value = 0
        for v, c in zip(q.data, tempel(w * 1.15, h * 1.35, .02)): v.co = c
    if k.vertex_groups: g = max(k.vertex_groups, key=lambda g: g.name.lower() == 'head'); o.vertex_groups.new(name=g.name).add(range(len(P)), 1, 'REPLACE'); a = o.modifiers.new('a', 'ARMATURE'); a.object = t.tulang
    return o


def orang(nama):      # Military_Male_02, Military_Male_03, Military_Male_05, Military_Female_01
    S = bpy.context.scene; fps = (S.render.fps, S.render.fps_base); F = f'{D}ms/orang/{nama}/'; o, g = _baru(bpy.ops.import_scene.fbx, filepath=F + nama + '_facial.fbx', use_anim=False); S.render.fps, S.render.fps_base = fps; t = _tokoh(o, nama); t.gerak = {}; G = glob.glob(F + '*.jpg') + glob.glob(F + '*.png')
    for d in t.daging:
        for m in d.data.materials:
            bagian = m.name.split('.')[0].split('_', 1)[-1]; m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); b = N.new('ShaderNodeBsdfPrincipled'); k = N.new('ShaderNodeOutputMaterial'); L.new(b.outputs[0], k.inputs[0]); cari = lambda j: next((x for x in G if f'_{bagian}_{j}' in os.path.basename(x)), None)
            def gambar(j, warna):
                p = cari(j)
                if not p: return None
                n = N.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(p, check_existing=True); n.image.colorspace_settings.name = 'sRGB' if warna else 'Non-Color'; return n
            c = gambar('color', 1); n = gambar('normal', 0); b.inputs['Roughness'].default_value = .62 if 'head' in bagian else .85; b.inputs['Specular IOR Level'].default_value = .35
            if c: L.new(c.outputs[0], b.inputs['Base Color'])
            if c and c.image.file_format == 'PNG': L.new(c.outputs[1], b.inputs['Alpha'])
            if n: q = N.new('ShaderNodeNormalMap'); q.inputs[0].default_value = .8; L.new(n.outputs[0], q.inputs[1]); L.new(q.outputs[0], b.inputs['Normal'])
            if 'head' in bagian: b.inputs['Subsurface Weight'].default_value = .08; b.inputs['Subsurface Radius'].default_value = (.01, .004, .002)
    return t


def _ambil(t, nama):
    if nama in t.gerak: return t.gerak[nama]
    f = f'{D}ms/gerak/{nama}.fbx'; S = bpy.context.scene
    if not os.path.exists(f): raise SystemExit(f'Gerakan {nama} belum ada. Punya {t.nama}: {sorted(t.gerak) or sorted(os.path.basename(x)[:-4] for x in glob.glob(D + "ms/gerak/*.fbx"))}')
    fps = (S.render.fps, S.render.fps_base); o, _ = _baru(bpy.ops.import_scene.fbx, filepath=f); asal = next(x for x in o if x.type == 'ARMATURE'); A = asal.animation_data.action; laju = S.render.fps / S.render.fps_base; S.render.fps, S.render.fps_base = fps
    rel = lambda b: (b.parent.matrix_local.inverted() if b.parent else Matrix()) @ b.matrix_local
    muka = {b.name for b in t.tulang.data.bones['Bip01 Head'].children_recursive}; C = {b.name: (rel(b), rel(asal.data.bones[b.name])) for b in t.tulang.data.bones if b.name in asal.data.bones and b.name not in muka}; K = {}
    for c in _kurva(A):
        n = c.data_path.split('"')[1] if '"' in c.data_path else None
        if n is None and c.data_path in ('location', 'rotation_euler'): K.setdefault((None, c.data_path), {})[c.array_index] = c      # badan utuh: jalan, duduk, berputar
        if n in C: K.setdefault((n, c.data_path.rsplit('.', 1)[1]), {})[c.array_index] = c
    B = bpy.data.actions.new(nama); sl = B.slots.new(id_type='OBJECT', name=t.nama); bag = B.layers.new('g').strips.new(type='KEYFRAME').channelbag(sl, ensure=True).fcurves
    for (n, j), k in K.items():
        if j == 'rotation_quaternion' and len(k) == 4: r = C[n][0].to_quaternion().inverted() @ C[n][1].to_quaternion(); ubah = lambda v: r @ Quaternion(v)
        elif n is None and len(k) == 3: ubah = Vector
        else: continue
        T = sorted({p.co.x for c in k.values() for p in c.keyframe_points}); V = []; q0 = None
        for x in T:
            v = ubah([k[i].evaluate(x) for i in range(len(k))])
            if n and q0 is not None and q0.dot(v) < 0: v = -v
            q0 = v; V.append(v)
        for i in range(len(k)):
            c = bag.new(f'pose.bones["{n}"].{j}' if n else j, index=i); c.keyframe_points.add(len(T)); c.keyframe_points.foreach_set('co', [y for x, v in zip(T, V) for y in (x, v[i])]); c.keyframe_points.foreach_set('interpolation', [1] * len(T)); c.update()
    for x in o: bpy.data.objects.remove(x, do_unlink=True)
    bpy.data.actions.remove(A); t.gerak[nama] = B; t.laju[nama] = laju; return B


def main(t, nama, mulai, ulang=1, cepat=1., sambung=8):      # gerakan disusun berurutan, disambung halus
    a = _ambil(t, nama); d = t.tulang.animation_data or t.tulang.animation_data_create(); d.action = None; n = d.nla_tracks.new(); n.name = nama; s = n.strips.new(nama, int(mulai), a); S = bpy.context.scene; s.scale = S.render.fps / S.render.fps_base / t.laju.get(nama, 24) / cepat; s.repeat = ulang; s.extrapolation = 'HOLD_FORWARD'; s.blend_in = sambung if len(d.nla_tracks) > 1 else 0; return int(s.frame_end)


def _kunci(t, nama, nilai, f):
    for d in t.daging:
        if d.data.shape_keys and nama in d.data.shape_keys.key_blocks: k = d.data.shape_keys.key_blocks[nama]; k.value = nilai; k.keyframe_insert('value', frame=f)


def raut(t, nama, nilai, f, lama=6): _kunci(t, nama, next((d.data.shape_keys.key_blocks[nama].value for d in t.daging if d.data.shape_keys and nama in d.data.shape_keys.key_blocks), 0), f); _kunci(t, nama, nilai, f + lama)


def bicara(t, berkas, mulai, kuat=1.):      # berkas dari mulut.py; bentuk berganti sedikit sebelum bunyinya
    S = bpy.context.scene; fps = S.render.fps / S.render.fps_base; m = json.load(open(berkas)); BENTUK = {k.split('_')[-1]: k for d in t.daging if d.data.shape_keys for k in d.data.shape_keys.key_blocks.keys() if k.startswith('AA_VI_')}
    for x in BENTUK.values(): _kunci(t, x, 0, mulai - 1)
    for i, (w, b, v) in enumerate(m):
        f = mulai + (w - .03) * fps; akhir = mulai + ((m[i + 1][0] if i + 1 < len(m) else w + .15) - .03) * fps; x = BENTUK.get(b)
        if not x or b == 'Sil': continue
        _kunci(t, x, 0, f - 1.6); _kunci(t, x, v * kuat, f + .2); _kunci(t, x, 0, max(akhir, f + 1.2) + .8)


def kedip(t, dari, sampai, benih=1):
    r = random.Random(benih); S = bpy.context.scene; fps = S.render.fps / S.render.fps_base; f = dari + r.uniform(1, 2.5) * fps
    while f < sampai:
        for n in ('AK_09_EyeBlinkLeft', 'AK_10_EyeBlinkRight'): _kunci(t, n, 0, f - 2); _kunci(t, n, 1, f); _kunci(t, n, 0, f + 3)
        f += r.uniform(2.2, 4.8) * fps
