#!/usr/bin/env python3
"""Genera un tablero de retro (.excalidraw) a partir de un JSON de configuración.

Uso:
    python3 generar_retro.py config.json "19.12.2026 · Retro.excalidraw"

El archivo resultante se abre en https://excalidraw.com (Menú → Abrir) y se
comparte con «Live collaboration». Nadie necesita cuenta.

Configuración (JSON):
{
  "fecha": "19.12.2026",
  "tematica": "Cocina",
  "emoji": "🍳",
  "subtitulo_bien": "¿Qué repetimos? La receta que hay que guardar.",
  "subtitulo_mejorar": "¿Qué nos frenó o nos molestó? Lo que se quemó.",
  "reto_memes": "Reto: el meme del sprint. ...",          (opcional)
  "juego": {
    "titulo": "🍲 ¿Qué plato serías?",
    "reglas": "5 minutos. Pon un sticky con tu nombre ...",
    "opciones": [
      {"nombre": "Paella", "frase": "Lo junto todo ...", "emoji": "🥘",
       "imagen": "/ruta/opcional/paella.jpg"}
    ]
  },
  "bingo": ["16 casillas", "..."],
  "equipo": ["Nombre 1", "Nombre 2"],
  "spotify": "https://open.spotify.com/playlist/...",       (opcional)
  "creditos": "Imágenes: Wikimedia Commons, CC BY-SA ..."   (opcional)
}
"""

import base64
import json
import mimetypes
import os
import random
import struct
import sys
import textwrap
import time
import uuid

FONT = 6  # Nunito en excalidraw.com (si no existe, Excalidraw usa la fuente por defecto)
NOW = int(time.time() * 1000)

# Paleta (colores de la paleta estándar de Excalidraw)
INK = "#1e1e1e"
MUTED = "#495057"
BG_HEADER = "#f8f9fa"
BG_MEMES = "#fff9db"
BG_BIEN = "#ebfbee"
BG_MEJORAR = "#fff4e6"
BG_ACCIONES = "#f3f0ff"
BG_JUEGO = "#e7f5ff"
BG_BINGO = "#fff0f6"
BG_CELDA = "#ffffff"
STICKY_BIEN = "#b2f2bb"
STICKY_MEJORAR = "#ffd8a8"
STICKY_ACCIONES = "#d0bfff"
STROKE_SECTION = "#ced4da"

elements = []
files = {}


def _id():
    return uuid.uuid4().hex[:20]


def _base(kind, x, y, w, h, **kw):
    el = {
        "id": _id(),
        "type": kind,
        "x": x,
        "y": y,
        "width": w,
        "height": h,
        "angle": 0,
        "strokeColor": kw.get("stroke", INK),
        "backgroundColor": kw.get("bg", "transparent"),
        "fillStyle": "solid",
        "strokeWidth": kw.get("strokeWidth", 1),
        "strokeStyle": kw.get("strokeStyle", "solid"),
        "roughness": kw.get("roughness", 0),
        "opacity": 100,
        "groupIds": kw.get("groupIds", []),
        "frameId": None,
        "roundness": kw.get("roundness", None),
        "seed": random.randint(1, 2 ** 31 - 1),
        "version": 1,
        "versionNonce": random.randint(1, 2 ** 31 - 1),
        "isDeleted": False,
        "boundElements": None,
        "updated": NOW,
        "link": kw.get("link", None),
        "locked": kw.get("locked", False),
    }
    return el


def rect(x, y, w, h, bg="transparent", stroke=STROKE_SECTION, locked=True, radius=True, **kw):
    el = _base("rectangle", x, y, w, h, bg=bg, stroke=stroke, locked=locked,
               roundness={"type": 3} if radius else None, **kw)
    elements.append(el)
    return el


def _wrap(text, size, max_width):
    if not max_width:
        return text
    chars = max(8, int(max_width / (size * 0.52)))
    out = []
    for para in text.split("\n"):
        out.extend(textwrap.wrap(para, chars) or [""])
    return "\n".join(out)


def text(x, y, value, size=20, color=INK, max_width=None, locked=True, align="left", link=None):
    value = _wrap(value, size, max_width)
    lines = value.split("\n")
    w = max(len(l) for l in lines) * size * 0.55
    if max_width:
        w = min(w, max_width)
    h = len(lines) * size * 1.25
    if align == "center" and max_width:
        x = x + (max_width - w) / 2
    el = _base("text", x, y, w, h, stroke=color, locked=locked, link=link)
    el.update({
        "text": value,
        "originalText": value,
        "fontSize": size,
        "fontFamily": FONT,
        "textAlign": align,
        "verticalAlign": "top",
        "containerId": None,
        "lineHeight": 1.25,
        "autoResize": True,
    })
    elements.append(el)
    return el, h


def _image_size(path):
    """Devuelve (ancho, alto) de PNG/JPEG/GIF/WebP sin dependencias externas."""
    with open(path, "rb") as f:
        head = f.read(32)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", head[16:24])
        if head[:6] in (b"GIF87a", b"GIF89a"):
            return struct.unpack("<HH", head[6:10])
        if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
            f.seek(12)
            chunk = f.read(4)
            data = f.read(26)
            if chunk == b"VP8 ":
                w, h = struct.unpack("<HH", data[14:18])
                return w & 0x3FFF, h & 0x3FFF
            if chunk == b"VP8L":
                b = data[5:9]
                w = 1 + (((b[1] & 0x3F) << 8) | b[0])
                h = 1 + (((b[3] & 0xF) << 10) | (b[2] << 2) | ((b[1] & 0xC0) >> 6))
                return w, h
            if chunk == b"VP8X":
                w = 1 + int.from_bytes(data[8:11], "little")
                h = 1 + int.from_bytes(data[11:14], "little")
                return w, h
        if head[:2] == b"\xff\xd8":
            f.seek(2)
            while True:
                marker = f.read(2)
                if len(marker) < 2 or marker[0] != 0xFF:
                    break
                length = struct.unpack(">H", f.read(2))[0]
                if marker[1] in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                    f.read(1)
                    h, w = struct.unpack(">HH", f.read(4))
                    return w, h
                f.seek(length - 2, 1)
    return None


def image(path, x, y, box_w, box_h):
    """Inserta una imagen encajada (contain) en la caja. Devuelve True si pudo."""
    if not path or not os.path.isfile(path):
        return False
    size = _image_size(path)
    if not size:
        return False
    iw, ih = size
    scale = min(box_w / iw, box_h / ih)
    w, h = iw * scale, ih * scale
    mime = mimetypes.guess_type(path)[0] or "image/png"
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode("ascii")
    file_id = uuid.uuid4().hex
    files[file_id] = {
        "mimeType": mime,
        "id": file_id,
        "dataURL": "data:%s;base64,%s" % (mime, data),
        "created": NOW,
        "lastRetrieved": NOW,
    }
    el = _base("image", x + (box_w - w) / 2, y + (box_h - h) / 2, w, h, locked=True,
               stroke="transparent")
    el.update({"fileId": file_id, "status": "saved", "scale": [1, 1], "crop": None})
    elements.append(el)
    return True


def sticky(x, y, color, size=170):
    # Sin bloquear: el equipo hace doble clic para escribir y Alt+arrastrar para duplicar.
    return rect(x, y, size, size, bg=color, stroke=color, locked=False, roughness=1)


def build(cfg):
    fecha = cfg["fecha"]
    tematica = cfg["tematica"]
    emoji = cfg.get("emoji", "")
    W = 3000
    M = 64

    # ── Cabecera ──────────────────────────────────────────────
    rect(M, 40, W - 2 * M, 190, bg=BG_HEADER)
    text(M + 32, 60, "%s · RETRO DE EQUIPO" % fecha, size=20, color=MUTED)
    text(M + 32, 92, "Retro rápida · Edición %s %s" % (tematica, emoji), size=56)
    text(M + 32, 170,
         "30 minutos: 2 bienvenida · 5 %s · 4 escribir · 3 votar · 12 hablar de lo más votado · 4 acciones. "
         "Una acción, un responsable. Los memes y el bingo, durante todo el rato."
         % cfg["juego"]["titulo"].split(" ", 1)[-1],
         size=22, color=MUTED, max_width=W - 2 * M - 64)

    # ── Zona de memes (SIEMPRE la primera sección) ───────────
    my = 260
    rect(M, my, W - 2 * M, 900, bg=BG_MEMES)
    text(M + 32, my + 28, "😂 Zona de memes", size=40)
    text(M + 32, my + 90,
         "Pega aquí memes, GIFs y emojis sobre el sprint. Cuanto más absurdo, mejor. "
         "Ctrl/Cmd+V o arrastra la imagen.", size=22, color=MUTED, max_width=1800)
    text(M + 32, my + 130,
         cfg.get("reto_memes", "Reto: el meme del sprint. Elige uno y pégalo aquí mientras se escribe."),
         size=22, color=MUTED, max_width=1800)

    # ── Tres columnas ─────────────────────────────────────────
    cy = 1220
    ch = 1100
    cw = 400
    cols = [
        ("🟢 Ha ido bien", cfg.get("subtitulo_bien", "¿Qué repetimos?"), BG_BIEN, STICKY_BIEN, "⭐"),
        ("🟠 Hay que mejorar", cfg.get("subtitulo_mejorar", "¿Qué nos frenó o nos molestó?"),
         BG_MEJORAR, STICKY_MEJORAR, "⭐"),
        ("🟣 Acciones", "Acciones: 1 acción, 1 responsable", BG_ACCIONES, STICKY_ACCIONES, None),
    ]
    for i, (titulo, sub, bg, st, voto) in enumerate(cols):
        x = M + i * (cw + 60)
        rect(x, cy, cw, ch, bg=bg)
        text(x + 24, cy + 24, titulo, size=32)
        _, h = text(x + 24, cy + 72, sub, size=18, color=MUTED, max_width=cw - 48)
        yy = cy + 72 + h + 12
        if voto:
            _, h = text(x + 24, yy, "⭐ 3 votos por persona. Copia una estrella (Alt+arrastrar) y suéltala en el sticky:",
                        size=16, color=MUTED, max_width=cw - 48)
            yy += h + 8
            for k in range(3):
                text(x + 24 + k * 48, yy, voto, size=32, locked=False)
            yy += 56
        else:
            _, h = text(x + 24, yy,
                        "🗳️ Vota con emoji (3 por persona), Alt+arrastrar para copiarlo:\n"
                        "🚀 La hacemos ya  ⏳ Más adelante  ❌ Descartar",
                        size=16, color=MUTED, max_width=cw - 48)
            yy += h + 8
            for k, e in enumerate(["🚀", "⏳", "❌"]):
                text(x + 24 + k * 48, yy, e, size=32, locked=False)
            yy += 56
            _, h = text(x + 24, yy, "Formato:\n✅ Acción: …\n👤 Responsable: …", size=16, color=MUTED,
                        max_width=cw - 48)
            yy += h + 8
        _, h = text(x + 24, yy, "Doble clic en un sticky para escribir. Alt+arrastrar para hacer otro.",
                    size=14, color=MUTED, max_width=cw - 48)
        yy += h + 16
        # Stickies vacíos en cuadrícula 2 × n
        s = 170
        gap = (cw - 2 * s) / 3
        row = 0
        while yy + s <= cy + ch - 20 and row < 4:
            for c in range(2):
                sticky(x + gap + c * (s + gap), yy, st, s)
            yy += s + 20
            row += 1

    # ── Juego estrella ────────────────────────────────────────
    juego = cfg["juego"]
    gx = M + 3 * (cw + 60)
    gw = W - M - gx
    rect(gx, cy, gw, ch, bg=BG_JUEGO)
    text(gx + 32, cy + 24, juego["titulo"], size=40)
    text(gx + 32, cy + 84, juego.get("reglas", ""), size=20, color=MUTED, max_width=gw - 64)
    ops = juego["opciones"][:8]
    bw, bh = 330, 440
    ncol = 4
    bgap = (gw - 64 - ncol * bw) / (ncol - 1)
    top = cy + 170
    for i, op in enumerate(ops):
        r, c = divmod(i, ncol)
        bx = gx + 32 + c * (bw + bgap)
        by = top + r * (bh + 24)
        rect(bx, by, bw, bh, bg="#ffffff")
        if not image(op.get("imagen"), bx + 16, by + 16, 298, 200):
            text(bx + 16, by + 60, op.get("emoji", "❓"), size=96, max_width=298, align="center")
        _, h = text(bx + 16, by + 232, op["nombre"], size=26, max_width=298)
        text(bx + 16, by + 232 + h + 8, op.get("frase", ""), size=17, color=MUTED, max_width=298)
    if cfg.get("creditos"):
        text(gx, cy + ch + 12, cfg["creditos"], size=12, color=MUTED, max_width=gw)

    # ── Bingo ─────────────────────────────────────────────────
    by0 = cy + ch + 80
    cell_w, cell_h, cgap = 300, 160, 16
    bingo_w = 4 * cell_w + 3 * cgap + 64
    bingo_h = 4 * cell_h + 3 * cgap + 190
    rect(M, by0, bingo_w, bingo_h, bg=BG_BINGO)
    text(M + 32, by0 + 24, "🎯 Bingo de %s" % tematica, size=36)
    text(M + 32, by0 + 80,
         "Pega un meme, GIF o emoji en cada casilla que te haya pasado este sprint. "
         "Gana quien complete una línea (fila, columna o diagonal) y grita BINGO.",
         size=18, color=MUTED, max_width=bingo_w - 64)
    casillas = list(cfg["bingo"])[:16]
    if not any("Entregado a tiempo" in c for c in casillas):
        casillas[-1:] = ["🎉 Entregado a tiempo"]
    random.shuffle(casillas)
    for i, cas in enumerate(casillas):
        r, c = divmod(i, 4)
        x = M + 32 + c * (cell_w + cgap)
        y = by0 + 150 + r * (cell_h + cgap)
        rect(x, y, cell_w, cell_h, bg=BG_CELDA)
        text(x + 16, y + 16, cas, size=19, max_width=cell_w - 32)

    # ── Música ────────────────────────────────────────────────
    sx = M + bingo_w + 60
    sw = W - M - sx
    rect(sx, by0, sw, 220, bg=BG_HEADER)
    text(sx + 32, by0 + 24, "🎵 Música de la retro", size=32)
    if cfg.get("spotify"):
        text(sx + 32, by0 + 84, "▶ Abrir en Spotify (selecciona este texto y pulsa el icono de enlace)",
             size=20, link=cfg["spotify"], max_width=sw - 64)
    else:
        text(sx + 32, by0 + 84, "Pega aquí el enlace de la playlist del sprint.", size=20, color=MUTED,
             max_width=sw - 64)
    text(sx + 32, by0 + 150, "Quien facilita pone la música desde su ordenador al compartir pantalla.",
         size=16, color=MUTED, max_width=sw - 64)

    # ── Turnos ────────────────────────────────────────────────
    ty = by0 + 260
    equipo = list(cfg.get("equipo", []))
    th = max(300, 150 + 34 * len(equipo))
    rect(sx, ty, sw, th, bg=BG_HEADER)
    text(sx + 32, ty + 24, "🎲 Who is next?", size=32)
    if equipo:
        orden = equipo[:]
        random.shuffle(orden)
        text(sx + 32, ty + 80, "Orden de turnos (sorteado al crear la retro):", size=18, color=MUTED)
        text(sx + 32, ty + 116, "\n".join("%d. %s" % (i + 1, n) for i, n in enumerate(orden)), size=22)
    else:
        text(sx + 32, ty + 80, "Escribe aquí el orden de turnos.", size=18, color=MUTED)

    return {
        "type": "excalidraw",
        "version": 2,
        "source": "https://excalidraw.com",
        "elements": elements,
        "appState": {"gridSize": None, "viewBackgroundColor": "#ffffff"},
        "files": files,
    }


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    with open(sys.argv[1], encoding="utf-8") as f:
        cfg = json.load(f)
    for key in ("fecha", "tematica", "juego", "bingo"):
        if key not in cfg:
            sys.exit("Falta «%s» en la configuración." % key)
    if len(cfg["bingo"]) != 16:
        sys.exit("El bingo necesita exactamente 16 casillas (hay %d)." % len(cfg["bingo"]))
    scene = build(cfg)
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump(scene, f, ensure_ascii=False)
    print("OK · %d elementos · %d imágenes → %s" % (len(scene["elements"]), len(scene["files"]), sys.argv[2]))


if __name__ == "__main__":
    main()
