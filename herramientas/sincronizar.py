"""Pone data.json al día con lo que hay en la base de datos del panel, sin copiar todo.

uso: python3 sincronizar.py resumen.json [nuevas.json]

resumen.json: lo que dice la base de datos, uno por pieza, solo los campos que cambian en el panel:
  {"j01": {"codigo": "AR-01", "precio": 28, "cantidad": 1, "estado": "disponible", "visible": true, "nombre": "..."}, ...}
  (Se puede incluir cualquier campo; los que no se incluyan quedan como están en data.json.)
nuevas.json (opcional): lista de piezas nuevas completas para agregar.

Las piezas de data.json que no aparecen en resumen.json se quitan (se borraron en el panel).
Una pieza que está en resumen.json pero no en data.json se informa: hay que traerla completa con db_get.
"""
import json, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ruta = os.path.join(RAIZ, 'data.json')
datos = json.load(open(ruta, encoding='utf-8'))
resumen = json.load(open(sys.argv[1], encoding='utf-8'))
nuevas = json.load(open(sys.argv[2], encoding='utf-8')) if len(sys.argv) > 2 else []

por_id = {j['id']: j for j in datos}
cambios = []
for jid, campos in resumen.items():
    if jid not in por_id:
        if not any(n['id'] == jid for n in nuevas):
            print('FALTA EN data.json (traer con db_get):', jid)
        continue
    for k, v in campos.items():
        if por_id[jid].get(k) != v:
            cambios.append(f"{jid} {por_id[jid].get('codigo')}: {k} {por_id[jid].get(k)!r} -> {v!r}")
            por_id[jid][k] = v
quitadas = [j for j in datos if j['id'] not in resumen]
for j in quitadas:
    cambios.append(f"{j['id']} {j.get('codigo')}: quitada (ya no está en el panel)")
datos = [j for j in datos if j['id'] in resumen]
for n in nuevas:
    if n['id'] in {j['id'] for j in datos}:
        print('YA EXISTE, no se agrega:', n['id']); continue
    datos.append(n); cambios.append(f"{n['id']} {n.get('codigo')}: nueva")
datos.sort(key=lambda j: j.get('orden', 0))
json.dump(datos, open(ruta, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n'.join(cambios) if cambios else 'Sin cambios')
print('Piezas en data.json:', len(datos))
