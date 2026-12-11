"""Genera o edita una imagen con Gemini (Nano Banana) y deja registro de prompt, referencias y costo.

Uso:
    python generar_imagen.py --salida <carpeta 03_Originales> --nombre fondo_portada \
        --prompt "..." [--ref foto.png:producto --ref estilo.jpg:estilo] [--aspecto 4:5] [--tamano 1K]

Requisitos (los pone el usuario, nunca se escriben en notas ni en el código):
    GEMINI_API_KEY      clave de Google AI Studio (variable de entorno de usuario).
    DISENO_TOPE_USD     tope de gasto autorizado para este registro. Sin tope → no llama a la API.

Costos de referencia (precios oficiales del 2026-10-01; revisar antes de cambiar de modelo):
    gemini-3.1-flash-image       0.5K 0,045 · 1K 0,067 · 2K 0,101 · 4K 0,151 USD
    gemini-3.1-flash-lite-image  1K 0,0336 USD
    gemini-3-pro-image           1K/2K 0,134 · 4K 0,24 USD
La salida lleva marca de agua SynthID (invisible). Las imágenes generadas son material de apoyo:
rostros, logos y productos reales se montan como capas originales, no se regeneran.
"""
import argparse
import base64
import csv
import datetime as dt
import json
import mimetypes
import os
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REGISTRO = AQUI.parent / "registro_costos.csv"
PRECIOS = {
    "gemini-3.1-flash-image": {"512": 0.045, "1K": 0.067, "2K": 0.101, "4K": 0.151},
    "gemini-3.1-flash-lite-image": {"1K": 0.0336},
    "gemini-3-pro-image": {"1K": 0.134, "2K": 0.134, "4K": 0.24},
}
ASPECTOS = ["1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9", "21:9"]


def gastado() -> float:
    if not REGISTRO.exists():
        return 0.0
    with REGISTRO.open(encoding="utf-8") as f:
        return sum(float(r["costo_estimado_usd"]) for r in csv.DictReader(f))


def anotar(fila: dict) -> None:
    nuevo = not REGISTRO.exists()
    with REGISTRO.open("a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(fila))
        if nuevo:
            w.writeheader()
        w.writerow(fila)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida", type=Path, required=True)
    ap.add_argument("--nombre", required=True, help="nombre base del archivo, sin extensión")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--prompt")
    g.add_argument("--prompt-archivo", type=Path)
    ap.add_argument("--ref", action="append", default=[], help="ruta[:rol] de una imagen de referencia")
    ap.add_argument("--aspecto", default="4:5", choices=ASPECTOS)
    ap.add_argument("--tamano", default="1K", choices=["512", "1K", "2K", "4K"])
    ap.add_argument("--modelo", default="gemini-3.1-flash-image", choices=list(PRECIOS))
    ap.add_argument("--simular", action="store_true", help="valida todo y estima costo sin llamar a la API")
    a = ap.parse_args()

    prompt = a.prompt if a.prompt else a.prompt_archivo.read_text(encoding="utf-8")
    costo = PRECIOS[a.modelo].get(a.tamano)
    if costo is None:
        sys.exit(f"{a.modelo} no admite tamaño {a.tamano}: {list(PRECIOS[a.modelo])}")

    refs = []
    for r in a.ref:
        # "D:\fotos\x.png:producto" → ruta + rol; el ":" de la unidad no cuenta como separador.
        base, sep, rol = r.rpartition(":")
        if not sep or "\\" in rol or "/" in rol or len(base) <= 1:
            base, rol = r, ""
        ruta = Path(base)
        if not ruta.exists():
            sys.exit(f"No existe la referencia {ruta}")
        refs.append((ruta, rol or "inspiración"))

    tope = float(os.environ.get("DISENO_TOPE_USD", "0") or 0)
    acumulado = gastado()
    print(f"Modelo {a.modelo} · {a.aspecto} · {a.tamano} · costo estimado {costo:.3f} USD · "
          f"gastado {acumulado:.3f} / tope {tope:.2f} USD")
    if a.simular:
        print("Simulación: no se llamó a la API.")
        return
    if acumulado + costo > tope:
        sys.exit("Sin tope autorizado suficiente (DISENO_TOPE_USD). No se llama a la API.")
    if not os.environ.get("GEMINI_API_KEY"):
        sys.exit("Falta GEMINI_API_KEY en el entorno. No se llama a la API.")

    from google import genai  # importación tardía: la simulación no necesita el SDK

    entrada = [{"type": "text", "text": prompt}]
    for ruta, _rol in refs:
        entrada.append({"type": "image", "mime_type": mimetypes.guess_type(ruta.name)[0] or "image/png",
                        "data": base64.b64encode(ruta.read_bytes()).decode()})
    cliente = genai.Client()
    r = cliente.interactions.create(
        model=a.modelo,
        input=entrada if refs else prompt,
        generation_config={"image_config": {"aspect_ratio": a.aspecto, "image_size": a.tamano}},
    )
    if not getattr(r, "output_image", None):
        sys.exit("La API no devolvió imagen (posible bloqueo de seguridad). Revisa el prompt.")

    a.salida.mkdir(parents=True, exist_ok=True)
    ahora = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    img = a.salida / f"{a.nombre}_{ahora}.png"
    img.write_bytes(base64.b64decode(r.output_image.data))
    meta = {"archivo": img.name, "modelo": a.modelo, "aspecto": a.aspecto, "tamano": a.tamano,
            "prompt": prompt, "referencias": [{"ruta": str(p), "rol": rol} for p, rol in refs],
            "costo_estimado_usd": costo, "fecha": ahora, "id_interaccion": getattr(r, "id", "")}
    img.with_suffix(".json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    anotar({"fecha": ahora, "archivo": str(img), "modelo": a.modelo, "tamano": a.tamano, "costo_estimado_usd": costo})
    print(f"OK {img}")


if __name__ == "__main__":
    main()
