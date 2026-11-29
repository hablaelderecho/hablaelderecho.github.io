#!/usr/bin/env python3
"""Habla el Derecho. Lee las métricas de lo publicado en Instagram y Facebook. NO publica nada.

Solo hace consultas GET a la Graph API con META_TOKEN. Por cada pieza de bot/publicado/
guarda alcance, guardados, compartidos, comentarios, me gusta, vistas y seguidores ganados
(si Meta los entrega), más los seguidores de la cuenta. Escribe bot/metricas/AAAA-MM-DD.json
y bot/metricas/ultimo.json. Si una métrica no existe para ese tipo de pieza, la omite.
"""
import datetime as dt, glob, json, os, urllib.parse, urllib.request

G = "https://graph.facebook.com/v21.0"
TOKEN = os.environ["META_TOKEN"].strip()
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HECHO, SALIDA = os.path.join(RAIZ, "bot", "publicado"), os.path.join(RAIZ, "bot", "metricas")

IG_METRICAS = ["reach", "views", "saved", "shares", "comments", "likes", "total_interactions",
               "follows", "profile_visits", "ig_reels_avg_watch_time"]
FB_METRICAS = ["post_impressions_unique", "post_media_view", "post_clicks", "post_video_views",
               "total_video_views_unique", "total_video_avg_time_watched"]


def get(ruta, token=TOKEN, **params):
    params["access_token"] = token
    url = f"{G}/{ruta}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.load(r)


def intento(ruta, token=TOKEN, **params):
    try:
        return get(ruta, token, **params)
    except urllib.error.HTTPError as e:
        return {"_error": e.read().decode()[:300]}
    except Exception as e:  # red, tiempo de espera
        return {"_error": str(e)[:300]}


def insights(objeto, metricas, token=TOKEN):
    """Pide cada métrica por separado: si una no aplica, las demás igual salen."""
    out, omitidas = {}, []
    for m in metricas:
        r = intento(f"{objeto}/insights", token, metric=m)
        datos = r.get("data") if isinstance(r, dict) else None
        if not datos:
            omitidas.append(m)
            continue
        v = datos[0].get("values", [{}])[0].get("value") if datos[0].get("values") else datos[0].get("total_value", {}).get("value")
        out[m] = v
    return out, omitidas


def cuentas():
    pags = get("me/accounts", fields="id,name,access_token,instagram_business_account")["data"]
    p = next((x for x in pags if x.get("instagram_business_account")
              and "habla" in x["name"].lower().replace(" ", "")), None) \
        or next(x for x in pags if x.get("instagram_business_account"))
    return p["id"], p["access_token"], p["instagram_business_account"]["id"]


def main():
    os.makedirs(SALIDA, exist_ok=True)
    ahora = dt.datetime.now(dt.timezone.utc)
    pid, ptoken, ig = cuentas()
    cuenta = {
        "instagram": intento(ig, fields="username,followers_count,media_count"),
        "facebook": intento(pid, ptoken, fields="name,followers_count,fan_count"),
    }
    piezas = []
    for f in sorted(glob.glob(os.path.join(HECHO, "*.json"))):
        e = json.load(open(f, encoding="utf-8"))
        fila = {"id": e["id"], "publicado": e.get("fecha")}
        m = (e.get("instagram") or {}).get("media_id")
        if m:
            base = intento(m, fields="media_type,media_product_type,permalink,like_count,comments_count")
            ins, omit = insights(m, IG_METRICAS)
            fila["instagram"] = {**{k: v for k, v in base.items() if k != "id"}, **ins}
            if omit:
                fila["instagram"]["_sin_dato"] = omit
        fb = e.get("facebook") or {}
        obj = fb.get("post_id") or fb.get("video_id")
        if obj:
            campos = "shares,comments.summary(true).limit(0),reactions.summary(true).limit(0)" if fb.get("post_id") \
                else "comments.summary(true).limit(0),reactions.summary(true).limit(0)"
            base = intento(obj, ptoken, fields=campos)
            ins, omit = insights(obj, FB_METRICAS, ptoken)
            fila["facebook"] = {
                "compartidos": (base.get("shares") or {}).get("count"),
                "comentarios": ((base.get("comments") or {}).get("summary") or {}).get("total_count"),
                "reacciones": ((base.get("reactions") or {}).get("summary") or {}).get("total_count"),
                **ins,
            }
            if "_error" in base:
                fila["facebook"]["_error"] = base["_error"]
            if omit:
                fila["facebook"]["_sin_dato"] = omit
        piezas.append(fila)
        print(fila["id"], json.dumps({k: fila.get(k) for k in ("instagram", "facebook")}, ensure_ascii=False)[:400])
    res = {"fecha": ahora.isoformat(), "cuenta": cuenta, "piezas": piezas}
    for nombre in (ahora.strftime("%Y-%m-%d") + ".json", "ultimo.json"):
        json.dump(res, open(os.path.join(SALIDA, nombre), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
