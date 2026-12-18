# Renders preview pictures of a built Grom .blend. Usage: python -I render_views.py IN.blend OUTDIR
import bpy, sys, math
from mathutils import Vector
blend, outdir = sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
rig = bpy.data.objects['Rig']
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48
sc.render.resolution_x, sc.render.resolution_y = 700, 900
sc.render.film_transparent = False
sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.82, 0.84, 0.88, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 3.5; sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
fill = bpy.data.objects.new('fill', bpy.data.lights.new('fill', 'SUN')); sc.collection.objects.link(fill)
fill.data.energy = 1.2; fill.rotation_euler = (math.radians(60), 0, math.radians(150))
bpy.ops.mesh.primitive_plane_add(size=8)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 60
for o in bpy.data.objects:
    if o.name == 'Rig': o.hide_render = False

def set_action(name, frame):
    act = bpy.data.actions[name]
    ad = rig.animation_data
    for t in ad.nla_tracks: t.mute = True
    ad.action = act
    if hasattr(ad, 'action_slot') and act.slots: ad.action_slot = act.slots[0]
    sc.frame_set(int(frame))

def shot(fname, yaw_deg, target=(0, 0, 1.05), dist=5.2, elev=0.9):
    a = math.radians(yaw_deg)
    cam.location = Vector((dist*math.sin(a), -dist*math.cos(a), target[2] + elev))
    d = Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{outdir}/{fname}.png'
    bpy.ops.render.render(write_still=True)

views = sys.argv[-3] if False else None
rig.data.pose_position = 'REST'; sc.frame_set(1); shot('rest_front', 0, dist=6.0)
rig.data.pose_position = 'POSE'
set_action('2H_Melee_Idle', 1)
shot('front', 0); shot('three_quarter', 35); shot('back', 180)
set_action('2H_Melee_Attack_Chop', 12)
shot('attack', 40)
print('RENDERED')
