#!/usr/bin/env python3
"""Genera la sección de teoría de index.html a partir de contenido/*.md.

Cada archivo es un grupo desplegable (front matter: bloque, titulo, bajada).
Cada título "## ..." adentro es un tema desplegable.
Uso: python3 build.py
"""
import html, pathlib, re
import markdown

RAIZ = pathlib.Path(__file__).parent
INI, FIN = "<!-- TEORIA:INICIO -->", "<!-- TEORIA:FIN -->"

def slug(t):
    t = t.lower()
    for a, b in zip("áéíóúüñ", "aeiouun"):
        t = t.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")

def md_a_html(texto):
    # "Es falso" y "La verdad" van en párrafos separados
    texto = re.sub(r"\n(\*\*La verdad:\*\*)", r"\n\n\1", texto)
    h = markdown.markdown(texto)
    h = h.replace("<p><strong>Es falso:</strong>", '<p class="mito"><strong>Es falso:</strong>')
    h = h.replace("<p><strong>La verdad:</strong>", '<p class="verdad"><strong>La verdad:</strong>')
    h = h.replace('<a href="http', '<a target="_blank" rel="noopener noreferrer" href="http')
    return h

def grupo(path):
    raw = path.read_text(encoding="utf-8")
    _, fm, cuerpo = raw.split("---", 2)
    meta = dict(l.split(":", 1) for l in fm.strip().splitlines())
    meta = {k.strip(): v.strip() for k, v in meta.items()}
    partes = re.split(r"^## (.+)$", cuerpo, flags=re.M)
    secciones = [(partes[i].strip(), partes[i + 1].strip()) for i in range(1, len(partes), 2)]
    gid = "teoria-" + slug(meta["titulo"])
    out = [f'      <details class="bloque" id="{gid}">',
           f'        <summary><span>{html.escape(meta["titulo"])}<small>{html.escape(meta.get("bajada", ""))}</small></span></summary>',
           '        <div class="bloque-cuerpo">']
    if len(secciones) == 1:
        out.append(f'          <div class="tema-cuerpo directo">{md_a_html(secciones[0][1])}</div>')
    else:
        for titulo, texto in secciones:
            out.append('          <details class="tema">')
            out.append(f'            <summary>{html.escape(titulo)}</summary>')
            out.append(f'            <div class="tema-cuerpo">{md_a_html(texto)}</div>')
            out.append('          </details>')
    out += ['        </div>', '      </details>']
    return "\n".join(out)

archivos = sorted((RAIZ / "contenido").glob("*.md"))
bloques = "\n\n".join(grupo(p) for p in archivos)
idx = RAIZ / "index.html"
s = idx.read_text(encoding="utf-8")
a, b = s.index(INI) + len(INI), s.index(FIN)
idx.write_text(s[:a] + "\n" + bloques + "\n" + s[b:], encoding="utf-8")
print(f"{len(archivos)} grupos generados")
