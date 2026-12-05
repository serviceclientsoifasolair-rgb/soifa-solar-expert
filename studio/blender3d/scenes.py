# -*- coding: utf-8 -*-
"""SoifaSolaïR — rendu 3D réaliste avec Blender (module bpy, Cycles CPU + débruiteur OpenImageDenoise).
Objets procéduraux sans marque (aucun fournisseur) : armoire batterie lithium, panneau solaire, sol studio.
Usage : python3 scenes.py hero OUT_DIR [--frames 1-90] [--samples 48] [--res 1080x1920]"""
import bpy, math, sys, os, time, argparse
from mathutils import Vector
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.render.film_transparent = False; sc.view_settings.exposure = 0.0; return sc
def mat(name, base=(0.8, 0.8, 0.8), metal=0.0, rough=0.4, coat=0.0, emis=None, estr=0.0, transm=0.0, ior=1.45):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Transmission Weight'].default_value = transm; b.inputs['IOR'].default_value = ior
    if emis: b.inputs['Emission Color'].default_value = (*emis, 1); b.inputs['Emission Strength'].default_value = estr
    return m
def box(name, size, loc, m, bevel=0.01, seg=4):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.name = name; o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    if bevel: bv = o.modifiers.new('bev', 'BEVEL'); bv.width = bevel; bv.segments = seg; bv.limit_method = 'ANGLE'
    o.data.materials.append(m); bpy.ops.object.shade_auto_smooth() if hasattr(bpy.ops.object, 'shade_auto_smooth') else None
    return o
def ecran_texture(path='/tmp/soifa_ecran.png', pct=87):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (440, 180), (4, 10, 14)); d = ImageDraw.Draw(im); f = ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Light.otf', 92)
    d.text((24, 92), f'{pct}%', font=f, fill=(120, 255, 200), anchor='lm')
    for k in range(5): d.rounded_rectangle((270 + k * 32, 60, 292 + k * 32, 124), 4, fill=(120, 255, 200) if k < 4 else (30, 60, 50))
    d.line((24, 160, 416, 160), fill=(40, 120, 100), width=2); im.save(path); return path
def mat_image(name, path, estr=5.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(path)
    nt.links.new(tx.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = estr
    b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Roughness'].default_value = 0.1; return m
def armoire(x=0.0, y=0.0, rot=0.0):
    """Armoire batterie stylisée : caisson laqué blanc, façade verre fumé, écran, bandeau LED, 4 modules visibles."""
    root = bpy.data.objects.new('Armoire', None); bpy.context.collection.objects.link(root)
    laque = mat('laque', (0.86, 0.87, 0.89), rough=0.22, coat=0.6); alu = mat('alu', (0.75, 0.76, 0.78), metal=1, rough=0.28)
    verre = mat('verre_fume', (0.02, 0.025, 0.035), rough=0.05, coat=1.0); ecran = mat_image('ecran', ecran_texture(), 4.0); ledm = mat('led_mod', (0, 0, 0), emis=(0.2, 1.0, 0.6), estr=20)
    led = mat('led', (0, 0, 0), emis=(1.0, 0.55, 0.25), estr=10); mod = mat('module', (0.025, 0.028, 0.035), rough=0.5)
    parts = [box('caisson', (0.62, 0.42, 1.55), (0, 0, 0.80), laque, 0.03),
             box('facade', (0.54, 0.02, 1.36), (0, -0.211, 0.82), verre, 0.008),
             box('ecran', (0.22, 0.005, 0.09), (0, -0.223, 1.30), ecran, 0.003),
             box('led', (0.012, 0.006, 1.10), (-0.24, -0.224, 0.78), led, 0.002),
             box('socle', (0.66, 0.46, 0.05), (0, 0, 0.025), alu, 0.01)]
    for k in range(4):
        parts.append(box(f'module{k}', (0.44, 0.008, 0.22), (0.02, -0.226, 0.30 + k * 0.25), mod, 0.006))
        parts.append(box(f'voyant{k}', (0.02, 0.004, 0.02), (0.20, -0.232, 0.36 + k * 0.25), ledm, 0.004))
    for p in parts: p.parent = root
    root.location = (x, y, 0); root.rotation_euler = (0, 0, rot); return root
def panneau(x, y, z, rx=math.radians(-62), rz=0.0, w=1.05, h=1.75):
    """Panneau solaire : cadre aluminium, verre trempé, cellules monocristallines (texture procédurale en grille)."""
    alu = mat('cadre', (0.8, 0.81, 0.83), metal=1, rough=0.25)
    cel = bpy.data.materials.new('cellules'); cel.use_nodes = True; nt = cel.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); br = nt.nodes.new('ShaderNodeTexBrick')
    br.inputs['Scale'].default_value = 1.0; br.inputs['Mortar Size'].default_value = 0.012; br.offset = 0.0
    br.inputs['Brick Width'].default_value = 1 / 6; br.inputs['Row Height'].default_value = 1 / 10
    br.inputs['Color1'].default_value = (0.012, 0.02, 0.05, 1); br.inputs['Color2'].default_value = (0.015, 0.025, 0.065, 1); br.inputs['Mortar'].default_value = (0.75, 0.78, 0.82, 1)
    nt.links.new(tc.outputs['UV'], br.inputs['Vector']); nt.links.new(br.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.08; b.inputs['Coat Weight'].default_value = 1.0; b.inputs['Metallic'].default_value = 0.2
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); c = bpy.context.object; c.scale = (w, h, 1); bpy.ops.object.transform_apply(scale=True); c.data.materials.append(cel)
    f = box('cadre', (w + 0.04, h + 0.04, 0.035), (0, 0, -0.012), alu, 0.006)
    bm = f.modifiers.new('creux', 'SOLIDIFY'); f.modifiers.remove(bm)
    root = bpy.data.objects.new('Panneau', None); bpy.context.collection.objects.link(root); c.parent = root; f.parent = root
    c.location.z = 0.008; root.location = (x, y, z); root.rotation_euler = (rx, 0, rz); return root
def studio(fond=(0.006, 0.008, 0.014)):
    sol = mat('sol', (0.012, 0.014, 0.02), rough=0.2)
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0)); bpy.context.object.data.materials.append(sol)
    mur = mat('mur', (0.02, 0.026, 0.045), rough=0.9)
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 5, 0), rotation=(math.radians(90), 0, 0)); bpy.context.object.data.materials.append(mur)
    w = bpy.context.scene.world or bpy.data.worlds.new('W'); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (*fond, 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.0
    def area(name, loc, rot, size, e, col=(1, 1, 1), shape='RECTANGLE', sy=None):
        bpy.ops.object.light_add(type='AREA', location=loc, rotation=rot); l = bpy.context.object; l.name = name
        l.data.shape = shape; l.data.size = size; l.data.size_y = sy or size; l.data.energy = e; l.data.color = col; return l
    area('cle', (-2.4, -2.2, 2.6), (math.radians(60), 0, math.radians(-48)), 1.2, 260, (1.0, 0.95, 0.9), 'RECTANGLE', 2.4)
    area('contour_g', (-1.6, 1.6, 1.6), (math.radians(-75), 0, math.radians(-140)), 0.25, 220, (0.7, 0.82, 1.0), 'RECTANGLE', 2.6)
    area('contour_d', (1.7, 1.4, 1.6), (math.radians(-75), 0, math.radians(135)), 0.25, 260, (1.0, 0.6, 0.45), 'RECTANGLE', 2.6)
    area('lueur_fond', (0, 4.0, 0.4), (math.radians(90), 0, 0), 4.0, 140, (1.0, 0.45, 0.32), 'ELLIPSE', 2.5)
    area('remplissage', (2.4, -3.0, 1.0), (math.radians(80), 0, math.radians(40)), 3.0, 35)
def camera(loc, cible, lens=50, dof=None, fstop=2.8):
    bpy.ops.object.camera_add(location=loc); cam = bpy.context.object; bpy.context.scene.camera = cam; cam.data.lens = lens
    t = bpy.data.objects.new('cible', None); bpy.context.collection.objects.link(t); t.location = cible
    c = cam.constraints.new('TRACK_TO'); c.target = t; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    if dof: cam.data.dof.use_dof = True; cam.data.dof.focus_object = t; cam.data.dof.aperture_fstop = fstop
    return cam, t
def key(o, attr, frame, val):
    setattr(o, attr, val); o.keyframe_insert(data_path=attr, frame=frame)
def scene_hero(n_frames=90):
    """Plan « héros » : travelling circulaire lent autour de l'armoire, panneaux solaires flous en arrière-plan, profondeur de champ."""
    sc = reset(); studio(); armoire(0, 0, math.radians(-14))
    cam, t = camera((0, -4.6, 1.2), (0, 0, 0.8), lens=58, dof=True, fstop=2.0)
    piv = bpy.data.objects.new('pivot', None); bpy.context.collection.objects.link(piv); cam.parent = piv
    key(piv, 'rotation_euler', 1, (0, 0, math.radians(-26))); key(piv, 'rotation_euler', n_frames, (0, 0, math.radians(14)))
    key(cam, 'location', 1, Vector((0, -4.9, 1.35))); key(cam, 'location', n_frames, Vector((0, -4.1, 1.05)))
    sc.frame_start, sc.frame_end = 1, n_frames; return sc
def carte_photo(path, hauteur=1.7, x=0.0, y=0.0, rot=0.0):
    """Photo produit réelle (PNG transparent) posée debout dans la scène : couleurs exactes (émission), ombre et reflet réels."""
    from PIL import Image as _I
    im = _I.open(path).convert('RGBA'); bb = im.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox(); im = im.crop(bb)
    tmp = '/tmp/soifa_photo_crop.png'; im.save(tmp); img = bpy.data.images.load(tmp); w, h = img.size; L = hauteur * w / h
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, hauteur / 2), rotation=(math.radians(90), 0, rot))
    o = bpy.context.object; o.scale = (L, hauteur, 1); bpy.ops.object.transform_apply(scale=True)
    m = bpy.data.materials.new('photo'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; tx.interpolation = 'Cubic'
    em = nt.nodes.new('ShaderNodeEmission'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(tx.outputs['Color'], em.inputs['Color']); em.inputs['Strength'].default_value = 1.0
    nt.links.new(tx.outputs['Alpha'], mx.inputs['Fac']); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    o.data.materials.append(m); return o
def poussieres(n=35, seed=3):
    import random; r = random.Random(seed); m = mat('poussiere', (0, 0, 0), emis=(1.0, 0.75, 0.5), estr=2.5)
    for k in range(n):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=r.uniform(.002, .004), location=(r.uniform(-2.0, 2.0), r.uniform(0.6, 2.5), r.uniform(.3, 2.6)))
        bpy.context.object.data.materials.append(m)
def scene_photo(n_frames=90, photo=None):
    """Plan produit réaliste : photo réelle dans un studio sombre, sol miroir, contre-jours, poussières lumineuses (bokeh), travelling avant lent."""
    sc = reset(); sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    studio(); carte_photo(photo or os.environ['PHOTO'], 1.75); poussieres()
    cam, t = camera((0, -4.2, 1.0), (0, 0, 0.95), lens=55, dof=True, fstop=2.8)
    piv = bpy.data.objects.new('pivot', None); bpy.context.collection.objects.link(piv); cam.parent = piv
    key(piv, 'rotation_euler', 1, (0, 0, math.radians(-7))); key(piv, 'rotation_euler', n_frames, (0, 0, math.radians(5)))
    key(cam, 'location', 1, Vector((0, -4.6, 1.05))); key(cam, 'location', n_frames, Vector((0, -3.7, 0.95)))
    sc.frame_start, sc.frame_end = 1, n_frames; return sc
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('scene'); ap.add_argument('out'); ap.add_argument('--frames', default='1-1')
    ap.add_argument('--samples', type=int, default=48); ap.add_argument('--res', default='1080x1920'); ap.add_argument('--n', type=int, default=90)
    a = ap.parse_args(sys.argv[1:]); sc = {'hero': scene_hero, 'photo': scene_photo}[a.scene](a.n)
    sc.cycles.samples = a.samples; w, h = map(int, a.res.split('x')); sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'; os.makedirs(a.out, exist_ok=True)
    f0, f1 = map(int, a.frames.split('-'))
    for fr in range(f0, f1 + 1):
        t0 = time.time(); sc.frame_set(fr); sc.render.filepath = os.path.join(a.out, f'f{fr:04d}.png'); bpy.ops.render.render(write_still=True)
        print(f'image {fr} : {time.time() - t0:.1f} s', flush=True)
