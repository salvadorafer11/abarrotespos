"""Genera docs/reporte-final.pdf a partir de docs/reporte-final.md.

    python docs/generar_reporte_pdf.py

Convierte el Markdown a HTML (títulos, párrafos, listas, tablas, citas, código, imágenes y
bloques de HTML) y lo imprime a PDF con Edge o Chrome en modo sin ventana. No necesita
instalar nada: usa el navegador que ya trae Windows. Para cambiar el reporte se edita el
Markdown y se vuelve a correr este script.
"""

import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

DOCS = Path(__file__).resolve().parent
ORIGEN = DOCS / "reporte-final.md"
DESTINO = DOCS / "reporte-final.pdf"
NAVEGADORES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "msedge", "google-chrome", "chromium", "chromium-browser", "chrome",
]

ESTILO = """
@page { size: letter; margin: 2.1cm 2cm 2.2cm;
  @bottom-left { content: "AbarrotesPOS · Reporte técnico final"; font: 8pt 'Segoe UI', sans-serif;
                 color: #64748B; }
  @bottom-right { content: "Página " counter(page) " de " counter(pages);
                  font: 8pt 'Segoe UI', sans-serif; color: #64748B; } }
@page :first { @bottom-left { content: none; } @bottom-right { content: none; } }
* { box-sizing: border-box; }
body { font-family: 'Segoe UI', Calibri, Arial, sans-serif; font-size: 10.2pt; line-height: 1.5;
  color: #1E293B; }
h1 { font-size: 19pt; color: #0F172A; margin: 0 0 .35em; letter-spacing: -.01em; }
h2 { font-size: 14.5pt; color: #0F172A; margin: 1.5em 0 .45em; padding-bottom: .2em;
  border-bottom: 2px solid #2563EB; break-after: avoid; }
h3 { font-size: 11.5pt; color: #1D4ED8; margin: 1.15em 0 .35em; break-after: avoid; }
p { margin: .45em 0; text-align: justify; }
ul, ol { margin: .4em 0 .55em 1.3em; padding: 0; }
li { margin: .18em 0; }
strong { color: #0F172A; }
code { font-family: Consolas, 'Cascadia Mono', monospace; font-size: 8.8pt; background: #F1F5F9;
  padding: .05em .3em; border-radius: 3px; }
pre { background: #F1F5F9; border-left: 3px solid #2563EB; padding: .6em .8em; font-size: 8.5pt;
  white-space: pre-wrap; break-inside: avoid; }
pre code { background: none; padding: 0; }
blockquote { margin: .7em 0; padding: .55em .9em; background: #EFF6FF;
  border-left: 4px solid #2563EB; border-radius: 0 6px 6px 0; break-inside: avoid; }
blockquote p { margin: .2em 0; }
table { width: 100%; border-collapse: collapse; margin: .6em 0 .9em; font-size: 8.7pt;
  break-inside: auto; }
tr { break-inside: avoid; }
th { background: #1E3A8A; color: #FFFFFF; text-align: left; padding: .38em .5em; font-weight: 600; }
td { padding: .34em .5em; border-bottom: 1px solid #E2E8F0; vertical-align: top; }
tbody tr:nth-child(even) td { background: #F8FAFC; }
a { color: #1D4ED8; text-decoration: none; }
figure { margin: .8em 0 1em; text-align: center; break-inside: avoid; }
figure img { max-width: 100%; max-height: 8.2cm; border: 1px solid #E2E8F0; border-radius: 6px; }
figcaption { font-size: 8.5pt; color: #64748B; margin-top: .3em; }
.salto { break-after: page; }
.portada { height: 22.5cm; display: flex; flex-direction: column; justify-content: center;
  break-after: page; }
.portada .etiqueta { font-size: 9pt; font-weight: 700; letter-spacing: .18em; color: #2563EB; }
.portada h1 { font-size: 30pt; margin: .25em 0 .1em; }
.portada .sub { font-size: 14pt; color: #475569; margin-bottom: 1.6em; }
.portada table { width: auto; font-size: 10pt; }
.portada td { border: 0; padding: .25em 1.2em .25em 0; background: none !important; }
.portada td:first-child { color: #64748B; font-weight: 600; }
.aviso-portada { margin-top: 2em; font-size: 9pt; color: #475569; max-width: 15cm; }
.flujo { display: flex; align-items: stretch; gap: .35em; margin: .8em 0 1em; break-inside: avoid; }
.caja { flex: 1; border: 1.5px solid #93C5FD; background: #EFF6FF; border-radius: 8px;
  padding: .5em .55em; font-size: 8.2pt; line-height: 1.35; }
.caja b { display: block; font-size: 9.2pt; color: #1E3A8A; margin-bottom: .2em; }
.caja.cuarentena { border-color: #FCA5A5; background: #FEF2F2; }
.caja.cuarentena b { color: #991B1B; }
.flecha { align-self: center; color: #2563EB; font-weight: 700; font-size: 13pt; }
"""


def en_linea(texto):
    """Formato dentro de una línea: código, negritas, cursivas y enlaces."""
    partes = re.split(r"(`[^`]+`)", texto)
    salida = []
    for parte in partes:
        if parte.startswith("`") and parte.endswith("`") and len(parte) > 1:
            salida.append(f"<code>{html.escape(parte[1:-1])}</code>")
            continue
        t = html.escape(parte, quote=False)
        t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', t)
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
        salida.append(t)
    return "".join(salida)


def tabla(filas):
    celdas = [[c.strip() for c in f.strip().strip("|").split("|")] for f in filas]
    cabeza, cuerpo = celdas[0], celdas[2:]
    th = "".join(f"<th>{en_linea(c)}</th>" for c in cabeza)
    trs = "".join("<tr>" + "".join(f"<td>{en_linea(c)}</td>" for c in f) + "</tr>"
                  for f in cuerpo)
    return f"<table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>"


def a_html(md, base):
    lineas, salida, i = md.splitlines(), [], 0
    while i < len(lineas):
        linea = lineas[i]
        if not linea.strip():
            i += 1
        elif linea.lstrip().startswith("<"):  # bloque de HTML tal cual, hasta línea vacía
            bloque = []
            while i < len(lineas) and lineas[i].strip():
                bloque.append(lineas[i])
                i += 1
            salida.append("\n".join(bloque))
        elif linea.startswith("```"):
            i += 1
            codigo = []
            while i < len(lineas) and not lineas[i].startswith("```"):
                codigo.append(lineas[i])
                i += 1
            i += 1
            salida.append(f"<pre><code>{html.escape(chr(10).join(codigo))}</code></pre>")
        elif m := re.match(r"(#{1,3}) (.+)", linea):
            nivel = len(m.group(1))
            salida.append(f"<h{nivel}>{en_linea(m.group(2))}</h{nivel}>")
            i += 1
        elif m := re.match(r"!\[([^\]]*)\]\(([^)]+)\)", linea.strip()):
            ruta = (base / m.group(2)).resolve().as_uri()
            salida.append(f'<figure><img src="{ruta}" alt="{html.escape(m.group(1))}">'
                          f"<figcaption>{en_linea(m.group(1))}</figcaption></figure>")
            i += 1
        elif linea.startswith("|"):
            filas = []
            while i < len(lineas) and lineas[i].startswith("|"):
                filas.append(lineas[i])
                i += 1
            salida.append(tabla(filas))
        elif linea.startswith(">"):
            cita = []
            while i < len(lineas) and lineas[i].startswith(">"):
                cita.append(lineas[i][1:].strip())
                i += 1
            parrafos = "".join(f"<p>{en_linea(p)}</p>" for p in " ".join(cita).split("  ") if p)
            salida.append(f"<blockquote>{parrafos}</blockquote>")
        elif re.match(r"(- |\d+\. )", linea):
            ordenada = bool(re.match(r"\d+\. ", linea))
            items = []
            while i < len(lineas) and re.match(r"(- |\d+\. |   )", lineas[i]):
                if re.match(r"(- |\d+\. )", lineas[i]):
                    items.append(re.sub(r"^(- |\d+\. )", "", lineas[i]))
                else:  # continuación del punto anterior
                    items[-1] += " " + lineas[i].strip()
                i += 1
            etiqueta = "ol" if ordenada else "ul"
            salida.append(f"<{etiqueta}>" + "".join(f"<li>{en_linea(t)}</li>" for t in items)
                          + f"</{etiqueta}>")
        else:
            parrafo = []
            while (i < len(lineas) and lineas[i].strip()
                   and not re.match(r"(#{1,3} |\||>|- |\d+\. |```|<|!\[)", lineas[i])):
                parrafo.append(lineas[i].strip())
                i += 1
            salida.append(f"<p>{en_linea(' '.join(parrafo))}</p>")
    return "\n".join(salida)


def navegador():
    for candidato in NAVEGADORES:
        ruta = shutil.which(candidato) or (candidato if os.path.exists(candidato) else None)
        if ruta:
            return ruta
    sys.exit("No encontré Edge ni Chrome para imprimir el PDF.")


def main():
    cuerpo = a_html(ORIGEN.read_text(encoding="utf-8"), ORIGEN.parent)
    documento = (f'<!doctype html><html lang="es"><head><meta charset="utf-8">'
                 f"<title>Reporte técnico final · AbarrotesPOS</title><style>{ESTILO}</style>"
                 f"</head><body>{cuerpo}</body></html>")
    with tempfile.TemporaryDirectory() as tmp:
        pagina = Path(tmp) / "reporte.html"
        pagina.write_text(documento, encoding="utf-8")
        subprocess.run([navegador(), "--headless=new", "--disable-gpu",
                        "--no-pdf-header-footer", "--allow-file-access-from-files",
                        f"--user-data-dir={Path(tmp) / 'perfil'}",
                        f"--print-to-pdf={DESTINO}", pagina.as_uri()],
                       check=True, capture_output=True, timeout=180)
    print(f"Listo: {DESTINO} ({DESTINO.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
