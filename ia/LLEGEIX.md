# Els fitxers de la IA de La Cambra Fosca

**Els models (`models/*.onnx`) ja no són al repositori**: són a Cloudflare R2
(l'espai `eines-models`) i els entrega el Worker `eines-ia`
(`worker-models.js`), perquè GitHub Pages no deixa publicar més d'1 GB.
`models_r2.py` els hi puja i els en baixa (per a les proves). Les llicències
continuen aquí, a `models/`. El que diu aquest fitxer de cada model (d'on
surt, empremtes, canvis) continua valent.

Aquesta carpeta és l'única excepció a la norma d'«un sol fitxer» de les Eines.
La fa servir la pestanya **✦ IA** de La Cambra Fosca (les ratllades,
el soroll, esborrar coses (també tocant l'objecte), les cares, el color, el fons i ampliar), i només es baixa el que cal
quan algú les fa servir. Res d'aquí no envia cap foto enlloc: el model corre dins
del navegador.

## D'on surt cada cosa

### `models/` — les xarxes neuronals

Són les de **Real-ESRGAN**, de Xintao Wang i altres
(https://github.com/xinntao/Real-ESRGAN), les mateixes que fa servir Upscayl.
Llicència **BSD de 3 clàusules**: és a `models/LICENSE`, tal com la publiquen.

| Fitxer | Model original | Per a què |
|---|---|---|
| `realesr-general-x4v3-v2.onnx` | `realesr-general-x4v3.pth` (versió v0.2.5.0) | el mode **Mòbil**: lleuger, 1,2 milions de paràmetres |
| `realesrgan-x4plus.onnx` | `RealESRGAN_x4plus.pth` (versió v0.1.0) | el mode **Ordinador** fins al desembre del 2026 (ara, `nomos-webphoto-x4.onnx`, a sota) |

Els originals, baixats de la pàgina de versions del projecte, tenien aquestes
empremtes (SHA-256):

```
8dc7edb9ac80ccdc30c3a5dca6616509367f05fbc184ad95b731f05bece96292  realesr-general-x4v3.pth
4fa0d38905f75ac06eb49a7951b426670021be3018265fd191d2125df9d682f1  RealESRGAN_x4plus.pth
```

### `models/migan-512.onnx` — esborrar coses

És **MI-GAN**, de Picsart AI Research (https://github.com/Picsart-AI-Research/MI-GAN),
la versió de 512 × 512 entrenada amb fotos de llocs (Places2). Llicència
**MIT**, tant el codi com els pesos: és a `models/LICENSE-MIGAN`, tal com la
publiquen. Són 25 MB.

L'original és la versió «TorchScript» que publica el projecte IOPaint (del
mateix model, sense canviar res), baixada de
https://github.com/Sanster/models/releases/download/migan/migan_traced.pt,
amb aquesta empremta:

```
038b82d90416f1d1af232486d76d07665aecdd988e0f16090b1e11a61820b800  migan_traced.pt
```

L'entrada són quatre canals de 512 × 512: la màscara menys 0,5 (1 = es queda,
0 = s'esborra) i la foto de −1 a 1 amb el forat a zero. La sortida, la foto
sencera de −1 a 1 (només se n'agafa el forat).

### `models/nomos-webphoto-x4.onnx` — ampliar al mode Ordinador

És **4xNomosWebPhoto_esrgan**, de Philip Hofmann («Phhofm»),
https://github.com/Phhofm/models/releases/tag/4xNomosWebPhoto_esrgan, amb
llicència **CC BY 4.0** (`models/LICENSE-WEBPHOTO`): es pot fer servir i
modificar dient-ne l'autor. La mateixa xarxa que RealESRGAN_x4plus (RRDBNet,
16,7 milions de números), entrenada per a fotos de web i de mòbil (JPEG,
borroses, amb soroll).

```
2f49c3065db8...  4xNomosWebPhoto_esrgan.safetensors   (el principi del sha256, el que dona OpenModelDB)
e29f473727ee...  4xNomosWebPhoto_esrgan_fp32_opset17.onnx   (el del mateix autor, per comparar)
```

**Canvis** (`conversio/fes_webphoto.py`): els pesos porten els noms de
l'ESRGAN antic (model.0, model.1.sub.N.RDBr...) i se'ls posa els de
Real-ESRGAN, i es munta la xarxa amb el constructor de sempre
(`fes_onnx.gran`), en 32 bits (els originals són de mitja precisió: no canvia
cap número). Comparat amb l'ONNX de l'autor i retallant tots dos resultats
entre 0 i 1, idèntics. Entrada i sortida com l'altre: RGB de 0 a 1, ×4.

### `models/profunditat-q8.onnx` — desenfocar per distància

És **Depth Anything V2 Small**, de Lihe Yang i altres (HKU i TikTok),
https://github.com/DepthAnything/Depth-Anything-V2. **La versió Small és
Apache 2.0** (`models/LICENSE-PROFUNDITAT`); la Base i la Large només són per
a ús no comercial. Diu de cada punt de la foto si és a prop o lluny.

Es parteix de la conversió a ONNX de onnx-community (la de transformers.js):

```
afb6a5c28f3b6bf1...  onnx/model.onnx   (https://huggingface.co/onnx-community/depth-anything-v2-small)
3152477ce0d8d697...  model.safetensors (https://huggingface.co/depth-anything/Depth-Anything-V2-Small-hf, per comparar)
```

Comparats amb els oficials, tots els pesos hi són: la conversió junta en una
sola matriu les tres de l'atenció (q, k i v) i desa girades les posicions dels
trossos; només no hi ha el `mask_token` i la primera capa de fusió del cap, que
el model no fa servir per calcular.

**Canvis** (`conversio/fes_profunditat.py`): una sola foto alhora, es calcula
d'avançada el que no depèn de la foto, i els pesos grossos es desen amb 8 bits
(de 99 MB a 24; la distància surt amb una correlació de 0,9999 amb la de 32
bits). Entrada `pixel_values` [1,3,H,W] (H i W múltiples de 14, normalitzada
com ImageNet), sortida `predicted_depth` [1,H,W] (més gran = més a prop).

### `models/lama-512.onnx.1` i `.2` — esborrar coses al mode Ordinador

És **LaMa** («big-lama»), de Samsung AI Center, https://github.com/advimman/lama,
amb llicència **Apache 2.0** (`models/LICENSE-LAMA`). 51 milions de números. El
fitxer és el que publica el projecte IOPaint a GitHub (els pesos originals són
en un servei de fitxers que des d'aquí no s'hi arriba), en format TorchScript:

```
344c77bbcb158f17dd143070d1e789f38a66c04202311ae3a258ef66667a9ea9  big-lama.pt
https://github.com/Sanster/models/releases/download/add_big_lama/big-lama.pt
```

**Canvis respecte de l'original** (la llicència Apache demana dir-ho): la xarxa
es munta peça a peça en ONNX amb una mida fixa de 512 × 512; les
transformades de Fourier de les FourierUnit (rfftn i irfftn) es fan com a
multiplicacions de matrius amb les taules de sinus i cosinus (el motor no sap
fer-les a la gràfica), i l'script comprova abans que donen el mateix que
numpy; la normalització (BatchNorm) es fa com a multiplicar i sumar; els pesos
amb la meitat de precisió, en dos trossos.

Entrades: `foto` [1,3,512,512] de 0 a 1 i `mascara` [1,1,512,512], 1 on s'ha
d'omplir. Sortida: la foto plena, de 0 a 1.

### `models/sd-unet-q8.onnx.1` a `.10`, `sd-vae-enc-q8.onnx` i `sd-vae-dec-q8.onnx` — reconstruir amb Stable Diffusion

És **Stable Diffusion 1.5 Inpainting**, de Runway i Stability AI
(https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-inpainting,
revisió 8a4288a7), la IA que, al mode Ordinador, pot reconstruir el que
s'esborra en lloc d'omplir-ho. 860 milions de números a la UNet i 84 al VAE.

**La llicència és la CreativeML OpenRAIL-M** (`models/LICENSE-SD`, tal com la
publiquen): deixa fer-lo servir, modificar-lo i redistribuir-lo, també per a
coses de pagament, però amb les restriccions d'ús del seu annex A (res
il·legal, ni fer mal a menors, ni enganyar, difamar o assetjar ningú...), que
s'han de passar a qui el fa servir: l'app ho diu en triar-lo, amb l'enllaç a
la llicència.

El projecte només publica els pesos per a PyTorch, a Hugging Face. Es parteix
d'una conversió a ONNX en 32 bits feta amb les eines de sempre (diffusers i
torch.onnx, `conversion/export_diffusion.py` del mateix repositori):

```
https://huggingface.co/JasonYANG170/sd15-inpainting-onnx-fp32
f733b4c88a6e45e88460e00d683a465b546ac7b8c307db4a3b33c49f939a9789  text_encoder/model.onnx
d6abc46fc2bf96e4fca7dff950beaa67646f9bd0bdd93fcf8621ef122ae8feab  unet/model.onnx
df01d68458269b62670c8e287743c2a59f613b21039a5d8937ef2d522c677fe9  unet/model.onnx_data
8912a7e136a1c3ea21699d170a0e98e89608f8eb8213ba27f7e1a2709aebc517  vae_encoder/model.onnx
668fa7d9b511fa5ce87280b4f0b0e5177483de7c3ffea7166b47c2b7284a47f2  vae_decoder/model.onnx
```

(El fitxer SHA256SUMS d'aquella conversió és d'abans i no hi lliga; aquestes
són les empremtes que dona Hugging Face mateix.) **Abans de fer-la servir es
va comprovar que els pesos són els oficials**: `conversio/fes_sd.py --compara`
llegeix els `.safetensors` del projecte (en 16 bits, amb numpy, sense
executar res) i cada pes oficial de la UNet (686), del VAE (108 i 140) i del
codificador de text (196) és exactament un dels de l'ONNX, sense cap de més.

**Canvis** (`conversio/fes_sd.py`): mides fixes (una imatge de 512 × 512) i
es calcula d'avançada tot el que no depèn de la foto (l'optimització
«bàsica» d'onnxruntime), que treu les Constant i ConstantOfShape que la
gràfica no sap fer; es treuen les sumes de taules de zeros que deixava
l'atenció de l'exportació (que, amb les mides fixes, eren pesos: la meitat de
la UNet); el que dona el codificador de text per a la frase buida es desa
dins de la UNet com un pes més, en lloc de l'entrada `encoder_hidden_states`; els pesos grossos es desen amb 8 bits, amb una escala per canal
(de 3,4 GB a 863 MB; el resultat queda a 1,4 nivells de 255 del de 32 bits,
de mitjana dins del forat), i la UNet es parteix en deu trossos.

Entrades de la UNet: `sample` [1,9,64,64] (el latent amb soroll, la màscara i
el latent de la foto amb el forat, en aquest ordre) i `timestep` [1] (float);
sortida `out_sample`
[1,4,64,64], el soroll que hi veu. El VAE: `sample` [1,3,512,512] de −1 a 1 →
`latent_sample` [1,4,64,64] (la mitjana, sense atzar), i al revés; l'escala
0,18215 la posa l'app.

### `models/sam-mira.onnx` i `models/sam-toca.onnx` — tocar l'objecte

És **MobileSAM**, de Chaoning Zhang i altres (Kyung Hee University),
https://github.com/ChaoningZhang/MobileSAM, amb llicència **Apache 2.0**
(`models/LICENSE-MOBILESAM`): la versió petita del Segment Anything de Meta,
que troba el contorn d'un objecte a partir d'un punt. 10 milions de números.
Els pesos són al mateix repositori:

```
6dbb90523a35330fedd7f1d3dfc66f995213d81b29a5ca8108dbcdd4e37d6c2f  weights/mobile_sam.pt
```

**Canvis respecte de l'original** (la llicència Apache demana dir-ho): les dues
xarxes (la que mira la foto, TinyViT, i la que dona el contorn) es munten
peça a peça en ONNX; la normalització (BatchNorm) dins de les convolucions, el
posicional de la imatge calculat d'avançada, el codificador dels punts dins
del graf, i els pesos amb la meitat de precisió.

- `sam-mira.onnx`: entrada [1,3,1024,1024], la foto amb el costat llarg de
  1024, menys la mitjana i partida per la desviació (com SAM), amb zeros on
  no arriba; sortida [1,256,64,64].
- `sam-toca.onnx`: entrades `vist` (la sortida de l'altra), `punts` [1,N,2]
  (en punts de la foto de 1024) i `tipus` [1,N] (1 = és d'aquí, 0 = no n'és,
  −1 = res); sortides `mascares` [1,4,256,256] i `qualitat` [1,4].

### `models/cares-troba.onnx` i `models/cares-arregla.onnx.1` i `.2` — arreglar les cares

| Fitxer | Model | Projecte | Per a què |
|---|---|---|---|
| `cares-troba.onnx` | RetinaFace amb MobileNet 0.25 (1,6 MB) | facexlib, https://github.com/xinntao/facexlib (llicència **MIT**, `models/LICENSE-FACEXLIB`) | troba les cares i cinc punts de cada una |
| `cares-arregla.onnx.1` i `.2` | GFPGAN v1.4 (167 MB, en dos trossos) | GFPGAN, de Tencent ARC, https://github.com/TencentARC/GFPGAN (llicència **Apache 2.0**, `models/LICENSE-GFPGAN`) | torna nítida una cara posada dreta a 512 × 512 |

**Compte amb la llicència de GFPGAN**: és Apache 2.0, però el fitxer de
llicència avisa que una part del codi ve de StyleGAN2, de NVIDIA, la llicència
del qual només permet un ús no comercial. Aquí es fa servir la versió
«clean», que no porta les peces especials de NVIDIA, i la xarxa s'ha tornat a
muntar peça a peça, però els pesos són els entrenats per Tencent sobre aquella
arquitectura. Per a ús personal no hi ha cap problema; si s'ha de fer servir
per a feina pagada, val la pena mirar-ho.

Els originals, amb aquestes empremtes:

```
2979b33ffafda5d74b6948cd7a5b9a7a62f62b949cef24e95fd15d2883a65220  detection_mobilenet0.25_Final.pth  (facexlib v0.1.0)
e2cd4703ab14f4d01fd1383a8a8b266f9a5833dacee8e6a79d3bf21a1b6be5ad  GFPGANv1.4.pth  (GFPGAN v1.3.4)
```

**Canvis respecte dels originals** (la llicència Apache demana dir-ho): la
xarxa de GFPGAN s'ha muntat en ONNX amb la normalització de cada convolució
ja aplicada als pesos, les convolucions modulades de StyleGAN2 fetes com a
multiplicar, convolució normal i normalitzar (dona el mateix amb una sola cara
a la vegada), el soroll fix que porta el fitxer en lloc d'un d'aleatori, i els
pesos desats amb la meitat de precisió. El fitxer es parteix en dos trossos
(GitHub no n'accepta de més de 100 MB) i l'app els ajunta.

Entrades: RetinaFace, la foto en BGR menys (104, 117, 123), amb els costats
múltiples de 32; GFPGAN, la cara alineada amb els cinc punts a la plantilla de
512 de facexlib, en RGB de −1 a 1.

### `models/codeformer-q8.onnx.1` i `.2` — les cares molt malmeses

**CodeFormer** (Shangchen Zhou, Kelvin C. K. Chan, Chongyi Li i Chen Change
Loy, S-Lab de la NTU de Singapur), https://github.com/sczhou/CodeFormer. És la
IA de partida de la targeta «Cares»: va millor que GFPGAN amb les cares molt
borroses, petites o malmeses, i té un control (`weight`, de 0 a 1) entre «més
nítida» i «més semblant» a la foto.

**La llicència és la S-Lab License 1.0** (`models/LICENSE-CODEFORMER`, tal com
la publiquen): **només permet l'ús no comercial**, i qui redistribueix el
model n'ha de portar l'avís de drets i la llicència. La Cambra Fosca és
gratuïta i no comercial; si mai s'hagués de fer servir per a res de pagament,
caldria demanar-ho als autors.

El projecte només publica els pesos en PyTorch (`codeformer.pth`, v0.1.0).
Es parteix de la conversió a ONNX que publica FaceFusion a GitHub, com amb el
color:

```
21710e7ab61c82683576c428e9c1b6fe1ed419586b7b39e394c3449c294b550f  codeformer.onnx  (facefusion-assets, models-3.0.0)
1009e537e0c2a07d4cabce6355f53cb66767cd4b4297ec7a4a64ca4b8a5684b7  codeformer.pth   (CodeFormer v0.1.0, per comparar)
```

Comparats amb el `codeformer.pth` del projecte, els 332 pesos que porten el
mateix nom als dos fitxers són idèntics (la resta, l'exportació els canvia el
nom).

**Canvis** (`conversio/fes_codeformer.py`): es calcula d'avançada el que no
depèn de la cara; la tria del codi del diccionari (TopK i ScatterElements, que
la gràfica no sap fer) es fa amb ArgMax i Gather, que dona exactament el
mateix; `weight` passa de double a float32; només es deixa la sortida de la
cara; els pesos es desen amb 8 bits (de 377 MB a 91; la cara surt a 1 o 2
nivells de 255 de diferència de l'original), i es parteix en dos trossos.

Entrades: la cara alineada com la de GFPGAN (la mateixa plantilla), en RGB de
−1 a 1, i `weight`; sortida, la cara de −1 a 1.

### `models/soroll.onnx` — treure el soroll i el gra

És **SCUNet**, de Kai Zhang i altres (ETH Zuric), https://github.com/cszn/SCUNet,
amb llicència **Apache 2.0** (`models/LICENSE-SCUNET`): la versió per a fotos de
debò, la que treu el soroll, el gra i els quadrets del JPEG sense saber de
quin tipus són (`scunet_color_real_psnr`). 18 milions de números. El fitxer
original és a les versions del projecte KAIR, del mateix autor:

```
fa78899ba2caec9d235a900e91d96c689da71c42029230c2028b00f09f809c2e  scunet_color_real_psnr.pth  (KAIR v1.0)
```

**Canvis respecte de l'original** (la llicència Apache demana dir-ho): la
xarxa s'ha muntat en ONNX amb una mida fixa de 256 × 256, de manera que les
finestres de l'atenció, el seu desplaçament i les màscares surten calculats
d'avançada (el codi original els calcula a cada passada), la màscara amb
−10.000 en lloc de −∞, i els pesos amb la meitat de precisió. L'app fa la foto
per trossos de 256 amb 16 punts de context.

Entrada i sortida: la foto en RGB de 0 a 1, d'1 × 3 × 256 × 256.

**El borrós no té model propi**: es fa amb el model lleuger d'ampliar (el de
dalt), que amplia el tros per 4 i el torna a la seva mida. Es va provar el
**Restormer** de desenfocament (MIT, 26 milions de números) i, amb fotos de
mostra desenfocades a posta, gairebé no hi guanyava res i de vegades s'hi
inventava textures; el model lleuger, usat així, les acostava més a la foto
nítida a totes les proves i no s'ha de baixar res més.

### `models/color.onnx.1`, `.2` i `.3` — posar color a les fotos en blanc i negre

És **DDColor**, de DAMO Academy (Alibaba), https://github.com/piddnad/DDColor,
amb llicència **Apache 2.0** (`models/LICENSE-DDCOLOR`). És la versió grossa
(DDColor-L: un ConvNeXt gran que mira la foto i un descodificador amb cent
«consultes de color» que decideixen els colors), 245 milions de números.

**D'on s'ha tret.** Els pesos del projecte només són a Hugging Face i a
ModelScope, que des d'on es treballa no s'hi arriba. El projecte FaceFusion
(https://github.com/facefusion/facefusion-assets, versió `models-3.0.0`) en
publica una conversió a ONNX, `ddcolor.onnx`, que és la que es fa servir. Té
els noms de les peces del codi original (`encoder.arch.stages...`,
`decoder.color_decoder...`) i, provada amb fotos de mostra, acoloreix com
diu el projecte. FaceFusion no diu de quina de les versions grosses és (la
«modelscope», que és la que el projecte recomana, o la del paper). El
fitxer, amb aquesta empremta (i el CRC32 `cab3b659` que publica FaceFusion):

```
dd6156f056d0690891ef35f9ee87176d4d976ab19bbd36e57d18e841e064d797  ddcolor.onnx
```

**Canvis respecte de l'original** (la llicència Apache demana dir-ho): els
pesos es desen amb 8 bits i una escala per canal (DequantizeLinear), de 980 MB
a 237, i el fitxer es parteix en tres trossos (GitHub no n'accepta de més de
100 MB), que l'app ajunta. El resultat canvia menys d'un nivell sobre 255 de
mitjana.

Entrada: la foto en grisos (la mateixa grisor als tres canals), de 0 a 1, de
N × N; l'app fa servir 256 (mode Mòbil) o 384 (mode Ordinador). Sortida: els
canals a i b de l'espai Lab a la mateixa mida, que l'app fa grans i ajunta amb
la claredat (L) de la foto.

### `models/ratllades.onnx` — trobar les ratllades d'una foto vella

És la xarxa que troba les ratllades, els plecs i les taques del projecte
**Bringing Old Photos Back to Life**, de Microsoft
(https://github.com/microsoft/Bringing-Old-Photos-Back-to-Life). Llicència
**MIT**: és a `models/LICENSE-RATLLADES`, tal com la publiquen. L'original és
`checkpoints/detection/FT_Epoch_latest.pt`, dins de `global_checkpoints.zip`
de la seva versió v1.0, amb aquestes empremtes:

```
3ff4c52a3a65d71e458ff24b1d7339b326d216ef793c2027761e11efb30f7882  global_checkpoints.zip
b2d7ab04e9b3885c6b1991bb7a0b823129dd6e3ac078a9fd059ebd2a7ba59a95  FT_Epoch_latest.pt
```

Aquell fitxer fa 451 MB perquè porta també el que es fa servir per entrenar;
la xarxa en si són 37,6 milions de números, i aquí es desen amb la meitat de
precisió (75 MB). Entrada: la foto en grisos, de −1 a 1, amb el costat curt de
256; sortida: la probabilitat de ratllada de cada punt (es talla a 0,4, com al
projecte). Troba sobretot les ratllades clares, que són les típiques; les
fosques, gairebé no.

### `models/u2netp.onnx` i `models/birefnet-512-q8.onnx.1..3` — treure el fons

| Fitxer | Model | Projecte | Per a què |
|---|---|---|---|
| `u2netp.onnx` | U²-Net petit (4,4 MB) | https://github.com/xuebinqin/U-2-Net | el mode **Mòbil** |
| `birefnet-512-q8.onnx.1..3` | BiRefNet general, 512 (230 MB) | https://github.com/ZhengPeng7/BiRefNet | el mode **Ordinador** |
| ~~`isnet-fp16.onnx`~~ | IS-Net general (86 MB) | https://github.com/xuebinqin/DIS | el mode Ordinador fins al BiRefNet (encara és a R2, però l'app ja no el fa servir) |

**BiRefNet** és de Peng Zheng i altres, amb llicència **MIT** (és a
`models/LICENSE-BIREFNET`, tal com la publiquen). Retalla molt millor que
l'IS-Net les vores fines: els cabells, el pèl d'un animal. L'original és l'ONNX
que publica el mateix projecte a GitHub, la versió entrenada a 512 × 512:

```
18b64a270d3abe7d36e665500c3f24136bcaf7616771b4cb21c6e8c57fec7237  BiRefNet-general-resolution_512x512-fp16-epoch_216.onnx
```

(https://github.com/ZhengPeng7/BiRefNet/releases/download/v1/). La de 1024
punts va una mica millor, però mentre treballa necessita uns 6 GB de memòria,
i un navegador no en pot fer servir tants; la de 512, menys de 2. Comparades
sobre fotos de mostra (un gat, una persona, una tassa), la de 512 i la de 1024
gairebé no es distingeixen, i totes dues retallen el pèl del gat molt millor
que l'IS-Net. La de «matting» (feta per als cabells) talla els cossos i no
sap fer objectes: no serveix per a tot.

`conversio/fes_birefnet.py` el prepara: calcula d'avançada les peces que només
fan mides (hi havia Mod i Sum, que la gràfica no sap fer; les Sum es tornen
sumes de dues en dues), hi afegeix la sigmoide al final (l'original dona el
resultat sense passar-lo de 0 a 1), desa els pesos amb 8 bits (de 930 MB a
230; comparat amb els pesos sencers, el 0,2% dels punts canvia de costat, tots
a la vora) i el parteix en tres trossos. Entrada: la foto de 512 × 512, com la
del U²-Net (mitjana i desviació d'ImageNet).

L'U²-Net i l'IS-Net són de Xuebin Qin i altres, amb llicència **Apache 2.0**: és a
`models/LICENSE-U2NET` i `models/LICENSE-ISNET`, tal com la publiquen. Els
originals en format ONNX són els que publica el projecte rembg (Daniel Gatis,
llicència MIT) a https://github.com/danielgatis/rembg/releases/tag/v0.0.0, amb
aquestes empremtes:

```
309c8469258dda742793dce0ebea8e6dd393174f89934733ecc8b14c76f4ddd8  u2netp.onnx
60920e99c45464f2ba57bee2ad08c919a52bbf852739e96947fbb4358c0d964a  isnet-general-use.onnx
```

**Canvis respecte dels originals** (la llicència Apache demana dir-ho): a tots
dos s'hi ha deixat només la primera sortida, que és la que es fa servir; i a
l'IS-Net els pesos es desen amb la meitat de precisió (float16) i es tornen a
fer normals en carregar-lo, perquè el fitxer passi de 178 MB a 86 MB. El
resultat canvia menys d'una mil·lèsima.

L'entrada és la foto reduïda a 320 × 320 (U²-Net), 512 × 512 (BiRefNet) o 1024 × 1024 (IS-Net),
dividida pel punt més clar i amb la mitjana i la desviació de cada model, com
fa rembg. La sortida diu, per a cada punt, si és del davant (1) o del fons (0).

### `ort/` — el motor

**ONNX Runtime Web** 1.31.1, de Microsoft (paquet `onnxruntime-web` de npm).
Llicència **MIT**: és a `ort/LICENSE`, tal com la publiquen. N'hi ha dues
versions, i cada aparell en baixa només una:

| Fitxers | Quan |
|---|---|
| `ort.webgpu.min.js` + `ort-wasm-simd-threaded.asyncify.*` (29 MB) | l'aparell pot fer servir la gràfica (WebGPU) |
| `ort.wasm.min.js` + `ort-wasm-simd-threaded.*` (15 MB) | no pot: va amb el processador |

## Com es tornen a fer els models

Els `.onnx` no els ha fet ningú a mà: surten dels `.pth` originals amb els dos
scripts de `conversio/`, que **no necessiten PyTorch** (només `onnx` i
`numpy`). `llegeix_pth.py` llegeix el fitxer de PyTorch sense executar res del
que porta a dins (només accepta números), i `fes_onnx.py` construeix les dues
xarxes peça a peça, igual que les defineix el projecte original.

Una diferència a posta: el model lleuger original fa servir una peça (PRelu)
que el motor no sap fer anar a la gràfica, i cada una anava al processador i
tornava. Aquí es fa amb peces equivalents (ReLU, multiplicar i sumar), que dona
el mateix resultat (diferència de 0,0000015) i va bé a la gràfica. Per això el
fitxer es diu `-v2`: el primer, amb PRelu, ja no hi és.

```
pip install onnx numpy
python conversio/fes_onnx.py <carpeta amb els dos .pth> models
```

MI-GAN surt de `conversio/fes_migan.py`. Aquell fitxer de PyTorch porta el
model escrit a dins en una mena de Python: l'script **el llegeix però no
l'executa mai** (el desmunta com un text) i tradueix cada operació a la peça
ONNX que li correspon; si en troba una que no coneix, s'atura. Només hi surten
peces que la gràfica sap fer anar.

```
python conversio/fes_migan.py migan_traced.pt models/migan-512.onnx
```

Els de tocar l'objecte surten de `conversio/fes_sam.py`:

```
python conversio/fes_sam.py mobile_sam.pt models
```

LaMa surt de `conversio/fes_lama.py`, que en llegeix només els pesos (amb
el lector de `fes_migan.py`, sense executar res del codi que porta) i la munta
amb les transformades fetes amb matrius:

```
python conversio/fes_lama.py big-lama.pt models
```

El del soroll surt de `conversio/fes_soroll.py`, que llegeix el fitxer
original (sense executar res) i munta la xarxa peça a peça, amb la mida de tros
fixa:

```
python conversio/fes_soroll.py scunet_color_real_psnr.pth models/soroll.onnx 256
```

El del color surt de `conversio/fes_color.py`, que parteix del
`ddcolor.onnx` de FaceFusion (en comprova el CRC32), en desa els pesos amb 8
bits i el parteix en trossos:

```
python conversio/fes_color.py ddcolor.onnx models
```

Els de les cares surten de `conversio/fes_cares.py`, que llegeix els dos
fitxers originals (del format antic de PyTorch, sense executar res):

```
python conversio/fes_cares.py <carpeta amb els dos .pth> models
```

El de les ratllades surt de `conversio/fes_ratllades.py`, que llegeix el
fitxer original (del format antic de PyTorch, sense executar res) i munta la
xarxa peça a peça:

```
python conversio/fes_ratllades.py FT_Epoch_latest.pt models/ratllades.onnx
```

Els de treure el fons surten de `conversio/fes_fons.py`, a partir dels dos
originals de rembg:

```
python conversio/fes_fons.py <carpeta amb u2netp.onnx i isnet-general-use.onnx> models
```
