"""Ambientes para o filme, com as medidas do estudo.
- submarino: tubo de 5 m a 40 m de profundidade, anéis a cada 2 m, par de cabos a cada 150 m
- cabine: interior da econômica em primeira pessoa (forro, luz e telas no lugar de janelas = SUGESTÃO de design)
- estacao: veículo saindo da eclusa no salão de embarque (pessoas de 1,75 m para escala)
- exterior_ogiva: vista externa com nariz elíptico (mesmo comprimento e diâmetro)

Uso: python3 blender/ambientes.py CENA saida.png [amostras]
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import mathutils
from veiculo import (cena, luz, camera, caixa, mat, revolve, veiculo, cores_padrao, chao,
                     R, RI, LC, LN, Y_PISO, LARG_PISO, TUBO_DI, TUBO_T)

PROF = 40.0      # profundidade do eixo do tubo (otimizador, projeto 1)
TETHER = 150.0   # espaçamento dos cabos HMPE


def agua(densidade=0.004, cor=(0.05, 0.35, 0.42)):
    """Água como um bloco de volume da superfície (z = PROF) até 300 m de fundo:
    a luz do sol atravessa os 40 m de água até o tubo."""
    m = bpy.data.materials.new("agua"); m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (*cor, 1)
    vol.inputs["Density"].default_value = densidade
    vol.inputs["Anisotropy"].default_value = 0.6
    nt.links.new(vol.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    caixa("agua", (-3000, -3000, -3000), (3000, 3000, PROF), m)


def submarino(amostras):
    sc = cena(amostras, fundo=(0.0, 0.0, 0.0))
    sc.cycles.volume_bounces = 1
    agua(0.018)
    aco = mat("aco", (0.22, 0.25, 0.27), metal=0.9, rough=0.55)
    cabo = mat("cabo", (0.85, 0.85, 0.8), rough=0.7)
    ri, re = TUBO_DI / 2, TUBO_DI / 2 + TUBO_T
    revolve("tubo", [(-60, ri), (700, ri)], seg=64, solid=TUBO_T, material=aco)
    for k in range(-30, 351):
        x = k * 2.0
        revolve("anel", [(x, re), (x + 0.03, re), (x + 0.03, re + 0.15), (x, re + 0.15)],
                seg=48, fechado=True, material=aco)
    # par de cabos em V até o fundo (o fundo está a ~3.600 m; aqui somem na água)
    for k in range(0, 5):
        x = k * TETHER
        for lado in (-1, 1):
            topo = (x, lado * re * 0.7, -re * 0.7)
            fundo = (x, lado * 60.0, -300.0)
            dx, dy, dz = (fundo[i] - topo[i] for i in range(3))
            L = math.sqrt(dx * dx + dy * dy + dz * dz)
            bpy.ops.mesh.primitive_cylinder_add(radius=0.08, depth=L, vertices=16,
                                                location=[(topo[i] + fundo[i]) / 2 for i in range(3)])
            c = bpy.context.object
            # aponta o eixo Z do cilindro na direção topo->fundo

            c.rotation_euler = mathutils.Vector((dx, dy, dz)).to_track_quat("Z", "Y").to_euler()
            c.data.materials.append(cabo)
            # bloco de conexão
            caixa("olhal", (x - 0.4, lado * re * 0.7 - 0.3, -re * 0.7 - 0.5), (x + 0.4, lado * re * 0.7 + 0.3, -re * 0.7 + 0.1), aco)
    # luz do sol vinda da superfície (40 m acima)
    luz("SUN", (0, 0, PROF), (12, 8, 0), 14.0)
    sc.view_settings.look = "AgX - Punchy"
    camera((-12, -10, -13), (70, 3, 9), lente=24)
    sc.camera.data.clip_end = 20000


def cabine(amostras):
    sc = cena(amostras, fundo=(0.02, 0.02, 0.03))
    cs = cores_padrao()
    cs["polt"] = mat("poltc", (0.05, 0.13, 0.32), rough=0.55)
    veiculo("ECONOMICA", cores=cs, ogiva=True)
    forro = mat("forro", (0.62, 0.62, 0.6), rough=0.6)
    ri = RI - 0.09
    # forro da cabine (acima do piso)
    a_piso = math.degrees(math.asin(Y_PISO / ri))  # ~ -17°
    revolve("forro", [(0.0, ri), (LC, ri)], a0=a_piso + 0.5, a1=180 - a_piso - 0.5, seg=96, solid=0.01, material=forro)
    # faixa de luz no teto
    luz_m = bpy.data.materials.new("faixa"); luz_m.use_nodes = True
    nt = luz_m.node_tree; em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (1.0, 0.86, 0.7, 1); em.inputs[1].default_value = 3
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
    caixa("faixa", (1, -0.12, ri - 0.03), (LC - 1, 0.12, ri - 0.02), luz_m)
    # "janelas virtuais": telas contínuas nas paredes, mostrando céu (SUGESTÃO; o casco real é fechado)
    tela = bpy.data.materials.new("tela"); tela.use_nodes = True
    nt = tela.node_tree; em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (0.25, 0.55, 1.0, 1); em.inputs[1].default_value = 3.5
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
    for lado, a in ((1, 22), (-1, 158)):
        revolve("tela", [(3.0, ri - 0.012), (LC - 3.0, ri - 0.012)], a0=a - 9, a1=a + 9, seg=360, solid=0.004, material=tela)
    for x in range(4, 34, 5):
        luz("POINT", (x, 0, 0.8), (0, 0, 0), 15)
    sc.view_settings.exposure = -1.0
    sc.view_settings.look = "AgX - Punchy"
    zolho = Y_PISO + 1.62
    camera((2.6, 0.15, zolho), (30, 0.0, zolho - 0.9), lente=20)


def estacao(amostras):
    sc = cena(amostras, fundo=(0.04, 0.045, 0.05))
    cs = cores_padrao()
    piso = mat("pisoest", (0.32, 0.33, 0.35), rough=0.25)
    conc = mat("concreto", (0.55, 0.55, 0.53), rough=0.85)
    aco = mat("acoest", (0.5, 0.52, 0.55), metal=1.0, rough=0.35)
    gente = mat("gente", (0.12, 0.12, 0.14), rough=0.7)
    zp = -R - 0.6
    # veículo saindo da eclusa (porta circular na parede do fundo)
    veiculo("ECONOMICA", cores=cs, poltronas=False, ogiva=True)
    caixa("piso", (-30, -40, zp - 0.2), (60, 40, zp), piso)
    caixa("plataforma", (-4, -R - 4.5, zp), (40, -R - 0.4, zp + 1.0), conc)
    parede_x = 30.0
    caixa("parede1", (parede_x, -40, zp), (parede_x + 1.5, -TUBO_DI / 2 - 0.6, zp + 18), conc)
    caixa("parede2", (parede_x, TUBO_DI / 2 + 0.6, zp), (parede_x + 1.5, 40, zp + 18), conc)
    caixa("parede3", (parede_x, -TUBO_DI / 2 - 0.6, zp + TUBO_DI + 1.2), (parede_x + 1.5, TUBO_DI / 2 + 0.6, zp + 18), conc)
    revolve("anel_eclusa", [(parede_x - 0.3, TUBO_DI / 2), (parede_x + 1.8, TUBO_DI / 2), (parede_x + 1.8, TUBO_DI / 2 + 0.6), (parede_x - 0.3, TUBO_DI / 2 + 0.6)],
            seg=96, fechado=True, material=aco)
    # vigas do teto
    for x in range(-24, 30, 6):
        caixa("viga", (x, -40, zp + 17), (x + 0.6, 40, zp + 18), aco)
    # pessoas (cilindros de 1,75 m) na plataforma, para escala
    import random
    random.seed(4)
    for i in range(14):
        x = random.uniform(0, 34); y = random.uniform(-R - 4.2, -R - 1.0)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=1.5, location=(x, y, zp + 1.0 + 0.75))
        bpy.context.object.data.materials.append(gente)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13, location=(x, y, zp + 1.0 + 1.62))
        bpy.context.object.data.materials.append(gente)
    luz("AREA", (10, -6, zp + 16), (0, 0, 0), 6000, 30)
    luz("AREA", (10, 10, zp + 10), (-60, 0, 0), 1500, 20)
    sc.view_settings.look = "AgX - Punchy"
    camera((-22, -24, zp + 3.2), (16, -1, zp + 1.8), lente=30)


def exterior_ogiva(amostras):
    cena(amostras)
    veiculo("ECONOMICA", cores=cores_padrao(), poltronas=False, ogiva=True)
    chao(-R - 0.6)
    luz("SUN", (0, 0, 10), (40, 10, 30), 3.0)
    luz("AREA", (18, -25, 12), (60, 0, 0), 6000, 30)
    luz("AREA", (18, 20, 8), (-70, 0, 0), 2500, 30)
    camera((-22, -40, 9), (19, 0, -0.5), lente=40)


if __name__ == "__main__":
    nome, saida = sys.argv[1], sys.argv[2]
    amostras = int(sys.argv[3]) if len(sys.argv) > 3 else 64
    globals()[nome](amostras)
    bpy.context.scene.render.filepath = saida
    bpy.ops.render.render(write_still=True)
