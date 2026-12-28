#!/usr/bin/env python3
"""Habla el Derecho · reel de voz (sin avatar).

Lee una pieza de bot/piezas/<id>.json (tipo "reel"), genera la voz clonada de
Juan Camilo con ElevenLabs v4 (con marcas de tiempo) y arma un MP4 vertical
1080x1920 con la etiqueta de la serie, el titular, el texto grande sincronizado
con la voz (palabras clave en rojo lacre), la fuente al final y música debajo.

Sin ELEVENLABS_API_KEY usa audio en silencio y tiempos estimados (para probar el diseño).

Uso: python video/render_voz.py bot/piezas/<id>.json [salida.mp4]
"""
import base64, json, os, re, subprocess, sys, unicodedata, urllib.request
from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUENTES = os.path.join(RAIZ, "video", "fonts")
W, H, FPS = 1080, 1920, 30
INK, INK2 = (15, 27, 45), (22, 37, 60)
IVORY, MUTED, LACRE = (244, 239, 230), (160, 170, 186), (214, 84, 64)
ETIQUETA = re.compile(r"\[[^\]]*\]")
# Disposición: en modo avatar (video de Juan Camilo de fondo) el texto baja y lleva contorno
L = {"bloque_y": 1000, "num": (W // 2, 700), "contorno": 0, "recuadro_y": 1430, "fuente_y": H - 260}
VOCES = json.load(open(os.path.join(RAIZ, "video", "voces.json"), encoding="utf-8"))
VOZ = VOCES["principal"]["voice_id"]
PRONUNCIACION = VOCES.get("pronunciacion", {})


def f(nombre, s): return ImageFont.truetype(os.path.join(FUENTES, nombre), s)
SERIF = lambda s: f("Gloock-Regular.ttf", s)
SANS = lambda s: f("InstrumentSans-Regular.ttf", s)
SANSB = lambda s: f("InstrumentSans-Bold.ttf", s)


# ---------- texto ----------
def escrito(t):
    return re.sub(r"\s+", " ", ETIQUETA.sub("", t)).strip()

def hablado(t):
    for k, v in PRONUNCIACION.items():
        t = re.sub(rf"(?<!\w){re.escape(k)}(?!\w)", v, t)
    return t

def _norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^a-z0-9%]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


# ---------- voz ----------
def tts(texto, salida_mp3):
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not key:
        return None
    body = {"text": hablado(texto), "model_id": VOCES["principal"].get("modelo", "eleven_v4")}
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{VOZ}/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps(body).encode(), method="POST",
        headers={"xi-api-key": key, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=240) as r:
        j = json.load(r)
    al = j.get("alignment") or j.get("normalized_alignment")
    with open(salida_mp3, "wb") as fh:
        fh.write(base64.b64decode(j["audio_base64"]))
    return al

def duracion(ruta):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", ruta], capture_output=True, text=True).stdout
    return float(out.strip())

def tiempos_palabras(palabras, al, total):
    n = len(palabras)
    res = [None] * n
    if al:
        chars, ini, fin = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
        aw, cur, t0, t1, dentro = [], "", None, None, 0
        for c, a, b in zip(chars, ini, fin):
            if c == "[":
                dentro += 1
            if dentro:
                if c == "]":
                    dentro -= 1
                continue
            if c.isspace():
                if cur:
                    aw.append((_norm(cur), t0, t1)); cur = ""
            else:
                if not cur:
                    t0 = a
                cur += c; t1 = b
        if cur:
            aw.append((_norm(cur), t0, t1))
        j = 0
        for i, w in enumerate(palabras):
            nw = _norm(w)
            if not nw:
                continue
            for k in range(j, min(j + 6, len(aw))):
                if aw[k][0] == nw or aw[k][0].startswith(nw) or (aw[k][0] and nw.startswith(aw[k][0])):
                    res[i] = (aw[k][1], aw[k][2]); j = k + 1
                    break
    if not any(res):
        pesos = [len(w) + (6 if w[-1:] in ".:?" else 3 if w[-1:] == "," else 1) for w in palabras]
        k = (total - 0.3) / sum(pesos); t = 0.15
        for i, p in enumerate(pesos):
            res[i] = (t, t + p * k * 0.9); t += p * k
        return res
    for i in range(n):
        if res[i] is None:
            prev = next((res[k][1] for k in range(i - 1, -1, -1) if res[k]), 0.0)
            nxt = next((res[k][0] for k in range(i + 1, n) if res[k]), total)
            res[i] = (prev, max(prev + 0.15, (prev + nxt) / 2))
    return res


# ---------- dibujo ----------
def fondo(pieza):
    img = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(img)
    for y in range(0, H, 46):
        d.line([(0, y), (W, y)], fill=INK2, width=1)
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(capa).text((W - 140, H - 420), "§", font=SERIF(1100), fill=(244, 239, 230, 12), anchor="mm")
    img = Image.alpha_composite(img.convert("RGBA"), capa).convert("RGB")
    d = ImageDraw.Draw(img)
    fu = SANSB(34)
    tw = d.textlength(pieza["serie"], font=fu)
    d.rounded_rectangle([(W - tw) / 2 - 28, 170, (W + tw) / 2 + 28, 234], radius=32, fill=LACRE)
    d.text((W / 2, 202), pieza["serie"], font=fu, fill=IVORY, anchor="mm")
    tam = 84
    while tam > 56 and max(d.textlength(l, font=SERIF(tam)) for l in pieza["titular"]) > W - 120:
        tam -= 2
    ft = SERIF(tam)
    y = 290
    for linea in pieza["titular"]:
        d.text((W / 2, y), linea, font=ft, fill=IVORY, anchor="mt")
        y += int(tam * 1.24)
    d.rectangle([W / 2 - 60, y + 26, W / 2 + 60, y + 32], fill=LACRE)
    d.text((W / 2, H - 150), "@hablaelderecho", font=SANSB(34), fill=IVORY, anchor="mm")
    d.text((W / 2, H - 100), "Voz generada con IA", font=SANS(26), fill=MUTED, anchor="mm")
    return img

def capa_avatar(pieza):
    """Para el modo avatar: franja superior con serie y titular, y pie con la firma, sobre degradados."""
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = Image.new("L", (1, H), 0)
    for y in range(H):
        if y < CABECERA + 90:
            g.putpixel((0, y), int(255 * min(1.0, (CABECERA + 90 - y) / 90)))
        elif y > H - 440:
            g.putpixel((0, y), int(215 * min(1.0, (y - (H - 440)) / 240)))
    capa.paste(Image.new("RGBA", (W, H), INK + (255,)), (0, 0), g.resize((W, H)))
    d = ImageDraw.Draw(capa)
    fu = SANSB(34)
    tw = d.textlength(pieza["serie"], font=fu)
    d.rounded_rectangle([(W - tw) / 2 - 26, 36, (W + tw) / 2 + 26, 96], radius=30, fill=LACRE)
    d.text((W / 2, 66), pieza["serie"], font=fu, fill=IVORY, anchor="mm")
    tam = 72
    while tam > 50 and max(d.textlength(l, font=SERIF(tam)) for l in pieza["titular"]) > W - 120:
        tam -= 2
    y = 122
    for linea in pieza["titular"]:
        d.text((W / 2, y), linea, font=SERIF(tam), fill=IVORY, anchor="mt")
        y += int(tam * 1.22)
    d.text((W / 2, H - 92), "@hablaelderecho", font=SANSB(32), fill=IVORY, anchor="mm")
    d.text((W / 2, H - 50), "Voz e imagen generadas con IA", font=SANS(24), fill=MUTED, anchor="mm")
    return capa


CABECERA = 300  # franja azul arriba para serie y titular: el video baja y la cara queda libre


class VideoFondo:
    """Lee el video de fondo cuadro a cuadro (1080x1920, 30 fps); al terminarse repite el último cuadro."""
    def __init__(self, ruta):
        self.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", ruta, "-vf",
                                   f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                                   f"crop={W}:{H - CABECERA}:0:0,pad={W}:{H}:0:{CABECERA}:color=0x0F1B2D,fps={FPS}",
                                   "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.ultimo = Image.new("RGB", (W, H), INK)
    def cuadro(self):
        b = self.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3:
            self.ultimo = Image.frombytes("RGB", (W, H), b)
        return self.ultimo.copy()


class Tomas:
    """Imágenes de apoyo (campo "tomas" del JSON): cada una entra cuando suena su palabra ("en"),
    ocupa la pantalla bajo la franja del titular con un zoom lento y se funde con la siguiente."""
    FUNDIDO = 0.4

    def __init__(self, lista, palabras, tw):
        self.items = []
        norm = [_norm(w) for w in palabras]
        desde = 0
        for i, tm in enumerate(lista):
            ruta = os.path.join(RAIZ, tm["imagen"])
            if not os.path.exists(ruta) and tm.get("url"):
                os.makedirs(os.path.dirname(ruta), exist_ok=True)
                try:
                    urllib.request.urlretrieve(tm["url"], ruta)
                except Exception as e:
                    print(f"No se pudo bajar {tm['url']}: {e}")
            if not os.path.exists(ruta):
                print(f"Falta la toma {tm['imagen']}; se omite"); continue
            ini = 0.0
            if i > 0 and tm.get("en"):
                obj = _norm(tm["en"].split()[0])
                for k in range(desde, len(norm)):
                    if norm[k] == obj or (obj and norm[k].startswith(obj)):
                        ini = tw[k][0]; desde = k + 1; break
            alto = H - CABECERA
            im = Image.open(ruta).convert("RGB")
            esc = max(W * 1.1 / im.width, alto * 1.1 / im.height)
            im = im.resize((int(im.width * esc), int(im.height * esc)), Image.LANCZOS)
            # oscurece un poco para que el texto con contorno se lea
            im = Image.blend(im, Image.new("RGB", im.size, INK), 0.28)
            self.items.append((ini, im))
        self.items.sort(key=lambda x: x[0])

    def _vista(self, im, p):
        alto = H - CABECERA
        s = 1.0 + 0.09 * p
        cw, ch = int(W * 1.1 / s), int(alto * 1.1 / s)
        x, y = (im.width - cw) // 2, (im.height - ch) // 2
        return im.crop((x, y, x + cw, y + ch)).resize((W, alto), Image.BILINEAR)

    def cuadro(self, t, total):
        img = Image.new("RGB", (W, H), INK)
        if not self.items:
            return img
        idx = max(i for i, (a, _) in enumerate(self.items) if a <= t) if self.items[0][0] <= t else 0
        ini, im = self.items[idx]
        fin = self.items[idx + 1][0] if idx + 1 < len(self.items) else total
        v = self._vista(im, (t - ini) / max(0.1, fin - ini))
        if idx > 0 and t - ini < self.FUNDIDO:
            pi, pim = self.items[idx - 1]
            prev = self._vista(pim, min(1.0, (t - pi) / max(0.1, ini - pi)))
            v = Image.blend(prev, v, (t - ini) / self.FUNDIDO)
        img.paste(v, (0, CABECERA))
        return img


def ease(p):
    p = max(0.0, min(1.0, p))
    return 1 - (1 - p) ** 3

def bloque(img, palabras, t, clave):
    """Texto grande centrado: el bloque que suena ahora, con entrada suave."""
    d = ImageDraw.Draw(img)
    fu = SANSB(96)
    lineas, actual = [], []
    for p in palabras:
        prueba = " ".join(x[0] for x in actual + [p])
        if actual and d.textlength(prueba, font=fu) > W - 160:
            lineas.append(actual); actual = [p]
        else:
            actual.append(p)
    if actual:
        lineas.append(actual)
    a = ease((t - palabras[0][1] + 0.05) / 0.25)
    dy = int(30 * (1 - a))
    y = L["bloque_y"] - len(lineas) * 62 + dy
    for linea in lineas:
        ancho = d.textlength(" ".join(x[0] for x in linea), font=fu)
        x = (W - ancho) / 2
        for w, a0, a1 in linea:
            limpio = re.sub(r"[^\wáéíóúñü%$-]", "", w.lower())
            base = LACRE if limpio and any(limpio.startswith(c) for c in clave) else IVORY
            col = base if t >= a0 - 0.05 else tuple(int(c * 0.45 + k * 0.55) for c, k in zip(base, INK))
            col = tuple(int(k + (c - k) * a) for c, k in zip(col, INK))
            d.text((x, y), w, font=fu, fill=col, stroke_width=L["contorno"], stroke_fill=INK)
            x += d.textlength(w + " ", font=fu)
        y += 124

STICKER = os.path.join(RAIZ, "video", "marca", "sticker.png")
CARA = os.path.join(RAIZ, "video", "marca", "cara.jpg")  # foto real de Juan Camilo (cuadrada)
GANCHO_CARA = 3.6  # segundos que la cara grande acompaña el gancho


def circulo(foto, d):
    f = foto.resize((d, d), Image.LANCZOS)
    m = Image.new("L", (d, d), 0)
    ImageDraw.Draw(m).ellipse([0, 0, d - 1, d - 1], fill=255)
    return f, m


def poner_cara(img, foto, t, handle_w, pequena=True):
    """Cara grande en el gancho y pequeña junto a la firma el resto del video."""
    d = ImageDraw.Draw(img)
    if t < GANCHO_CARA + 0.4:
        p = ease(t / 0.35) if t < GANCHO_CARA else 1 - ease((t - GANCHO_CARA) / 0.4)
        r = int(150 * (0.75 + 0.25 * p))
        if r > 10 and p > 0.02:
            capa = img.copy()
            dc = ImageDraw.Draw(capa)
            dc.ellipse([W / 2 - r - 10, 680 - r - 10, W / 2 + r + 10, 680 + r + 10], fill=LACRE)
            f, m = circulo(foto, 2 * r)
            capa.paste(f, (int(W / 2 - r), 680 - r), m)
            img = Image.blend(img, capa, p)
    if not pequena:
        return img
    f, m = circulo(foto, 76)
    x = int(W / 2 - handle_w / 2 - 96)
    d = ImageDraw.Draw(img)
    d.ellipse([x - 4, H - 150 - 42, x + 80, H - 150 + 42], fill=LACRE)
    img.paste(f, (x, H - 150 - 38), m)
    return img
CIERRE = 1.6  # segundos de cierre con la mascota, solo si existe el PNG


def marcas(pieza, palabras, tw):
    """Grafismos de edición (números, recuadros, alertas) que entran cuando suena la palabra indicada."""
    res, desde = [], 0
    norm = [_norm(w) for w in palabras]
    for m in pieza.get("edicion", []):
        exacto = m["en"].split()[0].lower()
        objetivo = _norm(exacto)
        for k in range(desde, len(norm)):
            if (palabras[k].lower() == exacto) if not exacto.isalnum() else \
               (norm[k] == objetivo or (objetivo and norm[k].startswith(objetivo))):
                ini = tw[k][0]
                res.append((ini, ini + m.get("dur", 3.0 if m.get("tipo") == "numero" else 3.6),
                            m.get("tipo", "recuadro"), m["texto"]))
                desde = k + 1
                break
    return res


def marca(img, tipo, texto, p):
    """Dibuja un grafismo con entrada tipo 'pop' (p de 0 a 1)."""
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    a = int(255 * min(1.0, p * 1.6))
    s = 0.7 + 0.3 * ease(p) + 0.06 * max(0.0, 1 - abs(p - 0.7) / 0.3)
    if tipo == "numero":
        r = int(105 * s)
        cx, cy = L["num"]
        fu = SANSB(int(130 * s))
        if d.textlength(texto, font=fu) <= 1.6 * r:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=LACRE + (a,))
            d.text((cx, cy), texto, font=fu, fill=IVORY + (a,), anchor="mm")
        else:
            # Cifra larga ("$560 mil", "10 años"): cápsula ajustada al texto, siempre dentro del cuadro.
            fu = SANSB(int(96 * s))
            ancho = d.textlength(texto, font=fu) + 70
            alto = int(150 * s)
            x1 = min(cx + r, W - 40)
            x0 = max(40, x1 - ancho)
            x1 = x0 + ancho
            d.rounded_rectangle([x0, cy - alto / 2, x1, cy + alto / 2], radius=alto // 2, fill=LACRE + (a,))
            d.text(((x0 + x1) / 2, cy), texto, font=fu, fill=IVORY + (a,), anchor="mm")
    else:
        fondo_c, texto_c = (IVORY, INK) if tipo == "recuadro" else (LACRE, IVORY)
        fu = SANSB(int(54 * s))
        lineas, actual = [], ""
        for w in texto.split():
            prueba = (actual + " " + w).strip()
            if actual and d.textlength(prueba, font=fu) > W - 260:
                lineas.append(actual); actual = w
            else:
                actual = prueba
        lineas.append(actual)
        ancho = max(d.textlength(l, font=fu) for l in lineas) + 80
        alto = len(lineas) * int(fu.size * 1.25) + 50
        y0 = L["recuadro_y"] - alto / 2
        d.rounded_rectangle([(W - ancho) / 2, y0, (W + ancho) / 2, y0 + alto], radius=28, fill=fondo_c + (a,))
        y = y0 + 25
        for l in lineas:
            d.text((W / 2, y), l, font=fu, fill=texto_c + (a,), anchor="mt")
            y += int(fu.size * 1.25)
    return Image.alpha_composite(img.convert("RGBA"), capa).convert("RGB")


def cierre_mascota(img, st, p):
    d = ImageDraw.Draw(img)
    col = tuple(int(k + (c - k) * min(1.0, p * 2)) for c, k in zip(IVORY, INK))
    d.text((W / 2, 820), "Sígueme para más", font=SANSB(64), fill=col, anchor="mm")
    esc = 0.6 + 0.4 * ease(p * 1.5)
    s2 = st.resize((max(1, int(st.width * esc)), max(1, int(st.height * esc))))
    img.paste(s2, (int((W - s2.width) / 2), int(1180 - s2.height / 2)), s2)


def golpe(img, p):
    """Pequeño zoom de entrada en cada bloque nuevo para que la imagen no quede quieta."""
    if p >= 1:
        return img
    s = 1.035 - 0.035 * ease(p)
    w2, h2 = int(W * s), int(H * s)
    g = img.resize((w2, h2), Image.BILINEAR)
    x, y = (w2 - W) // 2, (h2 - H) // 2
    return g.crop((x, y, x + W, y + H))


def fuente_final(img, texto, a):
    """Fuente al final, partida en líneas para que nunca se salga del ancho."""
    d = ImageDraw.Draw(img)
    col = tuple(int(k + (c - k) * a) for c, k in zip(MUTED, INK))
    fu = SANS(30)
    lineas, actual = [], ""
    for w in texto.split():
        prueba = (actual + " " + w).strip()
        if actual and d.textlength(prueba, font=fu) > W - 140:
            lineas.append(actual); actual = w
        else:
            actual = prueba
    lineas.append(actual)
    y = L["fuente_y"] - (len(lineas) - 1) * 40
    for l in lineas:
        d.text((W / 2, y), l, font=fu, fill=col, anchor="mm", stroke_width=L["contorno"] // 3, stroke_fill=INK)
        y += 40


# ---------- música ----------
def musica(perfil, total):
    import datetime as dt, glob
    pistas = sorted(glob.glob(os.path.join(RAIZ, "video", "musica", perfil, "*.mp3")))
    if not pistas:
        return None, 0.0
    pista = pistas[dt.date.today().timetuple().tm_yday % len(pistas)]
    ofs = 0.0
    try:
        cat = json.load(open(os.path.join(RAIZ, "video", "musica", "catalogo.json"), encoding="utf-8"))
        info = next(c for c in cat if c["archivo"].endswith(os.path.basename(pista)))
        ofs = max(info.get("entrada", 0), min(info.get("climax", 0) - total, duracion(pista) - total - 1))
        previos = [b for b in info.get("compases", []) if b <= ofs + 0.05]
        ofs = previos[-1] if previos else ofs
    except Exception:
        pass
    return pista, max(0.0, ofs)


# ---------- principal ----------
def main():
    pieza = json.load(open(sys.argv[1], encoding="utf-8"))
    salida = sys.argv[2] if len(sys.argv) > 2 else os.path.join(RAIZ, "redes", pieza["id"], "reel.mp4")
    tmp = os.path.join(RAIZ, "video", "salida", pieza["id"])
    os.makedirs(tmp, exist_ok=True)
    os.makedirs(os.path.dirname(salida), exist_ok=True)

    carpeta = os.path.join(RAIZ, "redes", pieza["id"])
    voz_mp3, voz_json = os.path.join(carpeta, "voz.mp3"), os.path.join(carpeta, "voz.json")
    avatar = os.path.join(carpeta, "avatar.mp4")
    mp3 = os.path.join(tmp, "voz.mp3")
    if os.environ.get("SOLO_VOZ") == "1":
        # Paso 1 del modo avatar: solo la voz (para el lip-sync en Higgsfield) y sus tiempos
        os.makedirs(carpeta, exist_ok=True)
        al = tts(pieza["guion"], voz_mp3)
        if al is None:
            sys.exit("Falta ELEVENLABS_API_KEY")
        json.dump(al, open(voz_json, "w"))
        print(f"Voz lista: redes/{pieza['id']}/voz.mp3 ({duracion(voz_mp3):.1f} s)")
        return
    if os.path.exists(voz_mp3):
        subprocess.run(["cp", voz_mp3, mp3], check=True)
        al = json.load(open(voz_json)) if os.path.exists(voz_json) else None
    else:
        al = tts(pieza["guion"], mp3)
    if al is None and not os.path.exists(voz_mp3):
        est = len(escrito(pieza["guion"])) / 15.0
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono",
                        "-t", f"{est:.2f}", mp3], check=True)
        print("Sin ELEVENLABS_API_KEY: audio en silencio y tiempos estimados")
    # La voz se procesa aparte: corta graves de golpe, nivela a -14 LUFS y limita picos.
    voz = os.path.join(tmp, "voz.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-af",
                    VOCES["principal"].get("procesado", "highpass=f=80,loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.89")
                    + ",aresample=48000", "-ac", "2", voz], check=True)
    dur_voz = duracion(voz)
    st = None
    if os.path.exists(STICKER):
        st = Image.open(STICKER).convert("RGBA")
        st.thumbnail((540, 540))
    total = dur_voz + 1.2 + (CIERRE if st else 0)

    palabras = escrito(pieza["guion"]).split()
    tw = tiempos_palabras(palabras, al, dur_voz)
    bloques, actual = [], []
    for w, (a, b) in zip(palabras, tw):
        actual.append((w, a, b))
        if len(actual) >= 4 or w[-1] in ".,:?":
            bloques.append(actual); actual = []
    if actual:
        bloques.append(actual)
    clave = {re.sub(r"[^\wáéíóúñü%$-]", "", c.lower()) for c in pieza.get("clave", [])}
    grafismos = marcas(pieza, palabras, tw)

    pista, ofs = musica(pieza.get("musica", "institucional"), total)
    mezcla = os.path.join(tmp, "mezcla.wav")
    if pista:
        mus = os.path.join(tmp, "mus.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{ofs:.2f}", "-t", f"{total:.2f}", "-i", pista,
                        "-af", f"aresample=48000,volume=0.22,afade=t=in:d=0.8,afade=t=out:st={total - 1.2:.2f}:d=1.2",
                        "-ac", "2", mus], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", voz, "-i", mus, "-filter_complex",
                        "[0:a]apad=whole_dur=" + f"{total:.2f}" + ",asplit=2[v][sc];"
                        "[1:a][sc]sidechaincompress=threshold=0.05:ratio=6:attack=20:release=300[m];"
                        "[v][m]amix=inputs=2:normalize=0:duration=longest[a]",
                        "-map", "[a]", "-t", f"{total:.2f}", mezcla], check=True)
        print(f"Música: {os.path.basename(pista)} desde el segundo {ofs:.1f}")
    else:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", voz, "-af", f"apad=whole_dur={total:.2f}", mezcla], check=True)

    modo_avatar = os.path.exists(avatar)
    modo_tomas = not modo_avatar and bool(pieza.get("tomas"))
    if modo_avatar or modo_tomas:
        L.update(bloque_y=1640, num=(W - 150, 650), contorno=7, recuadro_y=430, fuente_y=360)
        sup = capa_avatar(pieza)
    if modo_avatar:
        fondo_video = VideoFondo(avatar)
    if modo_tomas:
        tomas = Tomas(pieza["tomas"], palabras, tw)
    base = fondo(pieza)
    foto = Image.open(CARA).convert("RGB") if os.path.exists(CARA) and pieza.get("cara", True) and not modo_avatar else None
    handle_w = ImageDraw.Draw(base).textlength("@hablaelderecho", font=SANSB(34))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", mezcla, "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", salida]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    inicio_fuente = max(0.0, dur_voz - 4.0)
    for fr in range(int(total * FPS)):
        t = fr / FPS
        if modo_avatar or modo_tomas:
            img = (fondo_video.cuadro() if modo_avatar else tomas.cuadro(t, total)).convert("RGBA")
            img.alpha_composite(sup)
            img = img.convert("RGB")
        else:
            img = base.copy()
        activo = None
        for bl in bloques:
            if bl[0][1] - 0.08 <= t:
                activo = bl
        en_cierre = st is not None and t >= total - CIERRE
        if activo and not en_cierre:
            bloque(img, activo, t, clave)
        for ini, fin, tipo, texto in grafismos:
            if ini <= t < fin and not en_cierre:
                img = marca(img, tipo, texto, (t - ini) / 0.35)
        if pieza.get("fuente") and t >= inicio_fuente:
            fuente_final(img, pieza["fuente"], ease((t - inicio_fuente) / 0.5))
        if foto is not None and not en_cierre:
            img = poner_cara(img, foto, t, handle_w, pequena=not modo_tomas)
        if en_cierre:
            if modo_avatar or modo_tomas:  # oscurece el video para que la mascota y el texto se lean limpios
                pc = min(1.0, (t - (total - CIERRE)) / 0.3)
                img = Image.blend(img, Image.new("RGB", (W, H), INK), 0.82 * pc)
            cierre_mascota(img, st, (t - (total - CIERRE)) / CIERRE)
        # Sin zoom de pantalla completa: hacía saltar titular, firma y video cada bloque (reel del 7-dic).
        proc.stdin.write(img.tobytes())
    proc.stdin.close()
    proc.wait()
    print(f"Listo: {os.path.relpath(salida, RAIZ)} ({total:.1f} s)")


if __name__ == "__main__":
    main()
