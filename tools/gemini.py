"""Puente Claude -> Gemini (API de Google AI Studio).

Claude (Claude Code) dirige el trabajo y delega en Gemini lo que hace mejor:
ver videos/audios/PDF largos completos, buscar en Google con fuentes y dar una segunda opinión.

Uso:
  python gemini.py estado
  python gemini.py preguntar "texto" [--archivo RUTA ...] [--buscar] [--modelo M] [--salida F] [--es-propio]

- La clave sale de la variable de usuario GEMINI_API_KEY; nunca se imprime.
- GEMINI_BLOQUEADAS (opcional): carpetas separadas por ";" que nunca se envían a Gemini
  (p. ej. material de clientes cuando se usa el plan gratis). --es-propio salta el bloqueo.
- Si un modelo está saturado (503) o sin cuota (429), prueba el siguiente.
"""
import argparse, base64, json, mimetypes, os, sys, time, urllib.error, urllib.request
from pathlib import Path

API = "https://generativelanguage.googleapis.com"
MODELOS = ["gemini-3.5-flash", "gemini-3-flash-preview", "gemini-3.1-flash-lite"]
INLINE_MAX = 18 * 1024 * 1024
BLOQUEADAS = [b for b in os.environ.get("GEMINI_BLOQUEADAS", "").split(";") if b.strip()]
TEXTO = {".md", ".txt", ".json", ".csv", ".srt", ".vtt", ".py", ".js", ".html", ".yaml", ".yml"}


def clave():
    k = os.environ.get("GEMINI_API_KEY")
    if not k and sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as r:
                k = winreg.QueryValueEx(r, "GEMINI_API_KEY")[0]
        except OSError:
            pass
    if not k:
        sys.exit("Falta GEMINI_API_KEY (variable de usuario). La guarda el usuario; el agente no la escribe.")
    return k.strip()


def pedir(url, k, datos=None, cabeceras=None, metodo=None, crudo=False):
    h = {"x-goog-api-key": k, **(cabeceras or {})}
    if isinstance(datos, (dict, list)):
        datos, h["content-type"] = json.dumps(datos).encode(), "application/json"
    req = urllib.request.Request(url, data=datos, headers=h, method=metodo)
    with urllib.request.urlopen(req, timeout=300) as r:
        return r if crudo else json.loads(r.read() or b"{}")


def revisar_ruta(p, es_propio):
    ruta = str(p.resolve()).lower()
    for b in BLOQUEADAS:
        if ruta.startswith(b.lower()) and not es_propio:
            sys.exit(f"Bloqueado: {p} está en una carpeta de clientes ({b}). "
                     "Plan gratis = sin material de clientes. Si es material propio, usa --es-propio.")


def subir(p, k, mime):
    """Files API (para archivos grandes, p. ej. video). Devuelve la parte lista para el prompt."""
    tam = p.stat().st_size
    ini = pedir(f"{API}/upload/v1beta/files", k, {"file": {"display_name": p.name}}, {
        "X-Goog-Upload-Protocol": "resumable", "X-Goog-Upload-Command": "start",
        "X-Goog-Upload-Header-Content-Length": str(tam), "X-Goog-Upload-Header-Content-Type": mime,
    }, crudo=True)
    destino = ini.headers["x-goog-upload-url"]
    f = pedir(destino, k, p.read_bytes(), {
        "X-Goog-Upload-Command": "upload, finalize", "X-Goog-Upload-Offset": "0",
        "Content-Length": str(tam)})["file"]
    while f.get("state") == "PROCESSING":
        time.sleep(4)
        f = pedir(f"{API}/v1beta/{f['name']}", k)
    if f.get("state") == "FAILED":
        sys.exit(f"Google no pudo procesar {p.name}.")
    return {"file_data": {"mime_type": mime, "file_uri": f["uri"]}}


def parte_de(p, k):
    if p.suffix.lower() in TEXTO:
        return {"text": f"--- Archivo {p.name} ---\n{p.read_text(encoding='utf-8', errors='replace')}"}
    mime = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
    if p.stat().st_size <= INLINE_MAX:
        return {"inline_data": {"mime_type": mime, "data": base64.b64encode(p.read_bytes()).decode()}}
    return subir(p, k, mime)


def preguntar(a):
    k = clave()
    partes = []
    for ruta in a.archivo or []:
        if ruta.startswith(("https://www.youtube.com/", "https://youtu.be/", "https://youtube.com/")):
            partes.append({"file_data": {"file_uri": ruta}})  # video público de YouTube: Gemini lo ve directo
            continue
        p = Path(ruta)
        if not p.exists():
            sys.exit(f"No existe: {p}")
        revisar_ruta(p, a.es_propio)
        partes.append(parte_de(p, k))
    partes.append({"text": a.texto})
    cuerpo = {"contents": [{"role": "user", "parts": partes}]}
    if a.buscar:
        cuerpo["tools"] = [{"google_search": {}}]
    errores = []
    for m in ([a.modelo] if a.modelo else MODELOS):
        try:
            r = pedir(f"{API}/v1beta/models/{m}:generateContent", k, cuerpo)
        except urllib.error.HTTPError as e:
            errores.append(f"{m}: {e.code}")
            if e.code in (429, 500, 503, 404):
                continue
            sys.exit(f"Error {e.code} con {m}: {e.read().decode(errors='replace')[:400]}")
        except urllib.error.URLError as e:
            errores.append(f"{m}: red ({e.reason})")
            continue
        cand = (r.get("candidates") or [{}])[0]
        texto = "".join(x.get("text", "") for x in cand.get("content", {}).get("parts", []))
        fuentes = [c["web"]["uri"] for c in cand.get("groundingMetadata", {}).get("groundingChunks", []) if "web" in c]
        if fuentes:
            texto += "\n\nFuentes:\n" + "\n".join(f"- {u}" for u in dict.fromkeys(fuentes))
        if a.salida:
            Path(a.salida).write_text(texto, encoding="utf-8")
        print(f"[{m}]\n{texto}")
        return
    if a.buscar and any(e.endswith("429") for e in errores):
        print("Aviso: sin cuota de búsqueda en Google; repito sin búsqueda (enlaces sin verificar).", file=sys.stderr)
        a.buscar = False
        return preguntar(a)
    sys.exit("Ningún modelo respondió (plan gratis saturado o sin cuota): " + ", ".join(errores)
             + ". Probar más tarde.")


def estado(_):
    k = clave()
    r = pedir(f"{API}/v1beta/models?pageSize=200", k)
    disp = {x["name"].split("/")[-1] for x in r.get("models", [])}
    print(f"Clave OK ({len(disp)} modelos visibles).")
    for m in MODELOS:
        if m not in disp:
            print(f"  {m}: no disponible")
            continue
        try:
            pedir(f"{API}/v1beta/models/{m}:generateContent", k,
                  {"contents": [{"parts": [{"text": "responde: ok"}]}]})
            print(f"  {m}: responde")
        except urllib.error.HTTPError as e:
            print(f"  {m}: {'sin cuota hoy' if e.code == 429 else 'saturado' if e.code == 503 else e.code}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Puente Claude -> Gemini (plan gratis, sin material de clientes)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("estado").set_defaults(f=estado)
    q = sub.add_parser("preguntar")
    q.add_argument("texto")
    q.add_argument("--archivo", action="append", help="texto, imagen, PDF, audio o video (repetible)")
    q.add_argument("--buscar", action="store_true", help="permite a Gemini buscar en Google y citar fuentes")
    q.add_argument("--modelo")
    q.add_argument("--salida", help="guarda la respuesta en este archivo")
    q.add_argument("--es-propio", action="store_true", help="material propio guardado en una carpeta bloqueada")
    q.set_defaults(f=preguntar)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
