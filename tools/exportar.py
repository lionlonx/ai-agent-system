"""Exporta láminas HTML a PNG con Chrome sin interfaz y verifica el resultado.

Uso:
    python exportar.py <carpeta_editables> <carpeta_exportaciones> [--ancho 1080 --alto 1350]

Cada archivo NN_nombre.html de la carpeta de editables produce NN_nombre.png.
El HTML es el editable real: textos, colores y posiciones se cambian ahí y se vuelve a exportar.
Sin red, sin credenciales; las fuentes se cargan desde rutas locales.
"""
import argparse
import hashlib
import shutil
import subprocess
import tempfile
import sys
from pathlib import Path

from PIL import Image

CHROME_CANDIDATOS = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
]


def chrome() -> Path:
    for c in CHROME_CANDIDATOS:
        if c.exists():
            return c
    sys.exit("No se encontró Chrome ni Edge.")


def exportar(html: Path, png: Path, ancho: int, alto: int) -> None:
    # Rutas absolutas, perfil temporal propio (no choca con el Chrome abierto del usuario)
    # y borrado previo: si Chrome falla, no queda un PNG viejo que parezca nuevo.
    png = png.resolve()
    png.unlink(missing_ok=True)
    perfil = tempfile.mkdtemp(prefix="exportar_chrome_")
    cmd = [
        str(chrome()), "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={perfil}",
        "--no-first-run", "--disable-extensions", "--disable-application-cache", "--disk-cache-size=1",
        "--force-device-scale-factor=1", "--default-background-color=00000000",
        "--allow-file-access-from-files", "--virtual-time-budget=3000",
        f"--window-size={ancho},{alto}", f"--screenshot={png}", html.resolve().as_uri(),
    ]
    try:
        subprocess.run(cmd, check=True, capture_output=True, timeout=90)
    finally:
        shutil.rmtree(perfil, ignore_errors=True)
    if not png.exists():
        sys.exit(f"Chrome no produjo {png.name}.")


def verificar(png: Path, ancho: int, alto: int) -> str:
    with Image.open(png) as im:
        ok = im.size == (ancho, alto)
        colores = len(im.convert("RGB").resize((64, 80)).getcolors(64 * 80) or [])
        estado = "OK" if ok and colores > 1 else "REVISAR"
        huella = hashlib.sha256(png.read_bytes()).hexdigest()[:10]
        return f"{estado}  {png.name}  {im.size[0]}x{im.size[1]}  {im.mode}  {png.stat().st_size // 1024} KB  colores_muestra={colores}  sha={huella}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("editables", type=Path)
    ap.add_argument("salida", type=Path)
    ap.add_argument("--ancho", type=int, default=1080)
    ap.add_argument("--alto", type=int, default=1350)
    a = ap.parse_args()
    a.salida.mkdir(parents=True, exist_ok=True)
    laminas = sorted(p for p in a.editables.glob("[0-9][0-9]_*.html"))
    if not laminas:
        sys.exit("No hay láminas NN_nombre.html en la carpeta.")
    for html in laminas:
        png = a.salida / (html.stem + ".png")
        exportar(html, png, a.ancho, a.alto)
        print(verificar(png, a.ancho, a.alto))


if __name__ == "__main__":
    main()
