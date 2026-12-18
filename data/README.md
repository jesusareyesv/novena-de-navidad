# `data/novena.json`

Toda la novena en un solo JSON, pensado para que una página web o una app la muestre sin tener que leer Markdown.

> ⚠️ **No se edita a mano.** Se genera a partir de los `.md` con `python3 scripts/build_json.py`.

## Estructura

```jsonc
{
  "titulo": "Novena de Navidad",
  "descripcion": "…",
  "dias": [                       // 9 elementos, en orden
    {
      "numero": 1,
      "nombre": "primero",
      "titulo": "Día primero — 16 de diciembre",
      "fecha": "12-16",           // MM-DD
      "secuencia": [              // lo que se reza ese día, en orden
        { "tipo": "indicacion", "texto": "Señal de la cruz" },
        { "tipo": "oracion", "coleccion": "oraciones", "id": "oracion-para-todos-los-dias",
          "detalle": "«Benignísimo Dios…» y tres Glorias." },
        { "tipo": "consideracion", "coleccion": "consideraciones", "id": "dia-1" },
        { "tipo": "canto", "coleccion": "cantos" }   // sin "id" = elegir cualquier canto
      ]
    }
  ],
  "oraciones":       { "<id>": Pieza },
  "consideraciones": { "<id>": Pieza },
  "cantos":          { "<id>": Pieza }
}
```

Para mostrar un paso: `datos[paso.coleccion][paso.id]`.

### Pieza

```jsonc
{
  "id": "aspiraciones",
  "titulo": "Aspiraciones para la venida del Niño",
  "subtitulo": "Para todos los días",   // opcional
  "paginas": "5–10",                    // opcional: páginas del librillo
  "nota": "…",                          // opcional: nota para quien reza
  "bloques": [ Bloque, … ]
}
```

### Bloque (según `tipo`)

| `tipo` | Campos | Cómo mostrarlo |
|---|---|---|
| `parrafo` | `texto` | Párrafo de prosa |
| `estrofa` | `versos[]`, `estribillo[]` (opcional) | Un verso por línea; el estribillo resaltado (todos lo responden) |
| `repetir_estribillo` | `texto` | Indica que se repite el estribillo (p. ej. «Tutaina tuturumá…») |
| `indicacion` | `texto` | Instrucción en cursiva, p. ej. «Nueve veces el Avemaría» |
| `nota` | `titulo` (opcional), `versos[]` | Recuadro aparte (p. ej. la nota a mano de mamá) |
| `enlace` | `texto`, `url` | Enlace externo |

El texto va en plano, sin formato Markdown.
