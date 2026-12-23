# Knowledge Atlas Skills

[English](README.md) · [简体中文](README.zh-CN.md) · [Français](README.fr.md) · [Português](README.pt.md) · **Español**

Dos skills de agente que te ayudan a aprender casi cualquier cosa:

| Skill | Carpeta | Qué hace |
|---|---|---|
| **Knowledge Atlas** (mapa de conocimiento) | `skills/knowledge-atlas` | Convierte fragmentos sueltos («solo conozco Amazon y Shopify…») en un mapa de cuatro capas: panorama → lista de conceptos → cómo se conectan → por dónde empezar. Genera un grafo HTML interactivo y un resumen en Markdown editable. |
| **Concept Orbit 3D** (visualización de conocimiento) | `skills/concept-orbit-3d` | Convierte una idea abstracta, espacial o mecánica (bicapa lipídica, mitocondria, engranajes, topología de red…) en una explicación 3D interactiva de 3 a 5 escenas, en un solo archivo HTML que funciona sin conexión. |

Los dos skills siguen el formato [Agent Skills](https://agentskills.io) (`SKILL.md` + `references/` + `assets/` + `scripts/`) y se crearon y probaron para **WorkBuddy**; la misma estructura funciona también en Claude Code, Codex y otros agentes compatibles con `SKILL.md`.

## Míralo antes de instalar

Abre los ejemplos incluidos directamente en el navegador: sin build y sin red:

- `examples/cross-border-ecommerce/map/index.html` — Knowledge Atlas sobre comercio electrónico transfronterizo (18 conceptos, 5 ramas, 32 relaciones, 4 etapas de aprendizaje)
- `examples/cell-membrane/index.html` — Concept Orbit 3D sobre la membrana celular y el transporte (4 escenas; arrastra para girar, rueda para acercar, `←`/`→` para cambiar de escena)

Las fuentes editables están al lado (`map.json`, `scene.js`): cada HTML se genera a partir de esos archivos con el script de build del propio skill.

## Instalación

```bash
git clone https://github.com/<you>/knowledge-atlas-skills.git
cd knowledge-atlas-skills
./install.sh                       # instala ambos skills en ~/.workbuddy/skills
# ./install.sh ~/.claude/skills    # o cualquier otra carpeta Agent Skills
```

Instalación manual: copia `skills/knowledge-atlas` y `skills/concept-orbit-3d` en la carpeta de skills de tu agente (en WorkBuddy: `~/.workbuddy/skills/`) y reinicia o abre una conversación nueva para que se indexen.

**Requisitos**

- Python 3.9+ (solo biblioteca estándar, sin `pip install`)
- Node.js es opcional: solo se usa para comprobar la sintaxis de `scene.js` antes del build
- Red únicamente en el **primer** build 3D: `three.js` r128 y `OrbitControls` (~630 KB) se descargan una vez y se guardan en `assets/` del skill; después todo funciona sin conexión. El repositorio no incluye esos archivos a propósito. Las descargas están fijadas a three.js r128 y se verifican con una suma SHA-256 integrada.

## Inicio rápido

Solo describe lo que quieres aprender, en cualquier idioma. Ejemplos:

**Knowledge Atlas**

- `知识地图：我想了解跨境电商，只知道亚马逊和独立站。`
- `Make me a knowledge map of rental housing for a fresh graduate in China.`
- `Hazme un mapa de conocimiento del comercio electrónico transfronterizo; solo conozco Amazon y Shopify.`
- `Quiero entender el desarrollo full-stack: ¿por dónde empiezo y qué puedo dejar para después?`

**Concept Orbit 3D**

- `知识可视化：把磷脂双分子层做成 3D 演示，分几幕讲清楚。`
- `Explícame la bicapa lipídica en 3D, en varias escenas.`
- `Visualize how a four-stroke engine works as an interactive 3D scene.`
- `Convierte el handshake de TCP en una explicación 3D que pueda girar.`

Los dos skills se combinan: primero el mapa para ubicar el tema y después el 3D para acercarte al concepto que solo se entiende en el espacio. El `SKILL.md` de cada uno indica cuándo pasar al otro.

## Cómo funciona Knowledge Atlas

El agente escribe un único archivo de datos (`map.json`) y ejecuta `scripts/build_map.py`; el script valida el JSON y produce `index.html` + `map.md`. Cuatro capas, siempre completas:

| Capa | Pregunta que responde | Qué obtiene quien aprende |
|---|---|---|
| 1 · Panorama | ¿Qué hay en este campo? ¿Dónde estoy? | Alcance, ramas principales y la posición de cada fragmento aportado por el usuario |
| 2 · Lista de conceptos | ¿Qué es exactamente cada parte? | Definición en lenguaje llano, qué decisión orienta, error típico, pregunta de autoevaluación, prioridad (`must` / `optional` / `later`) |
| 3 · Mecanismos | ¿Por qué están conectadas estas cosas? | Relaciones tipadas (depende de, causa, contiene, restringe, compensa, contrasta, fluye, paralelo) y cadenas causales |
| 4 · Ruta de acción | ¿Qué hago primero? ¿Qué puedo dejar para después? | Cuatro etapas (objetivo, aprender, hacer, criterio, tiempo), lista de lo que saltar y hasta 3 preguntas abiertas |

La página interactiva ofrece un grafo force-directed (clic, zoom, arrastre, filtros por rama y prioridad), fichas por concepto, localización de los fragmentos, cadenas causales y la ruta por etapas.

## Cómo funciona Concept Orbit 3D

El agente escribe un único archivo de escena (`scene.js`, que exporta `window.VISUAL`) y ejecuta `scripts/build_visual.py`; el script comprueba la sintaxis, incrusta `three.js` + `OrbitControls` + la escena y genera un único `index.html` sin dependencias.

- 3 a 5 escenas por explicación: conjunto → detalle → mecanismo → vuelta al conjunto
- Cada escena lleva una conclusión de una línea, una nota que aclara que es un esquema, 3 a 5 etiquetas con puntero y tres puntos clave
- Interacción: arrastrar para girar, rueda o ± para zoom, activar/desactivar etiquetas, pestañas o `←`/`→`, encuadre automático por escena
- Adaptado a móvil: en pantallas estrechas las etiquetas se acortan, se ocultan o se recolocan
- Explícitamente esquemático: «ilustración geométrica, no a escala»; no sustituye a dibujos científicos o de ingeniería con medidas reales

`references/scene-authoring.md` documenta toda la API geométrica (esfera, caja, cilindro, tubo, hélice, revolución, varilla, etiqueta, animación, cámara, paleta); `references/recipes.md` reúne estructuras reutilizables (bicapa lipídica, orgánulo, engranajes, ADN, red, superficies).

## Estructura del repositorio

```
knowledge-atlas-skills/
├── skills/
│   ├── knowledge-atlas/       # SKILL.md, references/{layers,schema}.md, assets/template.html, scripts/build_map.py
│   └── concept-orbit-3d/      # SKILL.md, references/{scene-authoring,recipes}.md, assets/template.html, scripts/build_visual.py
├── examples/
│   ├── cross-border-ecommerce/map/   # map.json + map.md + index.html generado
│   └── cell-membrane/                # scene.js + index.html generado
├── install.sh
└── README*.md                 # en · zh-CN · fr · pt · es
```

Los resultados se escriben en la carpeta de trabajo actual en `knowledge/<slug>/map/` y `knowledge/<slug>/visual/`. Para cambiar el contenido, edita `map.json` o `scene.js` y vuelve a ejecutar el build; nunca edites a mano el HTML generado.

## Notas de diseño y límites

- **Sin cifras inventadas.** Cuando un dato importa (precios, normativas, cantidades), el skill exige al agente verificarlo o marcarlo como «pendiente de verificar».
- **Se respetan las palabras del usuario.** Los fragmentos se conservan tal cual y se anotan (`mencionado` / `entendido` / `dudoso` / `malentendido`) en lugar de reescribirse.
- **2D antes que 3D si hay duda.** Flujos, listas, comparaciones y rutas se quedan en el atlas 2D; el 3D solo entra cuando lo que hay que explicar es la estructura espacial.
- **Probado.** Ambos skills se verificaron con Playwright en escritorio (1440 px) y móvil (390 px): cero errores de consola y cero peticiones externas en ejecución.

## Créditos

El enfoque surgió de leer y comparar varios proyectos de código abierto de aprendizaje y visualización: Graphify, Understand-Anything, codebase-to-course y visual-teach. `three.js` r128 y `OrbitControls` (MIT) se descargan en el build y siguen bajo sus propias licencias.

## Seguridad

Informa de vulnerabilidades en privado — consulta [SECURITY.md](SECURITY.md).

## Licencia

MIT — ver [LICENSE](LICENSE).
