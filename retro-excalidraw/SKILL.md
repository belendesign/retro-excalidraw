---
name: retro-excalidraw
description: Crea el tablero de la retro de fin de sprint como archivo de Excalidraw (.excalidraw), con plantilla fija (zona de memes, Ha ido bien / Hay que mejorar / Acciones, votos con emoji, juego estrella temático con imágenes, bingo, música y orden de turnos) y una temática nueva cada vez. El equipo lo abre en excalidraw.com y colabora en vivo sin cuenta. Úsalo cuando pidan "crear la retro", "tablero de retro", "preparar la retro del sprint" o "nueva retro".
---

# Retro en Excalidraw

Cada retro es **un archivo nuevo** llamado `DD.MM.AAAA · Retro.excalidraw`. El equipo no tiene cuenta de Figma ni de
ninguna otra pizarra: abre el archivo en **excalidraw.com**, que es gratis y no pide registro, y comparte el enlace de
colaboración en vivo. Quien usa esta skill no es desarrollador: **nunca le pidas que use la terminal**. Los scripts
los ejecutas tú.

## Paso 0 · Registro del equipo

Busca un archivo `retros-registro.md` en la carpeta de trabajo o en el conocimiento del proyecto.

- **Si existe**, léelo: contiene la lista del equipo y las retros anteriores (fecha y temática).
- **Si no existe** (primera vez): pide la lista de personas del equipo, la fecha de la última retro y las temáticas
  ya usadas, si las hay. Después crea el registro con este formato:

```markdown
# Retros del equipo
Equipo: Nombre 1, Nombre 2, …
Playlist: (enlace de Spotify opcional)

| Fecha | Temática y juego |
|---|---|
```

Si no puedes guardar archivos de forma persistente (por ejemplo, en un chat de claude.ai sin proyecto), entrega el
registro actualizado al final para que lo guarden como conocimiento del proyecto.

## Paso 1 · Fecha

Las retros son cada 2 semanas, en viernes, y duran **máximo 30 minutos**. Consulta la fecha de hoy y propón el
siguiente viernes de retro a partir de la última registrada. Si te dan otra fecha, usa esa. Si la fecha ya está en
el registro, avisa y pregunta antes de crear otra.

## Paso 2 · Temática (nueva cada vez)

Nunca repitas una temática del registro. Si te dan una, úsala. Si no, propón 3 opciones con su juego estrella
(ej.: cocina → «¿Qué plato serías?», cine → «¿Qué película serías?») y deja que elijan. Si dicen «sorpréndeme»,
elige tú.

Define antes de construir:
- **Nombre y emoji** de la temática.
- **Juego estrella**: reto de 5 minutos con **8 opciones** (mínimo 6). Cada opción tiene nombre, una frase de
  personalidad y un emoji de reserva.
- **16 casillas de bingo**: situaciones típicas del sprint (reuniones, estimaciones, handoff, fichar, deploy…)
  disfrazadas de la temática. Siempre incluye `🎉 Entregado a tiempo`.
- **Subtítulos** de «Ha ido bien» y «Hay que mejorar» con un guiño de la temática, y un reto de memes temático.

## Paso 3 · Imágenes del juego (si hay acceso a internet)

Para cada opción, busca una imagen con licencia libre en Wikimedia Commons (API:
`https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrnamespace=6&gsrsearch=<término>&prop=imageinfo&iiprop=url|extmetadata&iiurlwidth=600&format=json`).
Usa la `thumburl`, deja **3 segundos entre peticiones** y envía una cabecera `User-Agent` descriptiva.
Descarga en una carpeta temporal nueva y **mira cada imagen** para comprobar que es lo que dice. Apunta autor y
licencia para los créditos.

- La búsqueda de Commons se satura a menudo: si devuelve vacío, `cirrussearch-too-busy-error` o un error 429,
  espera 10-20 segundos y reintenta **una vez**. Si sigue fallando, no insistas: usa las imágenes que ya tengas y
  emoji para el resto. Para pedir los datos de varias imágenes ya elegidas, usa una sola petición con
  `titles=File:A|File:B…`, no una búsqueda por imagen.
- Descarta fotos de **personas reconocibles**, aunque la licencia lo permita: en su lugar va el emoji.

Si no hay acceso a internet o una imagen falla, no pasa nada: el script pone el emoji de la opción en su lugar.

## Paso 4 · Generar el tablero

1. Escribe un `config.json` con este formato. `imagen`, `spotify`, `creditos` y `reto_memes` son opcionales:

```json
{
  "fecha": "19.12.2026",
  "tematica": "Cocina",
  "emoji": "🍳",
  "subtitulo_bien": "¿Qué repetimos? La receta que hay que guardar.",
  "subtitulo_mejorar": "¿Qué nos frenó o nos molestó? Lo que se nos quemó.",
  "reto_memes": "Reto: el meme del sprint. Si sale una cocina en llamas, mejor.",
  "juego": {
    "titulo": "🍲 ¿Qué plato serías?",
    "reglas": "5 minutos. Copia un sticky, escribe tu nombre y una frase, y suéltalo en el plato que eres este sprint.",
    "opciones": [
      {"nombre": "Paella", "frase": "Junto a todo el mundo en la misma sartén.", "emoji": "🥘", "imagen": "/tmp/retro-img/paella.jpg"}
    ]
  },
  "bingo": ["…16 casillas…"],
  "equipo": ["Nombre 1", "Nombre 2"],
  "spotify": "https://open.spotify.com/playlist/…",
  "creditos": "Imágenes: Wikimedia Commons · Paella: Autor, CC BY-SA 4.0 · …"
}
```

2. Ejecuta el script que viene con esta skill (`scripts/generar_retro.py`, ruta relativa a la carpeta de la skill):

```
python3 <carpeta-de-la-skill>/scripts/generar_retro.py config.json "DD.MM.AAAA · Retro.excalidraw"
```

3. Guarda el `.excalidraw` donde puedan descargarlo. En claude.ai, eso es la carpeta de salida de archivos.

El script crea siempre la misma estructura: cabecera con las reglas de 30 minutos → **zona de memes** (la primera
sección, muy amplia) → tres columnas con stickies vacíos y votos + juego estrella → bingo, música y orden de turnos.
Los fondos y textos fijos quedan bloqueados para que nadie los mueva sin querer. Los stickies y los emojis de voto
quedan libres para copiarlos y moverlos.

## Paso 5 · Entregar

Entrega el archivo y estas instrucciones, tal cual:

> **Para preparar la retro (quien facilita, 2 minutos antes):**
> 1. Entra en **excalidraw.com**. No hace falta cuenta.
> 2. Menú ☰ (arriba a la izquierda) → **Abrir** → elige el archivo `.excalidraw`.
> 3. Pulsa **Live collaboration** / **Colaboración en directo** (arriba a la derecha) → **Iniciar sesión** y copia
>    el enlace. Pégalo en el chat de la reunión.
>
> **Durante la retro (todo el equipo):**
> - Doble clic en un sticky para escribir. **Alt+arrastrar** (Option en Mac) duplica un sticky o un emoji de voto.
> - Memes: copia la imagen y **Ctrl/Cmd+V** sobre la zona de memes, o arrástrala desde el escritorio.
> - Si algo no se deja mover, está bloqueado a propósito (clic derecho → Desbloquear si de verdad hace falta).
>
> **Al terminar:** menú ☰ → **Guardar en…** / **Exportar** para guardar una copia. La sala en vivo es temporal y
> solo entra quien tiene el enlace.

Avisa también de lo que **no se puede automatizar** y se hace a mano: los memes y GIFs, la música (el enlace de
Spotify abre la app, no hay reproductor dentro del tablero) y el sorteo en directo (el orden de turnos ya viene
sorteado en el tablero).

Por último, añade la fila de esta retro al principio de la tabla de `retros-registro.md` (o entrégala, si no hay
dónde guardarla).

## Reglas

- **Máximo 30 minutos.** 2 bienvenida · 5 juego estrella · 4 escribir · 3 votar · 12 hablar de lo más votado ·
  4 acciones. Los memes y el bingo, durante todo el rato.
- Temática nueva siempre. Archivo nuevo siempre.
- Los stickies van **vacíos**: no inventes contenido de retro.
- Acciones con formato `✅ Acción: … 👤 Responsable: …`. Votos de acciones: 🚀 La hacemos ya · ⏳ Más adelante ·
  ❌ Descartar.
- No pidas a nadie que abra una terminal ni que cree cuentas.
