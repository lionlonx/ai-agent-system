---
name: cierre
description: Cierra la sesión dejando el estado en disco para poder abrir una sesión nueva y limpia sin perder nada. Úsala cuando el usuario diga "cierre", "cerremos", "guarda el estado", "voy a abrir otra sesión", o cuando la sesión ya esté muy cargada y convenga empezar de nuevo.
---

# Cierre de sesión

Cada chat tiene un objetivo propio (por ejemplo: CEREBRO VIDEOS, ESTRATEGIA CLIENTE X, EDITOR DE VIDEOS). El estado se guarda por objetivo, no por carpeta, porque varios chats comparten carpeta.

## Pasos

1. Identifica el objetivo de este chat: su título si lo conoces; si no, pregúntalo en una línea.
2. Escribe `~/.claude/continuidad/<objetivo-en-minusculas-con-guiones>.md`, **reemplazando** el contenido anterior (no acumules historial). Máximo 40 líneas:

```markdown
# <OBJETIVO> — estado al <fecha y hora local>
Carpeta de trabajo: <ruta>
## Objetivo del chat
<una o dos frases>
## Hecho en esta sesión
- <resultado> → <ruta del archivo>
## En curso / pendiente
- <tarea> — <qué falta exactamente>
## Siguiente paso
<la primera acción concreta de la próxima sesión>
## Decisiones y reglas nuevas
- <solo las que cambian cómo trabajar; con su porqué>
## Leer al retomar
- <rutas mínimas, no carpetas enteras>
```

3. Cumple además el cierre propio del proyecto si su `CLAUDE.md` lo pide (por ejemplo, un panel de estado en la bóveda de Obsidian). No dupliques contenido: en el archivo de continuidad pon la ruta.
4. No guardes secretos, ni datos de un cliente en el archivo de otro objetivo.
5. Termina con un mensaje breve: qué quedó guardado, la ruta, y la frase "Abre un chat nuevo en <carpeta> y dime: sigamos con <objetivo>" (sin pedir comandos con barra). Si la carpeta de este chat no corresponde al objetivo, indica en qué carpeta conviene abrir el nuevo.

Escribe rutas y hechos, no narración. Lo que ya está en un archivo no se repite aquí.
