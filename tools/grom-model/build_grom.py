# Builds Grom's armored-orc model (see public/assets/models/CREDITS.md).
# Builds a new Grom from Adrian's sketch on the KayKit Barbarian rig, keeping its
# skeleton, its six animations and its axe. Usage: python -I build_grom.py IN.glb OUT.glb OUT.blend
import bpy, bmesh, sys, math
from mathutils import Matrix, Vector, Euler

src, out_glb, out_blend = sys.argv[-3:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
rig = bpy.data.objects['Rig']
for name in ['Barbarian_ArmLeft','Barbarian_ArmRight','Barbarian_Body','Barbarian_Cape',
             'Barbarian_Hat','Barbarian_Head','Barbarian_LegLeft','Barbarian_LegRight','Icosphere']:
    bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
coll = rig.users_collection[0]

def mat(name, rgb, rough=0.6, metal=0.0, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*rgb, 1)
        b.inputs['Emission Strength'].default_value = emit
    return m

def srgb(h):
    c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

M = {
    'steel': mat('grom_steel', srgb('7d8087'), 0.45, 0.55),
    'steel_dark': mat('grom_steel_dark', srgb('50535a'), 0.5, 0.5),
    'skin': mat('grom_skin', srgb('8fd14f'), 0.75),
    'eyes': mat('grom_eyes', srgb('ffc21a'), 0.4, 0, 3.0),
    'dark': mat('grom_inner', srgb('1b1c20'), 0.9),
}
MAT_ORDER = list(M)

parts = []  # (bmesh-made object)

def add(bm, name, bone, matkey):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob['bone'] = bone; ob['mat'] = matkey
    parts.append(ob)
    return ob

def box(name, bone, matkey, size, loc, rot=(0, 0, 0), taper=None, bevel=0.025):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    if taper:  # (top_x, top_y) scale of the top face (z>0)
        for v in bm.verts:
            if v.co.z > 0: v.co.x *= taper[0]; v.co.y *= taper[1]
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=1, affect='EDGES')
    bmesh.ops.transform(bm, matrix=Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4(), verts=bm.verts)
    return add(bm, name, bone, matkey)

def cyl(name, bone, matkey, r1, r2, length, loc, rot=(0, 0, 0), segs=8):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r1, radius2=r2, depth=length)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4(), verts=bm.verts)
    return add(bm, name, bone, matkey)

def ball(name, bone, matkey, r, loc, scale=(1, 1, 1), segs=10, rings=7):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(loc) @ Matrix.Diagonal((*scale, 1)), verts=bm.verts)
    return add(bm, name, bone, matkey)

def bake_boolean(target, cutter, op='DIFFERENCE'):
    mod = target.modifiers.new('b', 'BOOLEAN')
    mod.object = cutter; mod.operation = op; mod.solver = 'EXACT'
    dg = bpy.context.evaluated_depsgraph_get()
    new = bpy.data.meshes.new_from_object(target.evaluated_get(dg))
    target.modifiers.clear(); target.data = new
    parts.remove(cutter); bpy.data.objects.remove(cutter, do_unlink=True)

# Character faces -Y. +X is his left. Bones are in the T-pose rest.
for s, side in ((1, 'l'), (-1, 'r')):
    # Legs: armored thighs, knees, shins and chunky boots.
    box(f'thigh.{side}', f'upperleg.{side}', 'steel', (0.27, 0.27, 0.27), (s*0.172, 0, 0.405), taper=(1.08, 1.08))
    ball(f'knee.{side}', f'lowerleg.{side}', 'steel_dark', 0.11, (s*0.172, -0.035, 0.285), (1.05, 0.9, 0.9))
    box(f'shin.{side}', f'lowerleg.{side}', 'steel', (0.25, 0.26, 0.2), (s*0.172, 0.0, 0.19), taper=(1.05, 1.05))
    box(f'boot.{side}', f'foot.{side}', 'steel_dark', (0.27, 0.42, 0.15), (s*0.172, -0.07, 0.075), taper=(0.9, 0.85), bevel=0.04)
    # Arms: bare green upper arm, armored gauntlet with a fin, round fist.
    cyl(f'upperarm.{side}', f'upperarm.{side}', 'skin', 0.11, 0.105, 0.32, (s*0.36, 0, 1.105), (0, math.pi/2, 0))
    cyl(f'gauntlet.{side}', f'lowerarm.{side}', 'steel', 0.125, 0.155, 0.29, (s*0.645, 0, 1.105), (0, s*math.pi/2, 0))
    box(f'fin.{side}', f'lowerarm.{side}', 'steel_dark', (0.2, 0.05, 0.12), (s*0.6, 0, 1.27), rot=(0, s*0.3, 0), taper=(0.3, 1), bevel=0.01)
    ball(f'fist.{side}', f'hand.{side}', 'steel', 0.125, (s*0.85, 0, 1.095), (1.05, 1, 0.95))
    # Big angular pauldrons, a diamond seen from the front.
    box(f'pauldron.{side}', f'upperarm.{side}', 'steel', (0.3, 0.42, 0.3), (s*0.33, 0, 1.29), rot=(0, s*math.radians(45), 0), bevel=0.025)
    # Pointed orc ears sticking out of the helmet.
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.07, radius2=0.0, depth=0.3)
    bmesh.ops.transform(bm, matrix=Matrix.Diagonal((1, 0.35, 1, 1)), verts=bm.verts)
    bmesh.ops.transform(bm, matrix=Matrix.Translation((s*0.3, 0.02, 1.64)) @ Euler((0, s*math.radians(-48), 0)).to_matrix().to_4x4(), verts=bm.verts)
    add(bm, f'ear.{side}', 'head', 'skin')

# Hips: armored belt and a hanging front plate between the legs.
box('belt', 'hips', 'steel', (0.58, 0.4, 0.2), (0, 0, 0.5), taper=(1.03, 1.03))
box('tabard', 'hips', 'steel', (0.26, 0.06, 0.34), (0, -0.19, 0.33), taper=(1.25, 1), bevel=0.015)
box('tabard_back', 'hips', 'steel_dark', (0.24, 0.06, 0.26), (0, 0.19, 0.37), taper=(1.25, 1), bevel=0.015)
# Bare green midriff.
cyl('midriff', 'spine', 'skin', 0.24, 0.25, 0.28, (0, 0, 0.72), segs=10).scale = (1, 0.8, 1)
# Chest plate: broad, wider at the shoulders.
box('chest', 'chest', 'steel', (0.58, 0.44, 0.48), (0, 0, 1.08), taper=(1.1, 1.0), bevel=0.035)
box('chest_rim', 'spine', 'steel_dark', (0.56, 0.43, 0.07), (0, 0, 0.85), bevel=0.02)
box('gorget', 'chest', 'steel_dark', (0.36, 0.32, 0.1), (0, 0.01, 1.34), bevel=0.02)

# Head: green face under a helmet with an M-shaped face opening and a nose guard.
ball('face', 'head', 'skin', 0.18, (0, -0.02, 1.53), (0.95, 1.0, 1.15))
helm = ball('helmet', 'head', 'steel', 0.24, (0, 0.0, 1.6), (1.0, 1.0, 1.12), segs=14, rings=9)
cheeks = box('cheeks', 'head', 'steel', (0.44, 0.38, 0.28), (0, 0.02, 1.48), bevel=0.03)
bake_boolean(helm, cheeks, 'UNION')
hollow = ball('hollow', 'head', 'dark', 0.21, (0, 0.0, 1.58), (0.98, 1.0, 1.12), segs=14, rings=9)
bake_boolean(helm, hollow)
for s in (1, -1):  # eye holes either side of the nose guard
    bake_boolean(helm, box('eyecut', 'head', 'dark', (0.13, 0.5, 0.1), (s*0.085, -0.25, 1.59), bevel=0))
bake_boolean(helm, box('mouthcut', 'head', 'dark', (0.2, 0.5, 0.18), (0, -0.25, 1.42), bevel=0))
for s in (1, -1):  # glowing yellow eye slits
    box('eye', 'head', 'eyes', (0.09, 0.02, 0.025), (s*0.085, -0.18, 1.575), bevel=0)

# Scale midriff in mesh data, then skin every part rigidly to its bone and join.
for ob in parts:
    if ob.scale != Vector((1, 1, 1)):
        ob.data.transform(Matrix.Diagonal((*ob.scale, 1))); ob.scale = (1, 1, 1)
    ob.data.materials.clear()
    for m in MAT_ORDER: ob.data.materials.append(M[m])
    idx = MAT_ORDER.index(ob['mat'])
    for p in ob.data.polygons: p.material_index = idx
    vg = ob.vertex_groups.new(name=ob['bone'])
    vg.add(range(len(ob.data.vertices)), 1.0, 'REPLACE')
    for p in ob.data.polygons: p.use_smooth = False

bpy.ops.object.select_all(action='DESELECT')
for ob in parts: ob.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
body = bpy.context.view_layer.objects.active
body.name = body.data.name = 'Grom_Body'
body.parent = rig
mod = body.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True); bpy.context.view_layer.objects.active = body
bpy.ops.mesh.customdata_custom_splitnormals_clear() if body.data.has_custom_normals else None
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.remove_doubles(threshold=0.0005); bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.object.mode_set(mode='OBJECT')
print('VERTS', len(body.data.vertices), 'TRIS', sum(len(p.vertices) - 2 for p in body.data.polygons))

bpy.ops.wm.save_as_mainfile(filepath=out_blend)
bpy.ops.export_scene.gltf(filepath=out_glb, export_format='GLB', export_animation_mode='ACTIONS',
                          export_apply=False, export_skins=True, export_yup=True)
print('DONE')
