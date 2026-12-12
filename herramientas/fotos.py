"""Prepara fotos de joyas para el catálogo: corrige luz/color, recorta cuadrado y guarda
img3/<nombre>.webp (1100 px) y img3/t/<nombre>.webp (miniatura 420 px).

uso:
  python3 fotos.py <foto.jpg|.heic> <nombre> [--caja x0,y0,x1,y1] [--cy 0.5] [--detalle cx,cy,lado] [--suave]

  --caja     recorte en fracciones de la foto (0 a 1); se ajusta a cuadrado.
  --cy       sin --caja: cuadrado del ancho completo centrado a esa altura (0 arriba, 1 abajo). Por defecto 0.5.
  --detalle  además guarda img3/<nombre>_d.webp: acercamiento centrado en (cx,cy) con ese lado, en fracciones del ancho.
  --suave    menos contraste y saturación (para fotos al sol o con mucha luz).
Las rutas de salida son relativas a la raíz del repositorio (la carpeta que contiene img3/).
Dependencias: pip install --break-system-packages numpy opencv-python-headless pillow pillow-heif
"""
import sys, os, argparse
import numpy as np, cv2
from PIL import Image, ImageOps

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def abrir(ruta):
    if ruta.lower().endswith(('.heic', '.heif')) or open(ruta, 'rb').read(12)[4:12] in (b'ftypheic', b'ftypmif1', b'ftypheix'):
        from pillow_heif import register_heif_opener
        register_heif_opener()
    im = ImageOps.exif_transpose(Image.open(ruta)).convert('RGB')
    im.thumbnail((1800, 1800), Image.LANCZOS)
    return im


def tono(im, clip=1.1, sat=1.05):
    img = np.asarray(im).astype(np.float32) / 255.0
    lum = img @ np.array([0.299, 0.587, 0.114], np.float32)
    med = float(np.median(lum))
    gamma = np.clip(np.log(0.56) / np.log(max(med, 0.05)), 0.72, 1.15)
    img = img ** gamma
    lab = cv2.cvtColor((img * 255).astype(np.uint8), cv2.COLOR_RGB2LAB)
    L = cv2.createCLAHE(clipLimit=clip, tileGridSize=(8, 8)).apply(lab[:, :, 0]).astype(np.float32) / 255.0
    hi = L > 0.86
    L[hi] = 0.86 + (L[hi] - 0.86) * 0.55
    lab[:, :, 0] = np.clip(L * 255, 0, 255).astype(np.uint8)
    lab = lab.astype(np.float32)
    lab[:, :, 1:] = (lab[:, :, 1:] - 128) * sat + 128
    out = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB)
    blur = cv2.GaussianBlur(out, (0, 0), 1.3)
    return Image.fromarray(cv2.addWeighted(out, 1.45, blur, -0.45, 0))


def cuadrado(w, h, caja=None, cy=0.5):
    if caja:
        x0, y0, x1, y1 = caja[0] * w, caja[1] * h, caja[2] * w, caja[3] * h
        s = max(x1 - x0, y1 - y0); cx, cyp = (x0 + x1) / 2, (y0 + y1) / 2
    else:
        s = min(w, h); cx, cyp = w / 2, cy * h
    s = min(s, w, h)
    x0 = int(min(max(cx - s / 2, 0), w - s)); y0 = int(min(max(cyp - s / 2, 0), h - s))
    return (x0, y0, x0 + int(s), y0 + int(s))


def main():
    a = argparse.ArgumentParser()
    a.add_argument('foto'); a.add_argument('nombre')
    a.add_argument('--caja'); a.add_argument('--cy', type=float, default=0.5)
    a.add_argument('--detalle'); a.add_argument('--suave', action='store_true')
    o = a.parse_args()
    im = abrir(o.foto); w, h = im.size
    fg = tono(im, 1.0 if o.suave else 1.1, 1.0 if o.suave else 1.05)
    caja = [float(v) for v in o.caja.split(',')] if o.caja else None
    out = fg.crop(cuadrado(w, h, caja, o.cy)).resize((1100, 1100), Image.LANCZOS)
    os.makedirs(os.path.join(RAIZ, 'img3', 't'), exist_ok=True)
    out.save(os.path.join(RAIZ, 'img3', o.nombre + '.webp'), quality=84, method=4)
    out.resize((420, 420), Image.LANCZOS).save(os.path.join(RAIZ, 'img3', 't', o.nombre + '.webp'), quality=80, method=4)
    hechos = ['img3/%s.webp' % o.nombre, 'img3/t/%s.webp' % o.nombre]
    if o.detalle:
        cx, cy, lado = [float(v) for v in o.detalle.split(',')]
        s = lado * w; x0 = int(min(max(cx * w - s / 2, 0), w - s)); y0 = int(min(max(cy * h - s / 2, 0), h - s))
        fg.crop((x0, y0, x0 + int(s), y0 + int(s))).resize((1100, 1100), Image.LANCZOS).save(os.path.join(RAIZ, 'img3', o.nombre + '_d.webp'), quality=84, method=4)
        hechos.append('img3/%s_d.webp' % o.nombre)
    print('\n'.join(hechos))


if __name__ == '__main__':
    main()
