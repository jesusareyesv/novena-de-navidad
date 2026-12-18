#!/usr/bin/env python3
"""Genera data/novena.json a partir de los archivos Markdown del repo.

Los .md son la fuente de verdad; el JSON es un derivado para que cualquier
página o app pueda renderizar la novena sin parsear Markdown.

Uso:
    python3 scripts/build_json.py          # regenera data/novena.json
    python3 scripts/build_json.py --check  # falla si el JSON está desactualizado

Solo usa la biblioteca estándar.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "novena.json"

# carpeta -> tipo de cada pieza en la secuencia de un día
COLECCIONES = {
    "oraciones": "oracion",
    "consideraciones": "consideracion",
    "cantos": "canto",
}

ORDINALES = ["primero", "segundo", "tercero", "cuarto", "quinto",
             "sexto", "séptimo", "octavo", "noveno"]

LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


def limpiar(texto: str) -> str:
    """Quita el formato Markdown en línea y deja texto plano."""
    texto = LINK_RE.sub(r"\1", texto)
    texto = re.sub(r"\*+", "", texto)
    texto = texto.rstrip("\\").strip()
    return texto


def parsear_estrofa(lineas: list[str]) -> dict:
    versos, estribillo = [], []
    en_estribillo = False
    for linea in lineas:
        if linea.lstrip().startswith("**"):
            en_estribillo = True
        # Una vez que empieza la negrita, el resto de la estrofa es estribillo.
        (estribillo if en_estribillo else versos).append(limpiar(linea))
    bloque = {"tipo": "estrofa", "versos": versos}
    if estribillo:
        bloque["estribillo"] = estribillo
    return bloque


def parsear_pieza(ruta: Path) -> dict:
    texto = ruta.read_text(encoding="utf-8")
    pieza: dict = {"id": ruta.stem, "archivo": ruta.relative_to(ROOT).as_posix()}

    comentario = re.search(r"<!--\s*(.*?)\s*-->", texto, re.S)
    if comentario:
        paginas = re.search(r"pp?\.\s*([\d–\-]+)", comentario.group(1))
        if paginas:
            pieza["paginas"] = paginas.group(1)
            # Lo que sigue a las páginas es una nota para quien reza.
            nota = comentario.group(1)[paginas.end():].lstrip(". ").strip()
            if nota:
                pieza["nota"] = nota
    texto = re.sub(r"<!--.*?-->", "", texto, flags=re.S)

    bloques: list[dict] = []
    for crudo in re.split(r"\n\s*\n", texto.strip()):
        lineas = [l for l in crudo.splitlines() if l.strip()]
        if not lineas:
            continue
        primera = lineas[0].strip()

        if primera.startswith("# "):
            pieza["titulo"] = primera[2:].strip()
            continue
        if primera == "---":
            continue
        if primera.startswith(">"):
            contenido = [re.sub(r"^>\s?", "", l) for l in lineas]
            contenido = [l for l in contenido if l.strip()]
            nota: dict = {"tipo": "nota"}
            # Si la primera línea está en negrita, es el título de la nota.
            if contenido and contenido[0].lstrip("✍️ ").startswith("**"):
                nota["titulo"] = limpiar(contenido.pop(0)).lstrip("✍️ ").rstrip(":")
            nota["versos"] = [limpiar(l) for l in contenido]
            bloques.append(nota)
            continue
        if all(l.lstrip().startswith("- ") for l in lineas):
            for l in lineas:
                m = LINK_RE.search(l)
                if m:
                    bloques.append({"tipo": "enlace", "texto": m.group(1), "url": m.group(2)})
            continue
        if len(lineas) == 1 and re.fullmatch(r"\*{2,3}[^*]+…\*{2,3}", primera):
            # Línea suelta en negrita terminada en "…": repetir el estribillo.
            bloques.append({"tipo": "repetir_estribillo", "texto": limpiar(primera)})
            continue
        if len(lineas) == 1 and re.fullmatch(r"\*\(?[^*]+\)?\*", primera):
            interior = limpiar(primera)
            if interior.startswith("(") and interior.endswith(")"):
                bloque = {"tipo": "indicacion", "texto": interior[1:-1].rstrip(".…").strip()}
                # La que va justo bajo el título es un subtítulo ("Para todos los días").
                if not bloques:
                    pieza["subtitulo"] = bloque["texto"]
                else:
                    bloques.append(bloque)
            else:
                pieza["subtitulo"] = interior
            continue
        if len(lineas) > 1 or primera.endswith("\\"):
            bloques.append(parsear_estrofa(lineas))
            continue
        bloques.append({"tipo": "parrafo", "texto": limpiar(" ".join(lineas))})

    pieza["bloques"] = bloques
    return pieza


def parsear_dia(ruta: Path, n: int) -> dict:
    texto = ruta.read_text(encoding="utf-8")
    titulo = re.search(r"^# (.+)$", texto, re.M).group(1)
    fecha = re.search(r"(\d+) de diciembre", titulo).group(1)
    secuencia = []
    for linea in texto.splitlines():
        m = re.match(r"^\d+\.\s+(.*)$", linea)
        if not m:
            continue
        item = m.group(1)
        enlace = LINK_RE.search(item)
        if not enlace:
            secuencia.append({"tipo": "indicacion", "texto": limpiar(item).rstrip(".")})
            continue
        destino = (ruta.parent / enlace.group(2)).resolve().relative_to(ROOT)
        coleccion = destino.parts[0]
        paso = {"tipo": COLECCIONES[coleccion], "coleccion": coleccion}
        if destino.stem != "README":  # enlace a la colección entera (p. ej. cantos/)
            paso["id"] = destino.stem
        detalle = item[enlace.end():].lstrip(": ").strip()
        if limpiar(detalle).strip("🎶 "):
            paso["detalle"] = limpiar(detalle)
        secuencia.append(paso)
    return {
        "numero": n,
        "nombre": ORDINALES[n - 1],
        "titulo": titulo,
        "fecha": f"12-{int(fecha):02d}",
        "archivo": ruta.relative_to(ROOT).as_posix(),
        "secuencia": secuencia,
    }


def construir() -> dict:
    datos: dict = {
        "titulo": "Novena de Navidad",
        "descripcion": "Transcripción del librillo «Novena de Navidad». Se reza del 16 al 24 de diciembre.",
        "generado_desde": "Archivos Markdown del repositorio (scripts/build_json.py). No editar a mano.",
        "dias": [parsear_dia(ROOT / "novena" / f"dia-{n}.md", n) for n in range(1, 10)],
    }
    for carpeta in COLECCIONES:
        piezas = {}
        for ruta in sorted((ROOT / carpeta).glob("*.md")):
            if ruta.name == "README.md":
                continue
            piezas[ruta.stem] = parsear_pieza(ruta)
        datos[carpeta] = piezas
    return datos


def main() -> int:
    salida = json.dumps(construir(), ensure_ascii=False, indent=2) + "\n"
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != salida:
            print("data/novena.json está desactualizado. Corre: python3 scripts/build_json.py")
            return 1
        print("data/novena.json está al día.")
        return 0
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(salida, encoding="utf-8")
    print(f"Escrito {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
