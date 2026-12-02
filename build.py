"""Rearma web/index.html y web/m/ desde captions.json y para-subir/. Uso: python -I web/build.py"""
import html, json, re, shutil, subprocess
from pathlib import Path

W = Path(__file__).resolve().parent
S = W.parent
P = S / "para-subir"
FUENTE = {
    "historia-1.jpg": "historia-mie02-que-auto-tenes.jpg", "historia-2.jpg": "historia-jue03-aire-enfria.jpg",
    "historia-3.jpg": "historia-vie04-estas-lejos.jpg", "historia-4.jpg": "historia-lun07-que-pieza-buscas.jpg",
    "reel-1.mp4": "mie02-reel1-una-pieza.mp4", "reel-4.mp4": "jue03-reel-una-de-estas.mp4",
    "reel-2.mp4": "vie04-reel2-viajo-500-km.mp4", "reel-3.mp4": "sab05-reel3-a-pie-en-la-ruta.mp4",
    "reel-5.mp4": "dom06-reel-meme-a-pie.mp4", "reel-7.mp4": "mar08-reel-meme-la-pieza.mp4",
}
for i in range(1, 6):
    FUENTE[f"carrusel-{i}.jpg"] = f"jue03-carrusel-calor-{i}.jpg"
    FUENTE[f"motores-{i}.jpg"] = f"sab05-carrusel-motores-{i}.jpg"

caps = json.loads((S / "captions.json").read_text(encoding="utf-8"))
m = W / "m"
for f in m.glob("oblea-*.jpg"):
    f.unlink()
for f in m.glob("reel-6.*"):
    f.unlink()

secs = []
for c in caps:
    day = c["day"]
    if c["media"][0].startswith("carrusel-"):
        day = day.replace("19:30", "13:00")
    for name in c["media"]:
        src = P / ("ig/" + FUENTE[name] if name.endswith(".mp4") else FUENTE[name])
        shutil.copy(src, m / name)
        if name.endswith(".mp4"):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", str(src), "-frames:v", "1",
                            "-vf", "scale=540:-1", str(m / name.replace(".mp4", ".jpg"))], check=True)
    first = c["media"][0]
    if first.endswith(".mp4"):
        media = f'<video controls playsinline preload="none" poster="m/{first[:-4]}.jpg" src="m/{first}"></video>'
    elif first.startswith("historia"):
        media = f'<div class="row st"><img src="m/{first}" alt=""></div>'
    else:
        media = '<div class="row">' + "".join(f'<img src="m/{x}" alt="">' for x in c["media"]) + "</div>"
    cap = f'<div class="cap">{html.escape(c["cap"])}</div>' if c["cap"] else ""
    secs.append(f'<section><div class="day">{html.escape(day)}</div><div class="media">{media}</div>{cap}</section>')
    assert not re.search(r"oblea|desarm|rudac", c["cap"], re.I)

idx = (W / "index.html").read_text(encoding="utf-8")
head, rest = idx.split("<main>", 1)
tail = rest.split("</main>", 1)[1]
(W / "index.html").write_text(head + "<main>\n" + "\n".join(secs) + "\n</main>" + tail, encoding="utf-8")
print("ok", len(secs), "secciones")
