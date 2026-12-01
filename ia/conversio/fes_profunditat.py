"""Prepara Depth Anything V2 Small (Lihe Yang i altres, HKU i TikTok; llicència
Apache 2.0, que és la de la versió petita: https://github.com/DepthAnything/Depth-Anything-V2),
la IA de «Desenfoca per distància»: mira una foto i diu, de cada punt, si és
a prop o lluny (com més gran el número, més a prop).

Parteix de la conversió a ONNX que publica onnx-community a Hugging Face (la que
fa servir transformers.js), en 32 bits:

    https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model.onnx
    (sha256 afb6a5c2..., aquí es comprova)

Es va comprovar, abans de fer-la servir, que els pesos són els oficials
(depth-anything/Depth-Anything-V2-Small-hf, model.safetensors): tots hi són,
llevat de tres que el model no fa servir mai per calcular (el «mask_token» i la
primera capa de fusió del cap); la conversió junta en una sola matriu les tres
de l'atenció (q, k i v) i desa girades les posicions dels trossos.

Què s'hi fa:
- **Una sola foto alhora** (la mida de la foto continua lliure, múltiple de 14) i
  es calcula d'avançada el que es pot (l'optimització «bàsica» d'onnxruntime).
- **Els pesos grossos es desen amb 8 bits** (pesos_a_8_bits, com els altres):
  de 99 MB a uns 27, i a la memòria també.

Entrada `pixel_values` [1,3,H,W] (RGB de 0 a 1 menys la mitjana d'ImageNet i
partit per la desviació; H i W múltiples de 14), sortida `predicted_depth`
[1,H,W]: la «disparitat» (més gran = més a prop), sense escala fixa.

    python fes_profunditat.py model.onnx ../models
"""
import collections, hashlib, os, sys, tempfile
import onnx, onnxruntime as ort
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fes_color import pesos_a_8_bits

SHA = 'afb6a5c28f3b6bf1'
NOM = 'profunditat-q8.onnx'

if __name__ == '__main__':
    origen, desti = sys.argv[1], sys.argv[2]
    with open(origen, 'rb') as f:
        if not hashlib.sha256(f.read()).hexdigest().startswith(SHA): sys.exit('el fitxer no és el que es coneix')
    with tempfile.TemporaryDirectory() as tmp:
        o = ort.SessionOptions()
        o.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_BASIC
        o.add_free_dimension_override_by_name('batch_size', 1)
        o.optimized_model_filepath = os.path.join(tmp, 'opt.onnx')
        ort.InferenceSession(origen, o, providers=['CPUExecutionProvider'])
        m = onnx.load(o.optimized_model_filepath)
    print('pesos a 8 bits:', pesos_a_8_bits(m))
    onnx.checker.check_model(m)
    print(dict(collections.Counter(n.op_type for n in m.graph.node)))
    onnx.save(m, os.path.join(desti, NOM))
    print('desat', NOM, os.path.getsize(os.path.join(desti, NOM)), 'bytes')
