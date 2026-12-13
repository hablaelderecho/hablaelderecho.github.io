"""Cambia el fondo de un video del avatar (después del lip-sync).

Recorta a Juan Camilo con un modelo de segmentación de personas (rembg, u2net_human_seg),
lo pone sobre una foto real desenfocada y, si se pide, deja el borde inferior del fondo
por delante (escritorio). Conserva el audio del video de entrada.

Uso:
  python video/componer_fondo.py ENTRADA.mp4 FONDO.jpg SALIDA.mp4 [--escritorio 0.75]
        [--blur 14] [--brillo 1.0] [--calidez 1.0] [--subir 0] [--prueba 5]

Requiere: pip install "rembg[cpu]" opencv-python-headless numpy
"""
import argparse, subprocess, json, sys
import numpy as np, cv2
from rembg import remove, new_session


def info(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate", "-of", "json", path])
    s = json.loads(out)["streams"][0]
    n, d = s["r_frame_rate"].split("/")
    return s["width"], s["height"], float(n) / float(d)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada"); ap.add_argument("fondo"); ap.add_argument("salida")
    ap.add_argument("--escritorio", type=float, default=None,
                    help="fracción de la altura desde la que el fondo queda por delante")
    ap.add_argument("--blur", type=float, default=14)
    ap.add_argument("--brillo", type=float, default=1.0)
    ap.add_argument("--calidez", type=float, default=1.0, help=">1 más cálido")
    ap.add_argument("--prueba", type=float, default=None, help="solo los primeros N segundos")
    ap.add_argument("--subir", type=int, default=0,
                    help="sube a la persona N píxeles (máx. 300: el reel recorta 300 abajo)")
    a = ap.parse_args()

    W, H, fps = info(a.entrada)
    bg = cv2.cvtColor(cv2.imread(a.fondo), cv2.COLOR_BGR2RGB)
    bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_LANCZOS4)
    fondo = cv2.GaussianBlur(bg, (0, 0), a.blur).astype(np.float32)
    frente = None
    if a.escritorio:
        y0 = int(H * a.escritorio)
        fm = np.zeros((H, W), np.float32); fm[y0:, :] = 1
        fm = cv2.GaussianBlur(fm, (0, 0), 3)[..., None]
        frente = (cv2.GaussianBlur(bg, (0, 0), a.blur * 0.4).astype(np.float32), fm)
    ajuste = np.array([a.calidez, 1.0, 2.0 - a.calidez], np.float32) * a.brillo
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H * 0.42) / (H / 2)) ** 2)
    vineta = (1 - 0.35 * np.clip(r - 0.6, 0, 1) ** 1.5)[..., None].astype(np.float32)

    ses = new_session("u2net_human_seg")
    dur = ["-t", str(a.prueba)] if a.prueba else []
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.entrada, *dur, "-f", "rawvideo",
                            "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-i", a.entrada, *dur,
        "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
        "-movflags", "+faststart", a.salida], stdin=subprocess.PIPE)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    prev = None; n = 0
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        m = np.asarray(remove(f, session=ses, only_mask=True)).astype(np.float32) / 255.0
        if a.subir:
            n_ = min(a.subir, 300)
            f = np.concatenate([f[n_:], np.repeat(f[-1:], n_, axis=0)])
            m = np.concatenate([m[n_:], np.repeat(m[-1:], n_, axis=0)])
        m = cv2.erode(m, k, iterations=1)                # quita el halo de la pared
        if prev is not None:
            m = 0.75 * m + 0.25 * prev                    # menos parpadeo en los bordes
        prev = m
        m = cv2.GaussianBlur(m, (0, 0), 1.5)[..., None]
        p = f.astype(np.float32) * ajuste
        out = p * m + fondo * (1 - m)
        if frente is not None:
            fr, fm = frente; out = fr * fm + out * (1 - fm)
        out = np.clip(out * vineta, 0, 255).astype(np.uint8)
        enc.stdin.write(out.tobytes()); n += 1
        if n % 150 == 0:
            print(f"{n} cuadros", file=sys.stderr, flush=True)
    enc.stdin.close(); enc.wait(); dec.wait()
    print(f"Listo: {a.salida} ({n} cuadros)")


if __name__ == "__main__":
    main()
