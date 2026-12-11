---
name: diseno-grafico
description: Piezas gráficas estáticas para la agencia y sus clientes (carruseles, posts, historias, anuncios estáticos, flyers, banners, portadas, infografías) con texto exacto, marca respetada y archivos finales revisados; también imágenes generadas o editadas con IA (Gemini / Nano Banana) cuando el usuario lo autoriza. Úsala cuando pidan "carrusel para X", "post", "imagen para X", "pieza gráfica", "historia", "flyer", "anuncio estático", "portada", "banner" o "haz imágenes", aunque no digan "diseño".
---

# Diseño gráfico

Memoria del sistema: bóveda de Obsidian (`<bóveda>`), nota `Diseño/00 Diseño.md`. Producción pesada: carpeta `<diseño>`.

## 1 · Antes de diseñar (siempre)
1. Lee la ficha del cliente `01 Clientes/<Cliente>/<Cliente>.md`: público, colores HEX, tipografías, logo, tono, palabras prohibidas y la tabla **Qué funciona / qué no** (preferencias confirmadas).
2. Lee `Diseño/00 Diseño.md` (preferencias generales y herramientas).
3. **Público correcto:** confirma a quién le habla la cuenta antes de escribir el primer titular.
4. Pregunta como máximo 3 cosas que bloqueen; el resto, supuestos reversibles dichos en una línea.
5. Cada cifra necesita fuente en la bóveda. Si no existe: no se usa o va como `❓ PENDIENTE`. Ejemplos ilustrativos se rotulan como tales. Datos de clientes: anónimos y con su permiso.

## 2 · Estructura
- Nota: `02 Proyectos/<Cliente> - <Pieza>/00 Brief.md` con frontmatter `tipo: proyecto`, `cliente`, `servicio`, `estado` (`brief → produccion → revision → entregado`), `entrega`, `etapa_embudo`. Enlaza el proyecto en la ficha del cliente.
- Archivos: `<diseño>/02_Proyectos/<Marca>/<AAAA-MM-DD_nombre>/` con solo lo necesario de `01_Brief · 02_Referencias · 03_Originales · 04_Editables · 05_Exportaciones · 06_Revision`.
- Marca: `<diseño>/01_Marcas/<Marca>/logos/` (original intacto + derivados con su método) y `05_Plantillas/<Marca>/sistema.css` (colores y fuentes de la ficha). Si no existe, créalo desde la ficha y márcalo "propuesto".
- Fuentes con licencia OFL en `03_Recursos/fuentes/`.

## 3 · Producción con texto exacto (sin costo)
1. Tabla por lámina en la nota: n.º, función, titular, texto exacto, visual, fuente del dato.
2. `04_Editables/generar.py` escribe una `NN_nombre.html` por lámina enlazando `sistema.css`.
3. Exporta: `python tools/exportar.py <04_Editables> <05_Exportaciones> [--ancho 1080 --alto 1350]`. Cada línea debe decir `OK`; el `sha` cambia si la lámina cambió.
4. Hoja conjunta en `06_Revision/` solo como comparativa.

Formatos: carrusel/post 1080×1350 (4:5) · historia/reel 1080×1920 (zona segura ~250 px arriba y abajo) · cuadrado 1080×1080. Margen lateral ≥ 60 px (la cuadrícula 3:4 recorta los lados).
Tamaños mínimos a 1080 px: texto ≥ 30 px · etiquetas ≥ 26 px · titulares ≥ 72 px.

## 4 · Imágenes con IA (requiere autorización)
`python tools/generar_imagen.py --salida <03_Originales> --nombre <x> --prompt "..." [--ref ruta:rol] [--aspecto 4:5] [--tamano 1K] [--simular]`
- Necesita `GEMINI_API_KEY` y `DISENO_TOPE_USD` (los configura el usuario). Sin tope, el script no llama a la API. Antes de cada lote: `--simular`, decir costo estimado y pedir OK si supera lo autorizado.
- Guarda imagen + `.json` (prompt, referencias, modelo, costo) y suma en `registro_costos.csv`.
- Usa la IA para fondos, ambientes, texturas, ilustraciones y bocetos. **Rostros, logos y productos reales** van como capa original encima (en el HTML), nunca regenerados.
- El texto exacto siempre en la capa HTML, no dentro de la imagen generada.

## 5 · Revisión (cada exportación, abriendo la imagen)
Cantidad y orden · textos, tildes, cifras y contactos · nada cortado ni solapado · sin huecos muertos ni palabras sueltas al final de línea · contraste · logo fiel · coherencia de la serie con variedad de distribución. Corrige en el HTML y re-exporta.

## 6 · Entrega
- Archivos individuales `NN_nombre.png`, copy de publicación y textos alternativos en la nota del proyecto.
- Estado: "revisado por el agente". Solo una persona aprueba. **El agente nunca publica ni envía**.
- Cuando el usuario corrige algo, se añade como fila en **Qué funciona / qué no** de la ficha del cliente (y en `Diseño/00 Diseño.md` si aplica a todas las marcas).
