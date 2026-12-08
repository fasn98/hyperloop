# Veículo no Blender

`veiculo.py` monta o veículo com a mesma geometria do `onshape/veiculo_tubo_vacuo.fs` (valores padrão), validada no Onshape. Ele usa o módulo `bpy`, que se instala com `pip install bpy`; não é preciso abrir o Blender.

```
python3 blender/veiculo.py exterior saida.png 64       # vista externa
python3 blender/veiculo.py corte saida.png 64          # corte da cabine (layout misto)
python3 blender/veiculo.py planta saida.png 64         # planta dos 3 layouts
python3 blender/veiculo.py secao saida.png 64          # seção dentro do tubo submarino de 5 m
python3 blender/veiculo.py glb-ECONOMICA saida.glb     # modelo 3D (também MISTA e PREMIUM)
```

- `renders/` tem as imagens de referência, com legenda.
- Os `.glb` abrem no Blender (File > Import > glTF) e em qualquer visualizador 3D.

Limites:
- O maglev, os motores e as portas entram só como massa, não como geometria.
- O nariz é um tronco de cone, igual ao modelo de cálculo, e não um desenho final.
- O vão de 0,6 m entre o veículo e o chão é só ilustrativo.
