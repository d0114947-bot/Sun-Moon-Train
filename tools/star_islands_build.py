# 星河浮島（月界）— Blender 場景建置腳本（Blender 5.x，中文介面可用）
# 參考：遊戲插畫 loc-starIslands.jpg / loc-starIslands-2.jpg 與地點設定
#   一條星河橫越黑暗，岩島在河面上無聲漂浮；島上的晶體吸收星光，再緩緩吐出；重力很輕。
# 座標：Z 朝上；玩家起點在主島（原點附近），面向 -Y（星河流去的方向）
import bpy, bmesh, math, random
from mathutils import Vector, noise
random.seed(31)
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
col = bpy.data.collections.get('StarIslands') or bpy.data.collections.new('StarIslands')
if col.name not in sc.collection.children: sc.collection.children.link(col)

def P(m): return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')   # 中文介面節點名稱不同，用型別找
def mat(name, base=(0.5,0.5,0.5), rough=0.6, emit=None, strength=0.0, alpha=1.0, metal=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True
    b = P(m); b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = strength
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
    return m
def obj(name, me):
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o

M_TOP  = mat('M_IslandTop', base=(0.05,0.09,0.08), rough=0.9)
M_ROCK = mat('M_Rock', base=(0.16,0.14,0.18), rough=0.95)
M_CRY  = mat('M_Crystal', base=(0.75,0.6,1.0), rough=0.08, emit=(0.72,0.52,1.0), strength=5.0, alpha=0.9)
M_FALL = mat('M_IslandFall', base=(0.8,0.85,1.0), rough=0.1, emit=(0.75,0.82,1.0), strength=2.5, alpha=0.45)
M_LEAF = mat('M_Canopy', base=(0.08,0.16,0.12), rough=0.8, emit=(0.3,0.45,0.6), strength=0.15)
M_BARK = mat('M_Bark', base=(0.12,0.09,0.08), rough=0.9)
M_FLOW = mat('M_Flower', base=(0.8,0.75,1.0), emit=(0.75,0.7,1.0), strength=3.0)

# ---------- 浮島：上面是長苔的平台，底下是倒錐形的碎岩 ----------
def island(name, c, r, depth=None, seed=0):
    depth = depth or r * random.uniform(1.0, 1.6)
    bm = bmesh.new(); N = 44; rings = []
    rad = [r * (0.78 + 0.32 * noise.noise(Vector((math.cos(a)*1.3+seed, math.sin(a)*1.3, seed*.7)))) for a in [i*2*math.pi/N for i in range(N)]]
    levels = [(0.0, 1.0), (-0.06, 0.97), (-0.22, 0.82), (-0.42, 0.62), (-0.62, 0.42), (-0.8, 0.24), (-0.93, 0.1)]
    for k, (zf, sf) in enumerate(levels):
        ring = []
        for i in range(N):
            a = i*2*math.pi/N; j = 1 + (0.18*random.random() if k > 1 else 0.0)
            rr = rad[i]*sf*j; z = zf*depth + (random.uniform(-.04,.04)*depth if k > 1 else 0)
            ring.append(bm.verts.new((c[0]+math.cos(a)*rr, c[1]+math.sin(a)*rr, c[2]+z)))
        rings.append(ring)
    top = bm.verts.new((c[0], c[1], c[2]+r*0.03)); tip = bm.verts.new((c[0]+random.uniform(-.1,.1)*r, c[1]+random.uniform(-.1,.1)*r, c[2]-depth))
    faces_top = []
    for i in range(N): faces_top.append(bm.faces.new((top, rings[0][i], rings[0][(i+1)%N])))
    for k in range(len(rings)-1):
        for i in range(N): bm.faces.new((rings[k][i], rings[k+1][i], rings[k+1][(i+1)%N], rings[k][(i+1)%N]))
    for i in range(N): bm.faces.new((rings[-1][i], tip, rings[-1][(i+1)%N]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces: f.material_index = 0 if f in faces_top else 1
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(M_TOP); me.materials.append(M_ROCK)
    o = obj(name, me)
    o.modifiers.new('sub', 'SUBSURF').levels = 1
    return o, rad

# ---------- 晶體：六角柱＋尖頂，一簇一簇長在島上 ----------
def crystal_mesh(name):
    bm = bmesh.new(); n = 6; h = 1.0
    bot = [bm.verts.new((math.cos(i*math.pi/3)*.22, math.sin(i*math.pi/3)*.22, 0)) for i in range(n)]
    mid = [bm.verts.new((math.cos(i*math.pi/3)*.25, math.sin(i*math.pi/3)*.25, h*.78)) for i in range(n)]
    tipv = bm.verts.new((0, 0, h))
    for i in range(n):
        bm.faces.new((bot[i], bot[(i+1)%n], mid[(i+1)%n], mid[i])); bm.faces.new((mid[i], mid[(i+1)%n], tipv))
    bm.faces.new(list(reversed(bot)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(M_CRY); return me
CRY = crystal_mesh('CrystalShape')
def cluster(c, size, k=None):
    k = k or random.randint(3, 8)
    for i in range(k):
        o = obj(f'Crystal_{len([x for x in col.objects if x.name.startswith("Crystal_")]):04d}', CRY)
        s = size * random.uniform(0.35, 1.0)
        o.location = (c[0]+random.uniform(-.5,.5)*size*.6, c[1]+random.uniform(-.5,.5)*size*.6, c[2]-0.1*s)
        o.scale = (s*random.uniform(.8,1.3), s*random.uniform(.8,1.3), s*random.uniform(2.2,4.5))
        o.rotation_euler = (random.uniform(-.5,.5), random.uniform(-.5,.5), random.random()*6.3)

# ---------- 瀑布：從島緣落向虛空 ----------
def fall(name, x, y, z, dirv, width, drop):
    bm = bmesh.new(); NX, NT = 10, 18; rows = []
    side = Vector((-dirv[1], dirv[0], 0)).normalized()
    for j in range(NT+1):
        t = j/NT; out = 6 + 30*t
        rows.append([bm.verts.new(Vector((x, y, z)) + side*((i/NX-.5)*width*(1-.3*t)) + Vector(dirv)*out + Vector((0,0,-drop*t*t))) for i in range(NX+1)])
    for j in range(NT):
        for i in range(NX): bm.faces.new((rows[j][i], rows[j][i+1], rows[j+1][i+1], rows[j+1][i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(M_FALL); obj(name, me)

# ---------- 樹：大樹（主島）與小樹 ----------
def tree(c, h):
    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=h*.07, radius2=h*.035, depth=h*.7, location=(c[0], c[1], c[2]+h*.35))
    t = bpy.context.object; t.name = 'TreeTrunk'; [cc.objects.unlink(t) for cc in t.users_collection]; col.objects.link(t); t.data.materials.append(M_BARK)
    for i in range(6):
        a = random.random()*6.3; rr = h*random.uniform(.1,.35)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=h*random.uniform(.2,.32), location=(c[0]+math.cos(a)*rr, c[1]+math.sin(a)*rr, c[2]+h*random.uniform(.68,.9)))
        l = bpy.context.object; l.name = 'TreeCanopy'; [cc.objects.unlink(l) for cc in l.users_collection]; col.objects.link(l)
        l.scale.z = .55; l.data.materials.append(M_LEAF)

# ===== 主島（列車停靠、玩家起點） =====
main, rad = island('Island_Main', (0, 0, 0), 120, 150, seed=1)
cluster((-40, -60, 0), 9, 8); cluster((55, -30, 0), 6); cluster((-75, 20, 0), 5); cluster((20, 70, 0), 4)
tree((-60, 55, 0), 70)
fall('Fall_Main_1', 70, -95, 0, (0.45,-0.9,0), 26, 420); fall('Fall_Main_2', -100, -55, 0, (-0.85,-0.5,0), 18, 360)
# 發光的小花
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.5, location=(0,0,-3000)); fl = bpy.context.object; fl.name = 'FlowerDot'
[cc.objects.unlink(fl) for cc in fl.users_collection]; col.objects.link(fl); fl.data.materials.append(M_FLOW)
for i in range(160):
    a = random.random()*6.3; rr = random.uniform(10, 105)
    o = obj('Flower', fl.data); o.location = (math.cos(a)*rr, math.sin(a)*rr, 0.6); o.scale = [random.uniform(.6,1.6)]*3

# ===== 其他浮島：大小不一、高高低低，沿著星河兩側漂浮 =====
isl = []
for i in range(34):
    for _ in range(40):
        y = -random.uniform(250, 6500); x = random.uniform(-2200, 2200) * (0.4 + abs(y)/6500)
        r = random.uniform(18, 150) * (1 + abs(y)/9000)
        z = random.uniform(-160, 380)
        if all((Vector((x,y,z))-Vector(c)).length > (r+rr)*1.6 for c, rr in isl) and abs(x - 0) + abs(y) > 300: break
    isl.append(((x,y,z), r))
    o, _ = island(f'Island_{i:02d}', (x,y,z), r, seed=i+3)
    if random.random() < 0.75: cluster((x+random.uniform(-.4,.4)*r, y+random.uniform(-.4,.4)*r, z), r*random.uniform(.06,.14))
    if random.random() < 0.35: tree((x+random.uniform(-.3,.3)*r, y+random.uniform(-.3,.3)*r, z), r*random.uniform(.35,.6))
    if random.random() < 0.55:
        a = random.random()*6.3; fall(f'Fall_{i:02d}', x+math.cos(a)*r*.85, y+math.sin(a)*r*.85, z, (math.cos(a), math.sin(a), 0), r*random.uniform(.15,.35), r*random.uniform(2.5,4))
# 碎岩（小小的漂浮石塊）
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1)
for v in bm.verts: v.co *= random.uniform(.7,1.3)
rk = bpy.data.meshes.new('PebbleShape'); bm.to_mesh(rk); bm.free(); rk.materials.append(M_ROCK)
for i in range(500):
    o = obj('Pebble', rk); o.location = (random.uniform(-2500,2500), -random.uniform(-200,6500), random.uniform(-260,420))
    o.scale = [random.uniform(1,9)]*3; o.rotation_euler = [random.random()*6.3 for _ in range(3)]

# ===== 星河：一條會發光、彎彎曲曲的河，從主島底下流向遠方（另有兩條支流） =====
def river(name, pts, width, z):
    bm = bmesh.new(); rows = []
    for k, (x, y) in enumerate(pts):
        p0 = Vector(pts[max(0,k-1)]); p1 = Vector(pts[min(len(pts)-1,k+1)]); d = (p1-p0).normalized(); s = Vector((-d.y, d.x))
        w = width*(0.75+0.5*math.sin(k*.37)); zz = z + 12*math.sin(k*.21)
        rows.append([bm.verts.new((x+s.x*w*(i/6-.5), y+s.y*w*(i/6-.5), zz)) for i in range(7)])
    uv = bm.loops.layers.uv.new()
    for k in range(len(rows)-1):
        for i in range(6):
            f = bm.faces.new((rows[k][i], rows[k][i+1], rows[k+1][i+1], rows[k+1][i]))
            for l, (a, b) in zip(f.loops, [(i,k),(i+1,k),(i+1,k+1),(i,k+1)]): l[uv].uv = (a/6, b/len(rows)*40)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return obj(name, me)
def meander(x0, y0, y1, amp, n=160, ph=0):
    return [(x0 + amp*math.sin(t*5.2+ph) + amp*.4*math.sin(t*13+ph), y0 + (y1-y0)*t) for t in [k/n for k in range(n+1)]]
m = bpy.data.materials.get('M_StarRiver') or bpy.data.materials.new('M_StarRiver'); m.use_nodes = True; nt = m.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
N = nt.nodes.new; Lk = nt.links.new
out = N('ShaderNodeOutputMaterial'); tc = N('ShaderNodeTexCoord'); sep = N('ShaderNodeSeparateXYZ')
c1 = N('ShaderNodeMath'); c1.operation = 'SUBTRACT'; c1.inputs[1].default_value = .5
c2 = N('ShaderNodeMath'); c2.operation = 'ABSOLUTE'
c3 = N('ShaderNodeMapRange'); c3.inputs['From Min'].default_value = 0; c3.inputs['From Max'].default_value = .5; c3.inputs['To Min'].default_value = 1; c3.inputs['To Max'].default_value = 0
c4 = N('ShaderNodeMath'); c4.operation = 'POWER'; c4.inputs[1].default_value = 2.2
nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9; nz.inputs['Detail'].default_value = 8
mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (6, 1, 1)
c5 = N('ShaderNodeMath'); c5.operation = 'MULTIPLY'
ramp = N('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (0.25,0.18,0.55,1); ramp.color_ramp.elements[1].color = (1.0,0.9,0.7,1)
em = N('ShaderNodeEmission'); st = N('ShaderNodeMath'); st.operation = 'MULTIPLY'; st.inputs[1].default_value = 7
tr = N('ShaderNodeBsdfTransparent'); mix = N('ShaderNodeMixShader')
Lk(tc.outputs['UV'], sep.inputs[0]); Lk(sep.outputs['X'], c1.inputs[0]); Lk(c1.outputs[0], c2.inputs[0]); Lk(c2.outputs[0], c3.inputs['Value'])
Lk(c3.outputs['Result'], c4.inputs[0]); Lk(tc.outputs['UV'], mp.inputs['Vector']); Lk(mp.outputs['Vector'], nz.inputs['Vector'])
Lk(c4.outputs[0], c5.inputs[0]); Lk(nz.outputs['Fac'], c5.inputs[1]); Lk(c5.outputs[0], ramp.inputs['Fac'])
Lk(ramp.outputs['Color'], em.inputs['Color']); Lk(c5.outputs[0], st.inputs[0]); Lk(st.outputs[0], em.inputs['Strength'])
Lk(c4.outputs[0], mix.inputs['Fac']); Lk(tr.outputs[0], mix.inputs[1]); Lk(em.outputs[0], mix.inputs[2]); Lk(mix.outputs[0], out.inputs['Surface'])
try: m.surface_render_method = 'BLENDED'
except Exception: pass
for nm, pts, w, z in [('StarRiver', meander(0, 400, -9000, 380), 170, -230),
                      ('StarRiver_Branch1', meander(-900, -1200, -8000, 300, 120, 1.7), 90, -150),
                      ('StarRiver_Branch2', meander(1100, -2500, -9000, 260, 110, 3.1), 70, -300)]:
    river(nm, pts, w, z).data.materials.append(m)
# 星河上的星塵
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.8, location=(0,0,-3000)); dust = bpy.context.object; dust.name = 'DustDot'
[cc.objects.unlink(dust) for cc in dust.users_collection]; col.objects.link(dust); dust.data.materials.append(mat('M_Dust', emit=(1.0,0.92,0.75), strength=10))
rv = bpy.data.objects['StarRiver']; rv.modifiers.new('dust', 'PARTICLE_SYSTEM'); ps = rv.particle_systems[0].settings
ps.count = 6000; ps.frame_start = ps.frame_end = 1; ps.lifetime = 10000; ps.physics_type = 'NO'; ps.emit_from = 'FACE'
ps.render_type = 'OBJECT'; ps.instance_object = dust; ps.particle_size = 1; ps.size_random = .8; ps.use_rotation_instance = False
ps.normal_factor = 0

# ===== 遠方的漩渦星系 =====
bpy.ops.mesh.primitive_plane_add(size=1, location=(2600, -14000, 3600)); g = bpy.context.object; g.name = 'Galaxy'
[cc.objects.unlink(g) for cc in g.users_collection]; col.objects.link(g); g.scale = (7000, 7000, 1)
g.rotation_euler = (math.radians(70), math.radians(-14), math.radians(8))
m = bpy.data.materials.new('M_Galaxy'); m.use_nodes = True; nt = m.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
N = nt.nodes.new; Lk = nt.links.new
out = N('ShaderNodeOutputMaterial'); tc = N('ShaderNodeTexCoord'); sep = N('ShaderNodeSeparateXYZ')
ang = N('ShaderNodeMath'); ang.operation = 'ARCTAN2'; ln = N('ShaderNodeVectorMath'); ln.operation = 'LENGTH'
lg = N('ShaderNodeMath'); lg.operation = 'LOGARITHM'; lg.inputs[1].default_value = 2.718
k1 = N('ShaderNodeMath'); k1.operation = 'MULTIPLY'; k1.inputs[1].default_value = 4.0
a2 = N('ShaderNodeMath'); a2.operation = 'MULTIPLY'; a2.inputs[1].default_value = 2.0
sm = N('ShaderNodeMath'); sm.operation = 'ADD'; sn = N('ShaderNodeMath'); sn.operation = 'SINE'
arm = N('ShaderNodeMapRange'); arm.inputs['From Min'].default_value = -1; arm.inputs['From Max'].default_value = 1
pw = N('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 3.0
fall_ = N('ShaderNodeMapRange'); fall_.inputs['From Min'].default_value = 0; fall_.inputs['From Max'].default_value = .5; fall_.inputs['To Min'].default_value = 1; fall_.inputs['To Max'].default_value = 0
fp = N('ShaderNodeMath'); fp.operation = 'POWER'; fp.inputs[1].default_value = 2.5
mul = N('ShaderNodeMath'); mul.operation = 'MULTIPLY'
core = N('ShaderNodeMath'); core.operation = 'POWER'; core.inputs[1].default_value = 14
tot = N('ShaderNodeMath'); tot.operation = 'ADD'
nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 14; nz.inputs['Detail'].default_value = 10
tm = N('ShaderNodeMath'); tm.operation = 'MULTIPLY'
ramp = N('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (0.25,0.12,0.6,1); ramp.color_ramp.elements[1].color = (1.0,0.92,0.85,1)
em = N('ShaderNodeEmission'); es = N('ShaderNodeMath'); es.operation = 'MULTIPLY'; es.inputs[1].default_value = 6
tr = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader'); add = N('ShaderNodeAddShader')
Lk(tc.outputs['UV'], sep.inputs[0])
cx = N('ShaderNodeMath'); cx.operation = 'SUBTRACT'; cx.inputs[1].default_value = .5
cy = N('ShaderNodeMath'); cy.operation = 'SUBTRACT'; cy.inputs[1].default_value = .5
Lk(sep.outputs['X'], cx.inputs[0]); Lk(sep.outputs['Y'], cy.inputs[0])
cv = N('ShaderNodeCombineXYZ'); Lk(cx.outputs[0], cv.inputs['X']); Lk(cy.outputs[0], cv.inputs['Y'])
Lk(cy.outputs[0], ang.inputs[0]); Lk(cx.outputs[0], ang.inputs[1]); Lk(cv.outputs[0], ln.inputs[0])
Lk(ln.outputs['Value'], lg.inputs[0]); Lk(lg.outputs[0], k1.inputs[0]); Lk(ang.outputs[0], a2.inputs[0])
Lk(a2.outputs[0], sm.inputs[0]); Lk(k1.outputs[0], sm.inputs[1]); Lk(sm.outputs[0], sn.inputs[0]); Lk(sn.outputs[0], arm.inputs['Value'])
Lk(arm.outputs['Result'], pw.inputs[0]); Lk(ln.outputs['Value'], fall_.inputs['Value']); Lk(fall_.outputs['Result'], fp.inputs[0])
Lk(pw.outputs[0], mul.inputs[0]); Lk(fp.outputs[0], mul.inputs[1]); Lk(fall_.outputs['Result'], core.inputs[0])
Lk(mul.outputs[0], tot.inputs[0]); Lk(core.outputs[0], tot.inputs[1])
Lk(tc.outputs['UV'], nz.inputs['Vector']); Lk(tot.outputs[0], tm.inputs[0]); Lk(nz.outputs['Fac'], tm.inputs[1])
Lk(tm.outputs[0], ramp.inputs['Fac']); Lk(ramp.outputs['Color'], em.inputs['Color']); Lk(tm.outputs[0], es.inputs[0]); Lk(es.outputs[0], em.inputs['Strength'])
Lk(tm.outputs[0], mx.inputs['Fac']); Lk(tr.outputs[0], mx.inputs[1]); Lk(em.outputs[0], mx.inputs[2]); Lk(mx.outputs[0], out.inputs['Surface'])
try: m.surface_render_method = 'BLENDED'
except Exception: pass
g.data.materials.append(m)

# ===== 天空：深紫藍的太空、星星、紫色星雲 =====
world = sc.world or bpy.data.worlds.new('World'); sc.world = world; world.use_nodes = True
nt = world.node_tree; nt.nodes.clear(); N = nt.nodes.new; Lk = nt.links.new
out = N('ShaderNodeOutputWorld'); bg = N('ShaderNodeBackground'); tc = N('ShaderNodeTexCoord')
stars = N('ShaderNodeTexVoronoi'); stars.inputs['Scale'].default_value = 300
sr = N('ShaderNodeValToRGB'); sr.color_ramp.elements[0].color = (5,5,6,1); sr.color_ramp.elements[1].position = .05; sr.color_ramp.elements[1].color = (0,0,0,1)
neb = N('ShaderNodeTexNoise'); neb.inputs['Scale'].default_value = 1.8; neb.inputs['Detail'].default_value = 9
nr = N('ShaderNodeValToRGB'); nr.color_ramp.elements[0].color = (0.003,0.002,0.012,1); nr.color_ramp.elements[1].position = .78; nr.color_ramp.elements[1].color = (0.09,0.05,0.2,1)
ad = N('ShaderNodeVectorMath'); ad.operation = 'ADD'
Lk(tc.outputs['Generated'], stars.inputs['Vector']); Lk(stars.outputs['Distance'], sr.inputs['Fac'])
Lk(tc.outputs['Generated'], neb.inputs['Vector']); Lk(neb.outputs['Fac'], nr.inputs['Fac'])
Lk(nr.outputs['Color'], ad.inputs[0]); Lk(sr.outputs['Color'], ad.inputs[1]); Lk(ad.outputs['Vector'], bg.inputs['Color'])
bg.inputs['Strength'].default_value = .6; Lk(bg.outputs['Background'], out.inputs['Surface'])

# ===== 光：冷冷的星光＋晶體的紫光 =====
bpy.ops.object.light_add(type='SUN', location=(0, 0, 500)); s = bpy.context.object; s.name = 'Starlight'
[cc.objects.unlink(s) for cc in s.users_collection]; col.objects.link(s)
s.data.color = (0.7, 0.72, 1.0); s.data.energy = 2.2; s.rotation_euler = (math.radians(55), 0, math.radians(30))
for i, (x, y) in enumerate([(-40, -60), (55, -30)]):
    bpy.ops.object.light_add(type='POINT', location=(x, y, 14)); l = bpy.context.object; l.name = f'CrystalGlow_{i}'
    [cc.objects.unlink(l) for cc in l.users_collection]; col.objects.link(l); l.data.color = (0.75, 0.55, 1.0); l.data.energy = 60000; l.data.shadow_soft_size = 6

# ===== 玩家起點、邊界、相機 =====
bpy.ops.object.empty_add(type='ARROWS', location=(0, -40, 8)); e = bpy.context.object; e.name = 'Player_Start'
[cc.objects.unlink(e) for cc in e.users_collection]; col.objects.link(e)
import json
bpy.ops.mesh.primitive_cube_add(size=1); b = bpy.context.object; b.name = 'Bounds'
[cc.objects.unlink(b) for cc in b.users_collection]; col.objects.link(b)
x0, x1, y0, y1, z0, z1 = -3200, 3200, -7000, 900, -420, 900
b.location = ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2); b.scale = (x1-x0, y1-y0, z1-z0); b.display_type = 'WIRE'; b.hide_render = True
b['game_bounds'] = json.dumps({'x': [x0,x1], 'y': [y0,y1], 'z': [z0,z1]})
bpy.ops.object.camera_add(location=(-95, 75, 42)); cam = bpy.context.object; cam.name = 'Preview_Camera'
[cc.objects.unlink(cam) for cc in cam.users_collection]; col.objects.link(cam)
cam.rotation_euler = (Vector((120, -700, -40)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 22; cam.data.clip_end = 40000
sc.camera = cam
engs = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in engs else 'BLENDER_EEVEE'
try: sc.eevee.use_raytracing = True
except Exception: pass
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
vts = [v.identifier for v in bpy.types.ColorManagedViewSettings.bl_rna.properties['view_transform'].enum_items]
sc.view_settings.view_transform = 'AgX' if 'AgX' in vts else 'Filmic'
for a in bpy.context.screen.areas:
    if a.type == 'VIEW_3D':
        sp = a.spaces[0]; sp.clip_end = 40000; sp.shading.type = 'RENDERED'; sp.region_3d.view_perspective = 'CAMERA'; sp.overlay.show_overlays = False
