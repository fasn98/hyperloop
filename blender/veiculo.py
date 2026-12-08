"""Veículo do tubo a vácuo no Blender (bpy), com a MESMA geometria do
onshape/veiculo_tubo_vacuo.fs (valores padrão): diâmetro 3,5 m, cilindro 36 m,
narizes 4 m (tronco de cone até 0,15 R), casco 6 mm, cavernas a cada 0,6 m
(80 mm x 4 mm), piso a -0,3 Ri, zona de serviço 6 m, poltronas por layout.

Uso: python3 blender/veiculo.py VISTA SAIDA.png [amostras]
VISTA: exterior | corte | planta | secao | glb-ECONOMICA | glb-MISTA | glb-PREMIUM
"""
import math, sys
import bpy, bmesh

# ---------------- parâmetros (iguais ao .fs) ----------------
DIAM, LC, LN, T = 3.5, 36.0, 4.0, 0.006
ESP_CAV, ALT_CAV, LARG_CAV = 0.6, 0.08, 0.004
SERVICO, ESP_PISO = 6.0, 0.025
R = DIAM / 2; RI = R - T; RP = 0.15 * R
Y_PISO = -0.3 * RI
LARG_PISO = 2 * math.sqrt(RI * RI - Y_PISO * Y_PISO)
LAYOUTS = {  # lado, passo, filasFrente, ladoF, passoF
    "ECONOMICA": (5, 0.81, 0, 0, 0.0),
    "MISTA": (5, 0.81, 6, 4, 1.0),
    "PREMIUM": (3, 1.5, 0, 0, 0.0),
}
# tubo submarino (otimizador, projeto 1): Di 5 m, aço 21 mm, anéis a cada 2 m
TUBO_DI, TUBO_T, TUBO_ANEL = 5.0, 0.021, 2.0


def mat(nome, cor, metal=0.0, rough=0.5, alpha=1.0):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*cor, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m


def revolve(nome, perfil, a0=0.0, a1=360.0, seg=96, fechado=False, solid=0.0, material=None, x0=0.0, y0=0.0):
    """Superfície de revolução em torno do eixo X. perfil = [(x, r), ...].
    Ângulo medido no plano YZ a partir de +Y (90 = topo, 180 = lado -Y)."""
    full = abs((a1 - a0) - 360) < 1e-6
    n = seg if full else max(4, int(seg * (a1 - a0) / 360)) + 1
    bm = bmesh.new()
    rings = []
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / (seg if full else n - 1))
        ca, sa = math.cos(a), math.sin(a)
        rings.append([bm.verts.new((x + x0, y0 + r * ca, r * sa)) for x, r in perfil])
    m = len(perfil)
    for i in range(n if full else n - 1):
        A, B = rings[i], rings[(i + 1) % n]
        for j in range(m if fechado else m - 1):
            k = (j + 1) % m
            if A[j] is A[k]:
                continue
            bm.faces.new((A[j], A[k], B[k], B[j]))
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(nome, me)
    bpy.context.collection.objects.link(ob)
    for p in me.polygons:
        p.use_smooth = True
    if solid:
        s = ob.modifiers.new("solid", "SOLIDIFY"); s.thickness = solid; s.offset = -1
    if material:
        me.materials.append(material)
    return ob


def caixa(nome, c1, c2, material):
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob = bpy.context.object; ob.name = nome
    ob.location = [(a + b) / 2 for a, b in zip(c1, c2)]
    ob.scale = [abs(b - a) for a, b in zip(c1, c2)]
    ob.data.materials.append(material)
    return ob


def poltrona(x0, x1, y0, y1, z, material):
    """Assento + encosto dentro da mesma área que o .fs reserva (1,1 m de altura)."""
    caixa("assento", (x0, y0, z), (x1, y1, z + 0.45), material)
    caixa("encosto", (x0, y0, z + 0.45), (x0 + 0.12, y1, z + 1.1), material)


def perfil_ogiva(n=24):
    """Nariz elíptico com o mesmo comprimento LN e raio R (versão para cinema)."""
    tras = [(-LN * math.cos(math.pi / 2 * i / n), R * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]
    fren = [(LC + LN * math.sin(math.pi / 2 * i / n), R * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)]
    return tras + fren


def veiculo(layout, y0=0.0, a0=0.0, a1=360.0, cores=None, poltronas=True, ogiva=False):
    M = cores
    perfil_ext = perfil_ogiva() if ogiva else [(-LN, 0.0), (-LN, RP), (0.0, R), (LC, R), (LC + LN, RP), (LC + LN, 0.0)]
    revolve("casco", perfil_ext, a0, a1, solid=T if a1 - a0 < 360 else 0.0, material=M["casco"], y0=y0)
    # cavernas (anéis internos)
    n = int(LC // ESP_CAV) + 1
    for i in range(n):
        x = min(i * ESP_CAV, LC - LARG_CAV)
        revolve("cav", [(x, RI - ALT_CAV), (x + LARG_CAV, RI - ALT_CAV), (x + LARG_CAV, RI), (x, RI)],
                a0, a1, seg=64, fechado=True, material=M["caverna"], y0=y0)
    caixa("piso", (0, y0 - LARG_PISO / 2, Y_PISO - ESP_PISO), (LC, y0 + LARG_PISO / 2, Y_PISO), M["piso"])
    lado, passo, filasF, ladoF, passoF = LAYOUTS[layout]
    cabine = LC - SERVICO
    filasF = min(filasF, int(cabine // max(passoF, 0.01)))
    filas = int((cabine - filasF * passoF) // passo)
    lugares = filasF * ladoF + filas * lado
    if poltronas:
        x0 = SERVICO / 2
        for f in range(filasF + filas):
            frente = f < filasF
            nl = ladoF if frente else lado
            p = passoF if frente else passo
            larg = (LARG_PISO - 0.6) / nl
            for j in range(nl):
                yy = -LARG_PISO / 2 + j * larg + (0.6 if j >= nl / 2 else 0) + y0
                poltrona(x0 + 0.1, x0 + p * 0.7, yy + 0.03, yy + larg - 0.03, Y_PISO,
                         M["exec"] if frente else M["polt"])
            x0 += p
    return lugares


def cena(amostras, w=1920, h=1080, fundo=(0.16, 0.18, 0.22)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = amostras
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.view_settings.view_transform = "AgX"
    world = bpy.data.worlds.new("w"); sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*fundo, 1); bg.inputs[1].default_value = 0.6
    return sc


def luz(tipo, loc, rot, energia, tam=5.0):
    d = bpy.data.lights.new("l", tipo); d.energy = energia
    if tipo == "AREA":
        d.size = tam
    o = bpy.data.objects.new("l", d); o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    bpy.context.collection.objects.link(o)


def camera(loc, alvo, lente=35, orto=None):
    d = bpy.data.cameras.new("c"); d.lens = lente; d.clip_end = 500
    if orto:
        d.type = "ORTHO"; d.ortho_scale = orto
    o = bpy.data.objects.new("c", d); o.location = loc
    bpy.context.collection.objects.link(o)
    t = bpy.data.objects.new("alvo", None); t.location = alvo
    bpy.context.collection.objects.link(t)
    c = o.constraints.new("TRACK_TO"); c.target = t
    c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    bpy.context.scene.camera = o


def chao(z, cor=(0.22, 0.24, 0.27)):
    caixa("chao", (-200, -200, z - 0.01), (200, 200, z), mat("chao", cor, rough=0.35))


def cores_padrao():
    return {
        "casco": mat("casco", (0.78, 0.80, 0.83), metal=1.0, rough=0.28),
        "caverna": mat("caverna", (0.45, 0.47, 0.50), metal=1.0, rough=0.4),
        "piso": mat("piso", (0.18, 0.19, 0.21), rough=0.8),
        "polt": mat("polt", (0.03, 0.12, 0.35), rough=0.6),
        "exec": mat("exec", (0.45, 0.22, 0.06), rough=0.45),
    }


def main():
    vista, saida = sys.argv[1], sys.argv[2]
    amostras = int(sys.argv[3]) if len(sys.argv) > 3 else 64
    zc = -R - 0.6  # chão 0,6 m abaixo do veículo (vão ilustrativo do maglev)
    if vista == "exterior":
        cena(amostras)
        veiculo("ECONOMICA", cores=cores_padrao(), poltronas=False)
        chao(zc)
        luz("SUN", (0, 0, 10), (40, 10, 30), 3.0)
        luz("AREA", (18, -25, 12), (60, 0, 0), 6000, 30)
        luz("AREA", (18, 20, 8), (-70, 0, 0), 2500, 30)
        camera((-22, -40, 9), (19, 0, -0.5), lente=40)
    elif vista == "corte":
        cena(amostras)
        veiculo("MISTA", a0=200, a1=440, cores=cores_padrao())  # tira o quadrante de cima do lado da câmera
        chao(zc)
        luz("SUN", (0, 0, 10), (35, 0, -20), 2.5)
        luz("AREA", (18, -6, 6), (40, 0, 0), 3000, 25)
        camera((2, -13, 8), (16, 0, -0.4), lente=30)
    elif vista == "planta":
        cena(amostras, 2400, 1500, fundo=(1, 1, 1))
        cs = cores_padrao()
        for i, lay in enumerate(["ECONOMICA", "MISTA", "PREMIUM"]):
            veiculo(lay, y0=(1 - i) * 5.0, a0=200, a1=340, cores=cs)
        luz("SUN", (0, 0, 30), (0, 0, 0), 4.0)
        camera((18, 0, 60), (18, 0, 0), orto=50)
    elif vista == "secao":
        # corte transversal: o plano de recorte da câmera corta tubo e veículo em x ~ 18 m
        cena(amostras, fundo=(0.02, 0.07, 0.12))
        cs = cores_padrao()
        veiculo("ECONOMICA", cores=cs)
        aco = mat("aco", (0.30, 0.32, 0.35), metal=1.0, rough=0.5)
        ri, re = TUBO_DI / 2, TUBO_DI / 2 + TUBO_T
        revolve("tubo", [(-20, ri), (60, ri)], seg=160, solid=TUBO_T, material=aco)
        for k in range(-10, 31):
            x = k * TUBO_ANEL
            revolve("anel", [(x, re), (x + 0.02, re), (x + 0.02, re + 0.15), (x, re + 0.15)],
                    seg=128, fechado=True, material=aco)
        for x in range(20, 38, 4):
            luz("POINT", (x, 0, 0.9), (0, 0, 0), 250)
        luz("POINT", (19, 0, -2.1), (0, 0, 0), 60)
        luz("AREA", (12, -1, 1), (0, -90, 0), 400, 6)
        camera((8, -0.5, 0.35), (34, 0.1, -0.1), lente=34)
        bpy.context.scene.camera.data.clip_start = 10.2
    elif vista.startswith("glb"):  # glb-ECONOMICA / glb-MISTA / glb-PREMIUM: modelo 3D para Blender/outros
        cena(amostras)
        veiculo(vista.split("-")[1], cores=cores_padrao())
        for o in bpy.context.scene.objects:
            for m in o.modifiers:
                bpy.context.view_layer.objects.active = o
                bpy.ops.object.modifier_apply(modifier=m.name)
        bpy.ops.export_scene.gltf(filepath=saida, export_format="GLB")
        return
    bpy.context.scene.render.filepath = saida
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
