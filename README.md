# AI Agent System · Claude Code + Gemini para una agencia de contenido

> **EN —** The operating system behind a small content & video agency run with AI agents. **Claude Code** is the main agent; it follows custom **skills** (step-by-step procedures it loads only when relevant), keeps **memory across sessions** through plain-text continuity files, works on an **Obsidian** knowledge vault, and delegates to **Google Gemini** through a Python bridge (long video/PDF analysis, grounded web research, second opinions). Built-in guardrails: API keys only from environment variables, client folders blocked from free-tier APIs, spending caps on image generation, and a human approves anything that gets published or sent.
>
> **ES —** El sistema con el que opera una agencia pequeña de contenido y video usando agentes de IA: skills propias, memoria entre sesiones, bóveda de Obsidian y Gemini como segundo cerebro, con reglas de seguridad y aprobación humana.
>
> Autor / Author: Santiago León Alba · Bogotá, Colombia

## Arquitectura / Architecture

```
                 Usuario (habla normal, sin comandos)
                              │
                              ▼
   ┌──────────────────── Claude Code (agente principal) ────────────────────┐
   │  ~/.claude/CLAUDE.md   reglas globales: idioma, carpeta por negocio,   │
   │                        economía de contexto, continuidad automática    │
   │  skills/               procedimientos que se cargan solo si aplican    │
   │  continuidad/          un archivo de estado por objetivo (≤40 líneas)  │
   └───────┬───────────────────────┬───────────────────────┬────────────────┘
           │                       │                       │
           ▼                       ▼                       ▼
   Bóveda Obsidian          tools/gemini.py          tools/exportar.py
   (clientes, proyectos,    → Gemini API             tools/generar_imagen.py
    plantillas, notas)      video/PDF largo,         HTML → PNG con Chrome headless,
                            búsqueda con fuentes,    imágenes IA con tope de gasto
                            segunda opinión
```

## Qué hay aquí / What's inside

| Ruta | Qué es |
|---|---|
| [`skills/cierre`](skills/cierre/SKILL.md) | Guarda el estado de la sesión en disco para seguir en un chat nuevo sin perder nada (memoria entre sesiones). |
| [`skills/gemini`](skills/gemini/SKILL.md) | Cuándo y cómo delegar en Gemini; reglas de privacidad y verificación. |
| [`skills/diseno-grafico`](skills/diseno-grafico/SKILL.md) | Flujo de piezas gráficas: brief → HTML con texto exacto → PNG → revisión → entrega con aprobación humana. |
| [`skills/cierre-con-evidencia`](skills/cierre-con-evidencia/SKILL.md) | Método de ventas consultivas basado en investigación (metaanálisis, estudios de llamadas), con [fuentes](skills/cierre-con-evidencia/references/evidencia.md) y una lista de lo que *no* funciona. |
| [`tools/gemini.py`](tools/gemini.py) | Puente Claude → Gemini con solo la librería estándar: subida reanudable de archivos grandes, respaldo entre modelos ante 429/503, búsqueda con fuentes, carpetas bloqueadas. |
| [`tools/generar_imagen.py`](tools/generar_imagen.py) | Generación de imágenes con Gemini con modo simulación, tope de gasto y registro de costos. |
| [`tools/exportar.py`](tools/exportar.py) | Exporta láminas HTML a PNG con Chrome sin interfaz y verifica tamaño y contenido. |
| [`docs/CLAUDE.md.example`](docs/CLAUDE.md.example) | Plantilla de las reglas globales del agente. |

## Decisiones de diseño / Design decisions

- **Skills en vez de un prompt gigante:** cada procedimiento vive en su archivo y solo entra al contexto cuando el pedido lo activa.
- **Memoria en texto plano:** cada objetivo tiene un archivo corto con lo hecho, lo pendiente y el siguiente paso. Así un chat nuevo retoma en segundos y ningún chat crece sin control.
- **Economía de contexto medida:** al revisar 14 días de uso, casi todo el gasto venía de chats de más de 200k tokens. Las reglas (un objetivo por chat, imágenes reducidas, salidas recortadas) salen de esa medición.
- **Dos modelos, un responsable:** Gemini aporta lo que hace mejor, pero Claude contrasta y decide. Nada de lo que dice Gemini se usa sin verificar.
- **Seguridad por defecto:** claves solo por variables de entorno, material de clientes bloqueado para APIs gratuitas, tope de gasto obligatorio y nunca se publica ni se envía nada sin aprobación humana.

## Uso rápido / Quick start

```bash
# Skills: copiar a ~/.claude/skills/ y la plantilla a ~/.claude/CLAUDE.md
export GEMINI_API_KEY=...                       # nunca en el código
export GEMINI_BLOQUEADAS="/ruta/clientes;/ruta/prospectos"
python tools/gemini.py estado
python tools/gemini.py preguntar "Resume este video con marcas de tiempo" --archivo video.mp4
python tools/generar_imagen.py --salida out --nombre fondo --prompt "..." --simular
```

Requisitos: Python 3.10+, `pillow` (exportar), `google-genai` (generar imágenes), Chrome o Edge.

## No incluido / Not included
Fichas de clientes, prospectos, guiones de venta, precios y la bóveda de la agencia son privados. Las skills de terceros que también usa el sistema (marketing, Blender, ffmpeg, etc.) no se publican aquí porque no son de mi autoría.
