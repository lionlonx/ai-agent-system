---
name: gemini
description: Pedirle trabajo a Gemini (Google) como segundo cerebro a través del puente tools/gemini.py. Úsala cuando haga falta ver un video, audio o PDF largo completo; investigar en Google con fuentes (tendencias, competidores, referencias); o una segunda opinión independiente sobre un guion, gancho, propuesta o plan. También cuando el usuario diga "pregúntale a Gemini", "que lo vea Gemini", "segunda opinión" o "trabajen juntos".
---

# Gemini como segundo cerebro

Claude dirige; Gemini aporta lo que hace mejor. El puente habla directo con la API de Google AI Studio con la clave de la variable de usuario `GEMINI_API_KEY`. **Nunca escribas, pidas ni repitas la clave**: la guarda el usuario.

```bash
python tools/gemini.py estado
python tools/gemini.py preguntar "<encargo>" [--archivo RUTA ...] [--buscar] [--salida F]
```

## Cuándo llamarlo
| Necesidad | Cómo |
|---|---|
| Ver un video/audio largo propio y sacar momentos, frases con tiempo, errores | `--archivo video.mp4` + pedir tabla `mm:ss · qué pasa · por qué sirve` |
| Investigar con fuentes (tendencias, competidores, datos) | `--buscar`; exige fuentes y revisa que existan antes de usarlas |
| Segunda opinión de un guion, gancho o propuesta propia | pasar el texto y pedir "los 3 problemas más graves, sin halagos" |
| PDF o documento muy largo | `--archivo doc.pdf` + preguntas concretas |

Gemini no ve la bóveda ni el repo: si el encargo depende de contexto propio, pásale solo lo necesario (inventario, reglas generales). Si pide `--buscar` y el plan no da cuota de búsqueda, el puente repite sin búsqueda y lo avisa: entonces sus enlaces no están verificados.

No lo llames para lo que Claude ya resuelve bien solo (código, reglas de proyecto). Una llamada con encargo claro vale más que varias vagas: la cuota diaria es pequeña.

## Reglas
- **Privacidad:** en el plan gratis Google puede usar lo que se envía. Define `GEMINI_BLOQUEADAS` con las carpetas de material de clientes y el puente se niega a enviarlas. La red no basta: tampoco pegues datos de clientes dentro del texto. `--es-propio` solo para material propio guardado en esas carpetas, nunca para saltarse el bloqueo.
- Lo que diga Gemini es una opinión, no una verdad: Claude la contrasta, cita qué vino de Gemini y decide. Datos y fuentes se verifican antes de usarlos.
- Si responde "ningún modelo respondió" (saturado o sin cuota), dilo en una línea y sigue sin él; no reintentes en bucle.
- Pasar a un plan de pago es decisión del usuario: no se hace sin su sí.
