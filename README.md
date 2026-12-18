# retro-excalidraw

Skill de Claude para crear retros de fin de sprint para equipos **sin cuenta de Figma**. Genera el tablero como archivo de
**Excalidraw** (excalidraw.com: gratis, sin registro, con colaboración en vivo por enlace). Tiene la misma plantilla
que las retros del equipo de diseño: zona de memes, Ha ido bien / Hay que mejorar / Acciones, votos, juego estrella temático,
bingo, música y turnos. La sesión dura como máximo 30 minutos.

## Qué hay en este repositorio

- `retro-excalidraw.zip`: la skill, lista para instalar.
- `retro-excalidraw/`: el contenido de la skill (instrucciones y generador).
- `ejemplo · 08.01.2027 · Retro.excalidraw`: un tablero de muestra para que vean el resultado.

## Cómo la instalan (sin terminal)

- **claude.ai o Claude Desktop:** Ajustes → Capacidades → Skills → *Subir skill* → `retro-excalidraw.zip`.
  Hace falta tener activada la ejecución de código. Conviene usarla dentro de un **Proyecto**, para que el
  registro del equipo (personas y temáticas usadas) se guarde como conocimiento del proyecto.
- **Claude Code / Cowork:** descomprimir el zip dentro de `.claude/skills/` de su carpeta de trabajo.

Después basta con pedirle a Claude: «crea la retro del sprint».

## Cómo se usa el tablero

1. Abrir **excalidraw.com** → menú ☰ → *Abrir* → elegir el archivo `.excalidraw`.
2. Pulsar **Live collaboration** → *Iniciar sesión* y compartir el enlace en la reunión.
3. Al terminar: menú ☰ → *Guardar en…* para quedarse una copia.
