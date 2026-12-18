# AGENTS.md

Guía para quien quiera modificar este repo (personas o asistentes de IA).

## Qué es

La *Novena de Navidad* transcrita del librillo familiar, en Markdown y en español. Se reza del 16 al 24 de diciembre. No hay app ni dependencias: solo texto, más un script en Python (biblioteca estándar) que genera un JSON.

## Estructura

| Carpeta | Contenido |
|---|---|
| `oraciones/` | Oraciones que se repiten todos los días |
| `consideraciones/` | `dia-1.md` … `dia-9.md`: la reflexión propia de cada día |
| `cantos/` | Villancicos; `cantos/README.md` es su índice |
| `novena/` | `dia-1.md` … `dia-9.md`: cada día es una lista ordenada de enlaces a las piezas anteriores; `como-rezar.md` explica el orden |
| `data/novena.json` | **Generado.** Todo el contenido en JSON (formato en `data/README.md`) |
| `scripts/build_json.py` | Genera el JSON a partir de los `.md` |

**Los `.md` son la fuente de verdad.** El texto de cada pieza vive en un solo archivo; `novena/` solo enlaza, nunca copia texto.

## Reglas importantes

1. **Después de cambiar cualquier `.md`, regenera el JSON** y súbelo en el mismo commit:
   ```sh
   python3 scripts/build_json.py
   ```
   Un GitHub Action (`.github/workflows/json.yml`) falla si `data/novena.json` está desactualizado. Para comprobarlo localmente: `python3 scripts/build_json.py --check`.
2. **No edites `data/novena.json` a mano.**
3. **Respeta el texto del librillo.** Solo se corrigen erratas evidentes de imprenta y signos de apertura (¡ ¿). No se moderniza el lenguaje (vos, vuestro, «Nazareth») ni se reescriben frases aunque suenen raras.
4. **No copies letras con derechos de autor** (p. ej. *El Tamborilero*): solo título, créditos y enlaces.
5. Nombres de archivo en minúsculas, sin tildes y con guiones: `vamos-pastores.md`.

## Convenciones de Markdown (el script depende de ellas)

- `# Título` en la primera línea.
- Comentario con las páginas del librillo: `<!-- Librillo, pp. 12–13 -->`. Si después viene texto (`<!-- Librillo, pp. 5–10. Nota… -->`), pasa al campo `nota`.
- Subtítulo: una línea sola en cursiva justo después del título, `*(Para todos los días)*` o `*Villancico tradicional*`.
- Indicación dentro del texto: línea sola `*(Nueve veces el Avemaría)*`.
- Prosa: párrafos separados por una línea en blanco.
- Versos: cada línea termina en `\` (salto forzado); estrofas separadas por una línea en blanco.
- Estribillo: en negrita (`**…**` o `***…***`). Si la negrita empieza a mitad de la estrofa, desde ahí hasta el final es estribillo.
- Repetir estribillo: línea sola en negrita que termina en `…`, p. ej. `**Tutaina tuturumá…**`.
- Notas aparte: bloque `>`; si la primera línea va en negrita, es el título de la nota.
- Enlaces externos: lista `- [texto](url)`.

## Tareas comunes

- **Agregar un villancico:** crea `cantos/nombre.md` con las convenciones de arriba, agrega una fila en `cantos/README.md` y regenera el JSON.
- **Agregar una oración a todos los días:** crea el archivo en `oraciones/`, agrega el paso en los 9 `novena/dia-N.md` (mismo lugar en cada uno), en `novena/como-rezar.md` y en el README, y regenera el JSON.
- **Corregir una errata:** edita solo el archivo de la pieza y regenera el JSON.

## Verificación antes de hacer commit

```sh
python3 scripts/build_json.py --check
# enlaces internos rotos (no debería imprimir nada):
for f in $(git ls-files '*.md'); do d=$(dirname "$f"); grep -o '](\([^)#]*\.md\))' "$f" | sed 's/^](//; s/)$//' | while read -r l; do [ -f "$d/$l" ] || echo "ROTO: $f -> $l"; done; done
```

## Ojo: el repo usa hashes SHA-256

El repo se creó con `--object-format=sha256` (los hashes de commit tienen 64 caracteres). Por eso **`actions/checkout` no funciona** ("couldn't find remote ref"): el workflow descarga el repo a mano con `git init --object-format=sha256`. Cualquier workflow nuevo tiene que hacer lo mismo.

## Commits

Mensajes en español, cortos y descriptivos. Sin líneas `Co-Authored-By` de asistentes de IA.
