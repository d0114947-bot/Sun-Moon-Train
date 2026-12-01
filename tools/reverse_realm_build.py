# 逆生之境（月界）— Blender 場景建置腳本（Blender 5.x，中文介面可用）
# 參考：遊戲插畫 loc-reverseRealm.jpg 與地點設定
#   重力朝上、河水流回源頭的世界。花會凋謝成花苞、花苞再縮回種子。
#   星光裡有一片倒著生長的森林——樹根朝著天空，葉子往地底下長。雨滴從地面升起。
# 座標：Z 朝上；玩家起點在最前面的階地，面向 -Y（階地一層層往遠方升高）
import bpy, bmesh, math, random
from mathutils import Vector, noise
random.seed(17)
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
col = bpy.data.collections.get('ReverseRealm') or bpy.data.collections.new('ReverseRealm')
if col.name not in sc.collection.children: sc.collection.children.link(col)
def P(m): return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
def mat(name, base=(.5,.5,.5), rough=.6, emit=None, strength=0., alpha=1., trans=0., metal=0.):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; b = P(m)
    b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = strength
    if trans: b.inputs['Transmission Weight'].default_value = trans
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
    return m
def obj(name, me):
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o
def relink(o):
    for c in o.users_collection: c.objects.unlink(o)
    col.objects.link(o); return o

# ---------- 地形：一層層的階地，往遠方升高；中間一條河道 ----------
STEP = 34.0
def meander(y): return 120*math.sin(y*.0021) + 50*math.sin(y*.0063+1.3)
def base(x, y):
    d = 420 - y
    side = (abs(x - meander(y)) / 620) ** 2 * 150
    return max(0., d*.2) + side + noise.noise(Vector((x*.004, y*.004, 1.7)))*22
def height(x, y):
    q = base(x, y) / STEP; k = math.floor(q); f = q - k
    s = 0 if f < .86 else (f-.86)/.14; s = s*s*(3-2*s)
    h = (k + s) * STEP + noise.noise(Vector((x*.03, y*.03, 4.1)))*1.6
    if abs(x - meander(y)) < 26: h -= 3.5 * (1 - (abs(x - meander(y))/26)**2)   # 河道
    return h
NX, NY, X0, X1, Y0, Y1 = 220, 220, -1200, 1200, -2200, 560
bm = bmesh.new(); grid = []
for j in range(NY+1):
    y = Y0 + (Y1-Y0)*j/NY; row = []
    for i in range(NX+1):
        x = X0 + (X1-X0)*i/NX; row.append(bm.verts.new((x, y, height(x, y))))
    grid.append(row)
for j in range(NY):
    for i in range(NX): bm.faces.new((grid[j][i], grid[j][i+1], grid[j+1][i+1], grid[j+1][i]))
me = bpy.data.meshes.new('Terraces'); bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
terr = obj('Terraces', me)
# 地形材質：平台長苔草、斷崖是岩壁（依坡度混合）
m = bpy.data.materials.new('M_Terrain'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
out = N('ShaderNodeOutputMaterial'); geo = N('ShaderNodeNewGeometry'); sep = N('ShaderNodeSeparateXYZ')
rp = N('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position = .62; rp.color_ramp.elements[1].position = .82
tc = N('ShaderNodeTexCoord'); nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .06; nz.inputs['Detail'].default_value = 8
nz2 = N('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = .9; nz2.inputs['Detail'].default_value = 10
g1 = N('ShaderNodeValToRGB'); g1.color_ramp.elements[0].color = (.05,.16,.05,1); g1.color_ramp.elements[1].color = (.2,.36,.1,1)
r1 = N('ShaderNodeValToRGB'); r1.color_ramp.elements[0].color = (.12,.1,.09,1); r1.color_ramp.elements[1].color = (.34,.31,.3,1)
grass = N('ShaderNodeBsdfPrincipled'); grass.inputs['Roughness'].default_value = .85
rock = N('ShaderNodeBsdfPrincipled'); rock.inputs['Roughness'].default_value = .9
bump = N('ShaderNodeBump'); bump.inputs['Strength'].default_value = .5
mix = N('ShaderNodeMixShader')
L(geo.outputs['Normal'], sep.inputs[0]); L(sep.outputs['Z'], rp.inputs['Fac'])
L(tc.outputs['Object'], nz.inputs['Vector']); L(tc.outputs['Object'], nz2.inputs['Vector'])
L(nz.outputs['Fac'], g1.inputs['Fac']); L(nz2.outputs['Fac'], r1.inputs['Fac'])
L(g1.outputs['Color'], grass.inputs['Base Color']); L(r1.outputs['Color'], rock.inputs['Base Color'])
L(nz2.outputs['Fac'], bump.inputs['Height']); L(bump.outputs['Normal'], grass.inputs['Normal']); L(bump.outputs['Normal'], rock.inputs['Normal'])
L(rp.outputs['Color'], mix.inputs['Fac']); L(rock.outputs[0], mix.inputs[1]); L(grass.outputs[0], mix.inputs[2]); L(mix.outputs[0], out.inputs['Surface'])
terr.data.materials.append(m)

# ---------- 水：每層階地上的水潭，和「往上流」的瀑布 ----------
M_POOL = mat('M_Pool', base=(.05,.45,.5), rough=.03, emit=(.1,.55,.6), strength=.4, alpha=.82)
def fallmat():
    m = bpy.data.materials.new('M_RisingFall'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    out = N('ShaderNodeOutputMaterial'); tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (14,1.2,1)
    # 紋路往上走：Mapping 的位置隨影格變（播放時看得到水往上流）
    d = mp.inputs['Location'].driver_add('default_value', 1).driver; d.expression = '-frame*0.012'
    nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 4; nz.inputs['Detail'].default_value = 6
    rp = N('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position = .38; rp.color_ramp.elements[0].color = (0,0,0,1); rp.color_ramp.elements[1].position = .72
    ad = N('ShaderNodeMath'); ad.operation = 'ADD'; ad.inputs[1].default_value = .25
    em = N('ShaderNodeEmission'); em.inputs['Color'].default_value = (.75,.95,1,1)
    es = N('ShaderNodeMath'); es.operation = 'MULTIPLY'; es.inputs[1].default_value = 2.2
    tr = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader')
    L(tc.outputs['UV'], mp.inputs['Vector']); L(mp.outputs['Vector'], nz.inputs['Vector']); L(nz.outputs['Fac'], rp.inputs['Fac'])
    L(rp.outputs['Color'], ad.inputs[0]); L(ad.outputs[0], es.inputs[0]); L(es.outputs[0], em.inputs['Strength'])
    L(ad.outputs[0], mx.inputs['Fac']); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs['Surface'])
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    return m
M_FALL = fallmat()
def sheet(name, pts_bottom, pts_top, m):
    """兩條等長的點列之間鋪一片面（下緣→上緣），UV 的 v 由下往上"""
    bm = bmesh.new(); n = len(pts_bottom); vb = [bm.verts.new(p) for p in pts_bottom]; vt = [bm.verts.new(p) for p in pts_top]
    uv = bm.loops.layers.uv.new()
    for i in range(n-1):
        f = bm.faces.new((vb[i], vb[i+1], vt[i+1], vt[i]))
        for l, (a, b) in zip(f.loops, [(i,0),(i+1,0),(i+1,1),(i,1)]): l[uv].uv = (a/(n-1), b)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = obj(name, me); o.data.materials.append(m); return o
# 沿河道找每層階地的範圍與斷崖位置
ys = [Y1 - k*2.0 for k in range(int((Y1-Y0)/2))]
lev = [math.floor(base(meander(y), y)/STEP) for y in ys]
segs = []; cur = [ys[0], ys[0], lev[0]]
for y, k in zip(ys, lev):
    if k != cur[2]: segs.append(cur); cur = [y, y, k]
    cur[1] = y
segs.append(cur)
for n, (ya, yb, k) in enumerate(segs):
    wl = k*STEP - 1.6
    pb = [(meander(y)-30, y, wl) for y in (ya, yb)]; pt = [(meander(y)+30, y, wl) for y in (ya, yb)]
    bm = bmesh.new(); v = [bm.verts.new(p) for p in (pb[0], pt[0], pt[1], pb[1])]; bm.faces.new(v)
    me = bpy.data.meshes.new('Pool_%02d' % n); bm.to_mesh(me); bm.free(); obj('Pool_%02d' % n, me).data.materials.append(M_POOL)
    if n < len(segs)-1:   # 這層的盡頭是斷崖：水沿著斷崖「往上」流到上一層
        yc = yb; x = meander(yc); w = 34; top = (k+1)*STEP - 1.6
        sheet('RisingFall_%02d' % n, [(x-w/2+w*i/8, yc-1, wl) for i in range(9)], [(x-w/2+w*i/8, yc-9, top+.5) for i in range(9)], M_FALL)
# 最上層的水，直接升上天空、流回倒懸森林（源頭）
top_y = segs[-1][1]; top_l = segs[-1][2]*STEP

# ---------- 倒懸的森林：島是倒過來的，樹根朝天、樹冠往下長 ----------
M_ROCK = mat('M_Rock', base=(.3,.27,.25), rough=.92)
M_SOIL = mat('M_Soil', base=(.1,.18,.07), rough=.9)
M_BARK = mat('M_Bark', base=(.2,.15,.11), rough=.85)
M_LEAF = mat('M_Leaf', base=(.08,.26,.1), rough=.7, emit=(.1,.35,.2), strength=.08)
M_ROOT = mat('M_Root', base=(.25,.2,.15), rough=.85)
def inv_island(name, c, r, depth):
    bm = bmesh.new(); N = 40; rings = []
    levels = [(0,1),(.08,.95),(.25,.8),(.45,.6),(.65,.4),(.82,.22),(.95,.08)]
    for k, (zf, sf) in enumerate(levels):
        rings.append([bm.verts.new((c[0]+math.cos(a)*r*sf*(1+(.16*random.random() if k>1 else 0)), c[1]+math.sin(a)*r*sf*(1+(.16*random.random() if k>1 else 0)), c[2]+zf*depth)) for a in [i*2*math.pi/N for i in range(N)]])
    bot = bm.verts.new((c[0], c[1], c[2]-r*.03)); tip = bm.verts.new((c[0], c[1], c[2]+depth))
    soil = [bm.faces.new((bot, rings[0][(i+1)%N], rings[0][i])) for i in range(N)]
    for k in range(len(rings)-1):
        for i in range(N): bm.faces.new((rings[k][i], rings[k][(i+1)%N], rings[k+1][(i+1)%N], rings[k+1][i]))
    for i in range(N): bm.faces.new((rings[-1][i], rings[-1][(i+1)%N], tip))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces: f.material_index = 0 if f in soil else 1
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(M_SOIL); me.materials.append(M_ROCK)
    o = obj(name, me); o.modifiers.new('sub', 'SUBSURF').levels = 2; return o
def hanging_tree(x, y, z, h):
    """倒著長的樹：樹幹從島底往下，樹冠在最下面"""
    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=h*.04, radius2=h*.09, depth=h*.6, location=(x, y, z-h*.3))
    t = relink(bpy.context.object); t.name = 'InvTrunk'; t.data.materials.append(M_BARK)
    for i in range(7):
        a = random.random()*6.3; rr = h*random.uniform(.08,.32)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=h*random.uniform(.16,.27), location=(x+math.cos(a)*rr, y+math.sin(a)*rr, z-h*random.uniform(.62,.86)))
        l = relink(bpy.context.object); l.name = 'InvCanopy'; l.scale.z = .6; l.data.materials.append(M_LEAF)
def roots_up(x, y, z, h, n=6):
    """樹根朝著天空：從島頂伸出去的根"""
    for i in range(n):
        cu = bpy.data.curves.new('Root', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = h*.012*random.uniform(.6,1.4); cu.bevel_resolution = 2
        sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2); a = random.random()*6.3; L_ = h*random.uniform(.4,.9)
        pts = [(x, y, z), (x+math.cos(a)*L_*.25, y+math.sin(a)*L_*.25, z+L_*.5), (x+math.cos(a)*L_*.5+random.uniform(-5,5), y+math.sin(a)*L_*.5, z+L_)]
        for b, p in zip(sp.bezier_points, pts): b.co = p; b.handle_left_type = b.handle_right_type = 'AUTO'
        o = obj('RootUp', cu); o.data.materials.append(M_ROOT)
INV = []
for i in range(9):
    for _ in range(50):
        x = random.uniform(-900, 900); y = random.uniform(-2000, -300); z = random.uniform(260, 620); r = random.uniform(50, 140)
        if all((Vector((x,y,z))-Vector(c)).length > (r+rr)*1.5 for c, rr in INV): break
    INV.append(((x,y,z), r))
    d = r*random.uniform(1.0, 1.5); inv_island('InvIsland_%d' % i, (x, y, z), r, d)
    for j in range(random.randint(3, 6)):
        a = random.random()*6.3; rr = r*random.uniform(0, .6); hanging_tree(x+math.cos(a)*rr, y+math.sin(a)*rr, z, r*random.uniform(.5, .9))
    roots_up(x, y, z+d*.7, r, random.randint(5, 9))
# 河水流回源頭：從最上層的水潭、和幾個水潭，升上天空流進倒懸森林
for n, ((x, y, z), r) in enumerate(INV[:5]):
    sx, sy = meander(top_y + 30), top_y + 30; sz = top_l - 1.6
    pts_b = []; pts_t = []
    for k in range(25):
        t = k/24; px = sx + (x-sx)*t*t; py = sy + (y-sy)*t; pz = sz + (z-sz)*t
        pts_b.append((px-5, py, pz)); pts_t.append((px+5, py, pz))
    bm = bmesh.new(); vb = [bm.verts.new(p) for p in pts_b]; vt = [bm.verts.new(p) for p in pts_t]; uv = bm.loops.layers.uv.new()
    for i in range(24):
        f = bm.faces.new((vb[i], vt[i], vt[i+1], vb[i+1]))
        for l, (a, b) in zip(f.loops, [(0,i),(1,i),(1,i+1),(0,i+1)]): l[uv].uv = (a, b/24)
    me = bpy.data.meshes.new('RisingStream_%d' % n); bm.to_mesh(me); bm.free(); obj('RisingStream_%d' % n, me).data.materials.append(M_FALL)

# ---------- 階地上的大樹（照插畫：粗壯、根垂下） ----------
for i in range(10):
    x = random.uniform(-900, 900); y = random.uniform(-1500, 200)
    if abs(x - meander(y)) < 120: x += 260
    z = height(x, y); h = random.uniform(70, 140)
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=h*.09, radius2=h*.05, depth=h*.75, location=(x, y, z+h*.37)); t = relink(bpy.context.object); t.name = 'Trunk'; t.data.materials.append(M_BARK)
    for k in range(8):
        a = random.random()*6.3; rr = h*random.uniform(.1,.42)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=h*random.uniform(.18,.3), location=(x+math.cos(a)*rr, y+math.sin(a)*rr, z+h*random.uniform(.75,1.0)))
        l = relink(bpy.context.object); l.name = 'Canopy'; l.scale.z = .55; l.data.materials.append(M_LEAF)

# ---------- 半透明的大百合：有的盛開、有的正在倒著合回花苞 ----------
M_PETAL = mat('M_Petal', base=(.95,.95,1), rough=.25, emit=(1,.92,.75), strength=.9, alpha=.75, trans=.4)
M_CORE = mat('M_LilyCore', base=(1,.85,.5), emit=(1,.8,.45), strength=4)
def lily(x, y, z, s, openness):
    bm = bmesh.new()
    for p in range(6):
        a = p*math.pi/3 + random.uniform(-.1,.1); ca, sa = math.cos(a), math.sin(a); rows = []
        for k in range(7):
            t = k/6; w = math.sin(t*math.pi)*.42*s; L_ = 1.6*s*t
            tilt = .25 + openness*1.1                      # 開得越大，花瓣越往外倒
            rr = L_*math.sin(tilt*(.4+.6*t)); hz = L_*math.cos(tilt*(.4+.6*t))*.9
            cx, cy = ca*rr, sa*rr
            rows.append([bm.verts.new((x+cx-sa*w*(i-1), y+cy+ca*w*(i-1), z+hz+.1*s)) for i in range(3)])
        for k in range(6):
            for i in range(2): bm.faces.new((rows[k][i], rows[k][i+1], rows[k+1][i+1], rows[k+1][i]))
    me = bpy.data.meshes.new('Lily'); bm.to_mesh(me); bm.free()
    for p_ in me.polygons: p_.use_smooth = True
    o = obj('Lily', me); o.data.materials.append(M_PETAL); o.modifiers.new('sub', 'SUBSURF').levels = 1
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=.22*s, location=(x, y, z+.35*s)); c = relink(bpy.context.object); c.name = 'LilyCore'; c.data.materials.append(M_CORE)
for i in range(46):
    x = random.uniform(-260, 260); y = random.uniform(150, 500)
    if i > 30: x = random.uniform(-900, 900); y = random.uniform(-1200, 100)
    z = height(x, y); s = random.uniform(2.5, 6.5) * (2.2 if random.random() < .12 else 1)
    lily(x, y, z, s, random.choice([1.0, 1.0, .7, .35, .1]))

# ---------- 從地面升起的雨、往上飄的花瓣、霧 ----------
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=.18, location=(0,0,-3000)); drop = relink(bpy.context.object); drop.name = 'RainDrop'
drop.data.materials.append(mat('M_Drop', base=(.8,.95,1), emit=(.7,.95,1), strength=3, alpha=.8))
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -700, 30)); em = relink(bpy.context.object); em.name = 'RisingRain'; em.scale = (2000, 2400, 1)
em.modifiers.new('rain', 'PARTICLE_SYSTEM'); ps = em.particle_systems[0].settings
ps.count = 20000; ps.frame_start = -200; ps.frame_end = 250; ps.lifetime = 160; ps.normal_factor = 0
ps.effector_weights.gravity = -0.25                       # 重力朝上：雨往上升
ps.render_type = 'OBJECT'; ps.instance_object = drop; ps.particle_size = 1; ps.size_random = .6
em.show_instancer_for_render = False; em.show_instancer_for_viewport = False
# 霧：世界裡一層很淡的體積霧
# ---------- 天空：清晨的光從上方灑下，天頂帶一點月界的淡紫 ----------
world = sc.world or bpy.data.worlds.new('World'); sc.world = world; world.use_nodes = True
nt = world.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
out = N('ShaderNodeOutputWorld'); bg = N('ShaderNodeBackground'); tc = N('ShaderNodeTexCoord'); nr = N('ShaderNodeVectorMath'); nr.operation = 'NORMALIZE'; sp = N('ShaderNodeSeparateXYZ')
mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; mr.inputs['From Max'].default_value = 1
rp = N('ShaderNodeValToRGB'); e = rp.color_ramp.elements
e[0].position = 0; e[0].color = (.55,.75,.72,1); e[1].position = 1; e[1].color = (.32,.3,.55,1)
for pos, c in [(.5,(.95,.95,.85,1)), (.62,(.6,.82,.88,1)), (.8,(.42,.55,.75,1))]: x = e.new(pos); x.color = c
L(tc.outputs['Generated'], nr.inputs[0]); L(nr.outputs[0], sp.inputs[0]); L(sp.outputs['Z'], mr.inputs['Value']); L(mr.outputs['Result'], rp.inputs['Fac'])
L(rp.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.2; L(bg.outputs['Background'], out.inputs['Surface'])
vol = N('ShaderNodeVolumePrincipled'); vol.inputs['Density'].default_value = .0012; vol.inputs['Color'].default_value = (.85,.95,.95,1)
L(vol.outputs[0], out.inputs['Volume'])
bpy.ops.object.light_add(type='SUN', location=(0, 0, 900)); s = relink(bpy.context.object); s.name = 'Sunlight'
s.data.color = (1, .9, .72); s.data.energy = 4.5; s.data.angle = math.radians(3); s.rotation_euler = (math.radians(30), 0, math.radians(200))

# ---------- 玩家起點、列車、邊界、相機 ----------
z0 = height(0, 420)
bpy.ops.object.empty_add(type='ARROWS', location=(0, 420, z0+8)); relink(bpy.context.object).name = 'Player_Start'
bpy.ops.object.empty_add(type='SINGLE_ARROW', location=(-200, 470, height(-200, 470)+4)); tr_ = relink(bpy.context.object); tr_.name = 'Train_Stop'; tr_.rotation_euler = (0, math.radians(90), 0)
import json
bpy.ops.mesh.primitive_cube_add(size=1); b = relink(bpy.context.object); b.name = 'Bounds'
x0, x1, y0, y1, zb, zt = -1150, 1150, -2150, 540, -5, 720
b.location = ((x0+x1)/2, (y0+y1)/2, (zb+zt)/2); b.scale = (x1-x0, y1-y0, zt-zb); b.display_type = 'WIRE'; b.hide_render = True
bm = bmesh.new(); bm.from_mesh(b.data); bmesh.ops.delete(bm, geom=list(bm.faces), context='FACES_ONLY'); bm.to_mesh(b.data); bm.free()
b['game_bounds'] = json.dumps({'x': [x0,x1], 'y': [y0,y1], 'z': [zb,zt]})
bpy.ops.object.camera_add(location=(30, 470, z0+14)); cam = relink(bpy.context.object); cam.name = 'Preview_Camera'
cam.rotation_euler = (Vector((0, -600, z0+160)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 20; cam.data.clip_end = 20000
sc.camera = cam
engs = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in engs else 'BLENDER_EEVEE'
try: sc.eevee.use_raytracing = True
except Exception: pass
sc.frame_end = 600
vts = [v.identifier for v in bpy.types.ColorManagedViewSettings.bl_rna.properties['view_transform'].enum_items]
sc.view_settings.view_transform = 'AgX' if 'AgX' in vts else 'Filmic'
for a in bpy.context.screen.areas:
    if a.type == 'VIEW_3D':
        sp_ = a.spaces[0]; sp_.clip_end = 20000; sp_.shading.type = 'RENDERED'; sp_.region_3d.view_perspective = 'CAMERA'; sp_.overlay.show_overlays = False
