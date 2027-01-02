"""Prueba de solo lectura de la API de audio de Instagram (no publica nada).

Muestra los permisos del token, busca música instrumental en la biblioteca de
Instagram y lista los resultados. Nunca imprime el token.
Documentación: https://developers.facebook.com/docs/instagram-platform/content-publishing/audio-api/
"""
import json, os, sys, urllib.parse, urllib.request

G = "https://graph.facebook.com/v22.0"
TOKEN = os.environ.get("META_TOKEN", "").strip()
BUSQUEDAS = ["instrumental", "piano", "corporate", "lofi", "ambient", "news"]


def get(ruta, **params):
    params["access_token"] = TOKEN
    url = f"{G}/{ruta}?{urllib.parse.urlencode(params)}"
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            return json.load(r), None
    except urllib.error.HTTPError as e:
        try:
            err = json.load(e).get("error", {})
        except Exception:
            err = {"message": str(e)}
        return None, f"{err.get('code')} {err.get('error_subcode', '')} {err.get('message')}"


if not TOKEN:
    print("Falta el secreto META_TOKEN."); sys.exit(1)

perm, err = get("me/permissions")
if err:
    print("No pude leer permisos:", err)
else:
    ok = sorted(p["permission"] for p in perm["data"] if p.get("status") == "granted")
    print("Permisos concedidos:", ", ".join(ok))
    for p in ("instagram_basic", "instagram_content_publish"):
        print(f"  {p}: {'sí' if p in ok else 'NO'}")

cuentas, err = get("me/accounts", fields="name,instagram_business_account{id,username}")
if err:
    print("No pude leer las páginas:", err); sys.exit(1)
ig = next((c["instagram_business_account"] for c in cuentas["data"]
           if c.get("instagram_business_account") and "habla" in c["name"].lower().replace(" ", "")), None)
if not ig:
    print("No encontré la cuenta de Instagram de Habla el Derecho."); sys.exit(1)
print(f"Cuenta de Instagram: @{ig.get('username')}")

resultado = {"tendencia": None, "busquedas": {}}
datos, err = get("ig_audio", audio_type="music", user_id=ig["id"])
print("\n== Música en tendencia (sin búsqueda) ==")
if err:
    print("ERROR:", err)
    print("\nLa API de audio no respondió con este token. No se publicó nada.")
    sys.exit(2)
def mostrar(items):
    for a in items[:8]:
        seg = round((a.get("duration_in_ms") or 0) / 1000)
        print(f"- {a.get('title')} · {a.get('display_artist')} · {seg} s · id {a.get('audio_id')} · "
              f"anuncios: {a.get('is_ads_eligible')} · {a.get('on_platform_audio_preview_link')}")
mostrar(datos.get("data", []))
print("Respuesta cruda (sin token):", json.dumps({k: v for k, v in datos.items() if k != "paging"}, ensure_ascii=False)[:600])
datos2, err2 = get("ig_audio", audio_type="original_sound", user_id=ig["id"])
print("\n== Sonidos originales en tendencia ==")
print("ERROR:", err2) if err2 else (mostrar(datos2.get("data", [])), print("Respuesta cruda:", json.dumps(datos2, ensure_ascii=False)[:600]))
for q in BUSQUEDAS:
    datos, err = get("ig_audio", audio_type="music", user_id=ig["id"], search_query=q)
    print(f"\n== Búsqueda: {q} ==")
    if err:
        print("ERROR:", err); continue
    mostrar(datos.get("data", []))
print("\nPrueba terminada. No se publicó nada.")
