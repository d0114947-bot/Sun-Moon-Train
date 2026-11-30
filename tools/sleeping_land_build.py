# 《曦月渡》沉睡之地：在 Blender 裡一鍵建好「海洋在盡頭斷裂、落入太空」的場景
# 用法：Blender → Scripting 分頁 → 開啟這個檔案 → 按 ▶ Run Script
# 會清空目前場景，請在新檔案裡執行。適用 Blender 4.x～5.x。
# 物件名稱與遊戲約定：Ocean / Cliff / Waterfall / Spray / Planet_Big / Moon_Small_1 / Moon_Small_2 /
#                     Sun_Light / Moon_Light / Rift / Player_Start
import bpy, math, random
from mathutils import Vector

random.seed(7)
MOON_SIDE = False          # True＝月界版本（冷藍紫月光、海面下的發光紋路）
EXPORT_GLB = ''            # 例如 r'C:\Users\WU\Desktop\sleeping_land.glb'；留空就不匯出

# ---------- 清空 ----------
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
for c in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras):
    for x in list(c): c.remove(x)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'
col = bpy.data.collections.new('SleepingLand'); sc.collection.children.link(col)
def link(o):
    for c in o.users_collection: c.objects.unlink(o)
    col.objects.link(o); return o

def mat(name, base=(0,0,0,1), emit=None, strength=0.0, rough=0.5, metal=0.0, alpha=1.0, trans=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')  # 中文介面節點名稱不同，用型別找
    b.inputs['Base Color'].default_value = base
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        k = 'Emission Color' if 'Emission Color' in b.inputs else 'Emission'
        b.inputs[k].default_value = emit
        b.inputs['Emission Strength'].default_value = strength
    if 'Transmission Weight' in b.inputs: b.inputs['Transmission Weight'].default_value = trans
    elif 'Transmission' in b.inputs: b.inputs['Transmission'].default_value = trans
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        try: m.surface_render_method = 'BLENDED'
        except Exception:
            try: m.blend_method = 'BLEND'
            except Exception: pass
    return m

# ---------- 尺度：Z 是上；玩家面向 -Y；世界盡頭在 Y = -1000 ----------
EDGE_Y = -1000.0
W, D = 2000.0, 1200.0          # 海面寬、深（從 Y=+200 到 Y=-1000）

# ---------- 海面 ----------
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, (200+EDGE_Y)/2, 0))
ocean = link(bpy.context.object); ocean.name = 'Ocean'
ocean.scale = (W, D, 1); bpy.ops.object.transform_apply(scale=True)
bpy.ops.object.modifier_add(type='SUBSURF'); ocean.modifiers[-1].subdivision_type='SIMPLE'; ocean.modifiers[-1].levels=6; ocean.modifiers[-1].render_levels=6
dsp_tex = bpy.data.textures.new('OceanWaves', 'CLOUDS'); dsp_tex.noise_scale = 18
bpy.ops.object.modifier_add(type='DISPLACE'); dm = ocean.modifiers[-1]; dm.texture = dsp_tex; dm.strength = 1.2; dm.mid_level = .5
ocean.data.materials.append(mat('M_Ocean', base=(0.01,0.04,0.12,1), rough=0.08, metal=0.2,
    emit=((0.05,0.75,0.9,1) if MOON_SIDE else (0.02,0.05,0.12,1)), strength=(0.6 if MOON_SIDE else 0.05)))

# ---------- 斷崖：沿世界盡頭往下 300m，越往下越碎 ----------
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, EDGE_Y-15, -150))
cliff = link(bpy.context.object); cliff.name = 'Cliff'
cliff.scale = (W, 30, 300); bpy.ops.object.transform_apply(scale=True)
bpy.ops.object.modifier_add(type='SUBSURF'); cliff.modifiers[-1].subdivision_type='SIMPLE'; cliff.modifiers[-1].levels=5
rock = bpy.data.textures.new('CliffRock', 'VORONOI'); rock.noise_scale = 25
bpy.ops.object.modifier_add(type='DISPLACE'); cliff.modifiers[-1].texture = rock; cliff.modifiers[-1].strength = 12
cliff.data.materials.append(mat('M_Cliff', base=(0.18,0.12,0.07,1), rough=0.85))
# 底下碎裂、漂進太空的岩塊
for i in range(90):
    x = random.uniform(-W/2, W/2); z = random.uniform(-320, -900); y = EDGE_Y - random.uniform(0, 80) - (abs(z)-300)*0.15
    s = random.uniform(3, 22) * (1 - (abs(z)-300)/800)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=max(1.5,s), location=(x,y,z))
    r = link(bpy.context.object); r.name = f'Debris_{i:02d}'
    r.rotation_euler = (random.random()*6, random.random()*6, random.random()*6)
    r.data.materials.append(bpy.data.materials['M_Cliff'])

# ---------- 瀑布：一整排往下彎的水簾（自發光＋半透明），底部散成光點 ----------
fall_col = (0.55,0.75,1.0,1) if MOON_SIDE else (1.0,0.82,0.45,1)
m_fall = mat('M_Waterfall', base=(0.7,0.85,1,1), emit=fall_col, strength=1.6, rough=0.05, alpha=0.55)
segs = 24
for i in range(segs):
    x0 = -W/2 + (i+0.5)*W/segs
    curve = bpy.data.curves.new(f'FallCurve_{i}', 'CURVE'); curve.dimensions='3D'
    sp = curve.splines.new('BEZIER'); sp.bezier_points.add(2)
    pts = [(x0, EDGE_Y+2, 0.5), (x0, EDGE_Y-12, -40), (x0, EDGE_Y-40, -420)]
    for bp,p in zip(sp.bezier_points, pts): bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    curve.extrude = W/segs*0.55; curve.bevel_depth = 0
    o = bpy.data.objects.new('Waterfall' if i==0 else f'Waterfall_{i:02d}', curve); col.objects.link(o)
    o.data.materials.append(m_fall)
# 合成一個物件（方便遊戲裡開關）
bpy.ops.object.select_all(action='DESELECT')
falls = [o for o in col.objects if o.name.startswith('Waterfall')]
for o in falls: o.select_set(True)
bpy.context.view_layer.objects.active = falls[0]
bpy.ops.object.convert(target='MESH'); bpy.ops.object.join()
bpy.context.object.name = 'Waterfall'

# 落下時散成的光點（粒子：小球）
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, EDGE_Y-30, -300))
emitter = link(bpy.context.object); emitter.name = 'Spray'; emitter.scale = (W, 60, 1)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.6, location=(0,0,-2000))
dot = link(bpy.context.object); dot.name = 'SprayDot'
dot.data.materials.append(mat('M_Spray', emit=fall_col, strength=8))
emitter.modifiers.new('ps', 'PARTICLE_SYSTEM'); ps = emitter.particle_systems[0].settings
ps.count = 4000; ps.frame_start = 1; ps.frame_end = 250; ps.lifetime = 200
ps.normal_factor = 0; ps.object_align_factor[2] = -6; ps.effector_weights.gravity = 0.05
ps.render_type = 'OBJECT'; ps.instance_object = dot; ps.particle_size = 1; ps.size_random = .7
emitter.show_instancer_for_render = False

# ---------- 太空：星空、銀河、星雲（World 節點） ----------
world = sc.world or bpy.data.worlds.new('World'); sc.world = world; world.use_nodes = True
nt = world.node_tree; nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground')
tc = nt.nodes.new('ShaderNodeTexCoord')
stars = nt.nodes.new('ShaderNodeTexVoronoi'); stars.inputs['Scale'].default_value = 600
sramp = nt.nodes.new('ShaderNodeValToRGB'); sramp.color_ramp.elements[0].position = 0.0; sramp.color_ramp.elements[0].color=(1,1,1,1)
sramp.color_ramp.elements[1].position = 0.035; sramp.color_ramp.elements[1].color=(0,0,0,1)
neb = nt.nodes.new('ShaderNodeTexNoise'); neb.inputs['Scale'].default_value = 1.6; neb.inputs['Detail'].default_value = 8
nramp = nt.nodes.new('ShaderNodeValToRGB')
nramp.color_ramp.elements[0].color = (0.005,0.008,0.03,1)
nramp.color_ramp.elements[1].color = ((0.12,0.05,0.25,1) if MOON_SIDE else (0.05,0.10,0.30,1))
add = nt.nodes.new('ShaderNodeVectorMath'); add.operation = 'ADD'
L = nt.links.new
L(tc.outputs['Generated'], stars.inputs['Vector']); L(stars.outputs['Distance'], sramp.inputs['Fac'])
L(tc.outputs['Generated'], neb.inputs['Vector']); L(neb.outputs['Fac'], nramp.inputs['Fac'])
L(nramp.outputs['Color'], add.inputs[0]); L(sramp.outputs['Color'], add.inputs[1])
L(add.outputs['Vector'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.0
L(bg.outputs['Background'], out.inputs['Surface'])

# ---------- 行星與衛星 ----------
def sphere(name, r, loc, base, emit=None, strength=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=r, location=loc)
    o = link(bpy.context.object); o.name = name; bpy.ops.object.shade_smooth()
    o.data.materials.append(mat('M_'+name, base=base, emit=emit, strength=strength, rough=.6)); return o
sphere('Planet_Big', 420, (1300, -3200, 380), (0.08,0.25,0.6,1), emit=(0.1,0.3,0.8,1), strength=(0.8 if MOON_SIDE else 0.3))
sphere('Moon_Small_1', 60, (-900, -2600, 700), (0.5,0.45,0.38,1))
sphere('Moon_Small_2', 30, (1500, -1500, -250), (0.45,0.42,0.40,1))

# ---------- 燈光：日界金色日出／月界冷月光 ----------
bpy.ops.object.light_add(type='SUN', location=(-800, -1600, 120))
sun = link(bpy.context.object); sun.name = 'Sun_Light'
sun.data.color = (1.0, 0.72, 0.38); sun.data.energy = 4.0
sun.rotation_euler = (math.radians(86), 0, math.radians(-150))
bpy.ops.object.light_add(type='SUN', location=(600, -800, 600))
moon = link(bpy.context.object); moon.name = 'Moon_Light'
moon.data.color = (0.55, 0.6, 1.0); moon.data.energy = 1.2
moon.rotation_euler = (math.radians(50), 0, math.radians(160))
sun.hide_render = sun.hide_viewport = MOON_SIDE
moon.data.energy = 2.2 if MOON_SIDE else 0.5
# 日出的光帶：地平線左側一顆發光的太陽
if not MOON_SIDE:
    sphere('Sun_Disc', 80, (-1400, -3400, 60), (1,0.8,0.5,1), emit=(1,0.75,0.4,1), strength=30)

# ---------- 通往晨曦森林的裂縫 ----------
bpy.ops.mesh.primitive_plane_add(size=1, location=(380, -760, 60))
rift = link(bpy.context.object); rift.name = 'Rift'
rift.scale = (14, 1, 120); rift.rotation_euler = (math.radians(90), 0, math.radians(-12))
rift.data.materials.append(mat('M_Rift', emit=(1.0,0.78,0.42,1), strength=12, alpha=0.9))

# ---------- 海面上稀疏的沉睡光點 ----------
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -400, 6))
motes = link(bpy.context.object); motes.name = 'Motes'; motes.scale = (W*.8, 900, 1)
motes.modifiers.new('ps', 'PARTICLE_SYSTEM'); pm = motes.particle_systems[0].settings
pm.count = 600; pm.frame_start = pm.frame_end = 1; pm.lifetime = 10000; pm.physics_type = 'NO'
pm.render_type = 'OBJECT'; pm.instance_object = dot; pm.particle_size = .35; pm.size_random = .8
motes.show_instancer_for_render = False

# ---------- 玩家起點與預覽相機 ----------
bpy.ops.object.empty_add(type='ARROWS', location=(0, -400, 10))
st = link(bpy.context.object); st.name = 'Player_Start'; st.rotation_euler = (0, 0, 0)
bpy.ops.object.camera_add(location=(0, -380, 14), rotation=(math.radians(86), 0, 0))
cam = link(bpy.context.object); cam.name = 'Preview_Camera'; cam.data.lens = 22; cam.data.clip_end = 20000
sc.camera = cam

# ---------- 算繪設定 ----------
sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
try: sc.eevee.use_bloom = True
except Exception: pass
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.view_settings.view_transform = 'Filmic' if 'Filmic' in [v.identifier for v in bpy.types.ColorManagedViewSettings.bl_rna.properties['view_transform'].enum_items] else 'AgX'
for a in bpy.context.screen.areas:
    if a.type == 'VIEW_3D':
        a.spaces[0].clip_end = 20000; a.spaces[0].shading.type = 'MATERIAL'

if EXPORT_GLB:
    bpy.ops.export_scene.gltf(filepath=EXPORT_GLB, export_format='GLB', export_apply=True, use_selection=False)
print('沉睡之地 建好了', 'MOON_SIDE=', MOON_SIDE)
