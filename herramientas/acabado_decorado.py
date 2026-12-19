#!/usr/bin/env python3
"""Acabado común de decorados (19/12/2026): deja un fondo generado por IA con el mismo grano, color y profundidad
que el resto del estudio, para que fondo y personajes se vean como una sola escena.

Uso: python3 herramientas/acabado_decorado.py ENTRADA.png SALIDA.png [--grano 6] [--viñeta 0.28] [--desenfoque 0.35]
Salida: JPG (fotos, ~0,7 MB) o PNG vertical 1620x2880 (el motor lo pinta a pantalla completa; el zoom de cámara hasta ~1,8x no pixela).
"""
import argparse
import sys

import cv2
import numpy as np

ANCHO, ALTO = 1620, 2880


def _cubrir(im):
    h, w = im.shape[:2]
    k = max(ANCHO / w, ALTO / h)
    im = cv2.resize(im, (int(round(w * k)), int(round(h * k))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    h, w = im.shape[:2]
    x, y = (w - ANCHO) // 2, (h - ALTO) // 2
    return np.ascontiguousarray(im[y:y + ALTO, x:x + ANCHO])


def acabar(im, grano=6.0, vineta=0.28, desenfoque=0.35):
    im = _cubrir(im)
    # color: tono cálido suave y algo de contraste (LUT en uint8)
    xs = np.arange(256, dtype=np.float32) / 255.0
    curva = np.clip(0.5 + (xs - 0.5) * 1.06, 0, 1) * 255
    b = np.clip(curva * 0.97, 0, 255).astype(np.uint8)
    g = curva.astype(np.uint8)
    r = np.clip(curva * 1.03, 0, 255).astype(np.uint8)
    im = cv2.merge([cv2.LUT(im[:, :, 0], b), cv2.LUT(im[:, :, 1], g), cv2.LUT(im[:, :, 2], r)])
    # profundidad: desenfoque creciente hacia los bordes superior e inferior (se calcula a cuarto de tamaño)
    if desenfoque > 0:
        pq = cv2.resize(im, (ANCHO // 4, ALTO // 4), interpolation=cv2.INTER_AREA)
        pq = cv2.GaussianBlur(pq, (0, 0), 6)
        bl = cv2.resize(pq, (ANCHO, ALTO), interpolation=cv2.INTER_CUBIC)
        y = np.abs(np.linspace(-1, 1, ALTO, dtype=np.float32))
        m = np.clip((y - 0.55) / 0.45, 0, 1) * desenfoque
        m8 = np.repeat((m * 255).astype(np.uint8)[:, None], ANCHO, axis=1)
        a = cv2.merge([m8, m8, m8])
        im = cv2.addWeighted(cv2.multiply(im, 255 - a, scale=1 / 255), 1, cv2.multiply(bl, a, scale=1 / 255), 1, 0)
    # viñeta
    if vineta > 0:
        yy = np.linspace(-1, 1, ALTO, dtype=np.float32)[:, None]
        xx = np.linspace(-1, 1, ANCHO, dtype=np.float32)[None, :]
        v = 1 - vineta * np.clip((xx ** 2 + yy ** 2) / 2, 0, 1)
        v8 = np.clip(v * 255, 0, 255).astype(np.uint8)
        im = cv2.multiply(im, cv2.merge([v8, v8, v8]), scale=1 / 255)
    # grano fino (semilla fija: el mismo grano en todos los decorados)
    if grano > 0:
        rng = np.random.default_rng(1912)
        ruido = rng.normal(128, grano, (ALTO // 2, ANCHO // 2)).clip(0, 255).astype(np.uint8)
        ruido = cv2.resize(ruido, (ANCHO, ALTO), interpolation=cv2.INTER_LINEAR)
        im = np.clip(im.astype(np.int16) + (ruido.astype(np.int16) - 128)[:, :, None], 0, 255).astype(np.uint8)
    return im


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("entrada")
    p.add_argument("salida")
    p.add_argument("--grano", type=float, default=6.0)
    p.add_argument("--viñeta", dest="vineta", type=float, default=0.28)
    p.add_argument("--desenfoque", type=float, default=0.35)
    a = p.parse_args(argv)
    im = cv2.imread(a.entrada, cv2.IMREAD_COLOR)
    if im is None:
        print("No se puede leer", a.entrada, file=sys.stderr)
        return 1
    par = [cv2.IMWRITE_JPEG_QUALITY, 92] if a.salida.lower().endswith((".jpg", ".jpeg")) else [cv2.IMWRITE_PNG_COMPRESSION, 3]
    cv2.imwrite(a.salida, acabar(im, a.grano, a.vineta, a.desenfoque), par)
    print("OK", a.salida)
    return 0


if __name__ == "__main__":
    sys.exit(main())
