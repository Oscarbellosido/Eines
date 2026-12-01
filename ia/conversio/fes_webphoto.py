"""Prepara 4xNomosWebPhoto_esrgan (Philip Hofmann, «Phhofm»; llicència CC BY 4.0:
https://github.com/Phhofm/models/releases/tag/4xNomosWebPhoto_esrgan), l'ampliador
del mode Ordinador des del desembre del 2026. És la mateixa xarxa que el
RealESRGAN_x4plus d'abans (RRDBNet, 23 blocs), però entrenada a posta per a fotos
de debò com les que es troben per internet i als mòbils: comprimides en JPEG,
una mica borroses o amb soroll. A les proves surt més nítida (vores, finestres,
plomes) i no converteix el soroll en textura.

    https://github.com/Phhofm/models/releases/download/4xNomosWebPhoto_esrgan/4xNomosWebPhoto_esrgan.safetensors
    (sha256 2f49c306..., aquí es comprova)

Un .safetensors són vuit bytes amb la llargada de la capçalera, la capçalera en
JSON i els números: es llegeix amb numpy, sense executar res.

Els pesos porten els noms de l'ESRGAN antic (model.0, model.1.sub.N.RDBr...): es
canvien pels del nou (conv_first, body.N.rdbr...) i es munta la xarxa amb el
mateix constructor que el model d'abans (fes_onnx.gran). Els pesos són de mitja
precisió i es desen en 32 bits (exactes: només canvia la manera de desar-los).
Es compara amb l'ONNX que publica el mateix autor (si se li passa): retallant
els dos resultats entre 0 i 1 (el de l'autor ja ho fa), surten idèntics.

Entrada i sortida com l'altre: RGB de 0 a 1, [1,3,H,W] → [1,3,4H,4W].

    python fes_webphoto.py 4xNomosWebPhoto_esrgan.safetensors ../models [4xNomosWebPhoto_esrgan_fp32_opset17.onnx]
"""
import hashlib, os, re, sys
import numpy as np, onnx
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fes_onnx import gran
from fes_sd import llegeix_st

SHA = '2f49c3065db8'          # el principi del sha256 que dona OpenModelDB
NOM = 'nomos-webphoto-x4.onnx'


def noms_nous(p):
    """ESRGAN antic → RRDBNet de Real-ESRGAN."""
    fixos = {'model.0': 'conv_first', 'model.1.sub.23': 'conv_body', 'model.3': 'conv_up1',
             'model.6': 'conv_up2', 'model.8': 'conv_hr', 'model.10': 'conv_last'}
    q = {}
    for k, a in p.items():
        base, part = k.rsplit('.', 1)
        m = re.fullmatch(r'model\.1\.sub\.(\d+)\.RDB(\d)\.conv(\d)\.0', base)
        nou = f'body.{m[1]}.rdb{m[2]}.conv{m[3]}' if m else fixos[base]
        q[f'{nou}.{part}'] = np.asarray(a, np.float32)
    return q


if __name__ == '__main__':
    origen, desti = sys.argv[1], sys.argv[2]
    with open(origen, 'rb') as f:
        if not hashlib.sha256(f.read()).hexdigest().startswith(SHA): sys.exit('el fitxer no és el que es coneix')
    p = noms_nous(dict(llegeix_st(origen)))
    print(len(p), 'pesos,', sum(a.size for a in p.values()) / 1e6, 'milions de números')
    m = gran(p)
    m.graph.name = 'nomos_webphoto_esrgan'
    onnx.save(m, os.path.join(desti, NOM))
    print('desat', os.path.join(desti, NOM), os.path.getsize(os.path.join(desti, NOM)), 'bytes')
    if len(sys.argv) > 3:                       # comparar amb el de l'autor
        import onnxruntime as ort
        x = np.random.default_rng(0).random((1, 3, 48, 64), np.float32)
        # (el de l'autor retalla el resultat entre 0 i 1; aquest no, i ho fa l'app)
        a = np.clip(ort.InferenceSession(os.path.join(desti, NOM), providers=['CPUExecutionProvider']).run(None, {'entrada': x})[0], 0, 1)
        s = ort.InferenceSession(sys.argv[3], providers=['CPUExecutionProvider'])
        b = s.run(None, {s.get_inputs()[0].name: x})[0]
        print('diferència amb el de l\'autor: màxima %.5f, mitjana %.6f' % (np.abs(a - b).max(), np.abs(a - b).mean()))
