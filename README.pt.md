# Knowledge Atlas Skills

[English](README.md) · [简体中文](README.zh-CN.md) · [Français](README.fr.md) · **Português** · [Español](README.es.md)

Dois skills de agente que ajudam você a aprender praticamente qualquer coisa:

| Skill | Pasta | O que faz |
|---|---|---|
| **Knowledge Atlas** (mapa de conhecimento) | `skills/knowledge-atlas` | Transforma fragmentos soltos («só conheço a Amazon e a Shopify…») em um mapa de quatro camadas: panorama → lista de conceitos → como se conectam → por onde começar. Gera um grafo HTML interativo e um resumo em Markdown editável. |
| **Concept Orbit 3D** (visualização de conhecimento) | `skills/concept-orbit-3d` | Transforma ideias abstratas, espaciais ou mecânicas (bicamada lipídica, mitocôndria, engrenagens, topologia de rede…) em uma demonstração 3D interativa de 3 a 5 cenas, em um único arquivo HTML que funciona offline. |

Os dois skills seguem o padrão [Agent Skills](https://agentskills.io) (`SKILL.md` + `references/` + `assets/` + `scripts/`) e foram criados e testados para o **WorkBuddy**; a mesma estrutura também funciona no Claude Code, Codex e outros agentes compatíveis com `SKILL.md`.

## Veja antes de instalar

Abra os exemplos incluídos diretamente no navegador — sem build e sem internet:

- `examples/cross-border-ecommerce/map/index.html` — Knowledge Atlas sobre e-commerce transfronteiriço (18 conceitos, 5 ramos, 32 relações, 4 etapas de aprendizado)
- `examples/cell-membrane/index.html` — Concept Orbit 3D sobre a membrana celular e o transporte (4 cenas; arraste para girar, use o scroll para dar zoom, `←`/`→` para trocar de cena)

Os arquivos-fonte editáveis ficam ao lado (`map.json`, `scene.js`): cada HTML é gerado a partir deles pelo script de build do próprio skill.

## Instalação

```bash
git clone https://github.com/<you>/knowledge-atlas-skills.git
cd knowledge-atlas-skills
./install.sh                       # instala os dois skills em ~/.workbuddy/skills
# ./install.sh ~/.claude/skills    # ou qualquer outra pasta Agent Skills
```

Instalação manual: copie `skills/knowledge-atlas` e `skills/concept-orbit-3d` para a pasta de skills do seu agente (no WorkBuddy: `~/.workbuddy/skills/`) e reinicie ou abra uma nova conversa para que sejam indexados.

**Requisitos**

- Python 3.9+ (somente biblioteca padrão — sem `pip install`)
- Node.js é opcional: usado apenas para verificar a sintaxe de `scene.js` antes do build
- Internet apenas no **primeiro** build 3D: `three.js` r128 e `OrbitControls` (~630 KB) são baixados uma vez e ficam em cache na pasta `assets/` do skill; depois tudo funciona offline. O repositório não versiona esses arquivos de propósito. Os downloads são fixados no three.js r128 e verificados por um checksum SHA-256 embutido.

## Começo rápido

Basta dizer o que você quer aprender, em qualquer idioma. Exemplos:

**Knowledge Atlas**

- `知识地图：我想了解跨境电商，只知道亚马逊和独立站。`
- `Make me a knowledge map of rental housing for a fresh graduate in China.`
- `Monte um mapa de conhecimento sobre e-commerce transfronteiriço; só conheço a Amazon e a Shopify.`
- `Quero entender desenvolvimento full-stack: por onde começo e o que posso deixar para depois?`

**Concept Orbit 3D**

- `知识可视化：把磷脂双分子层做成 3D 演示，分几幕讲清楚。`
- `Explique a bicamada lipídica em 3D, em várias cenas.`
- `Visualize how a four-stroke engine works as an interactive 3D scene.`
- `Transforme o handshake TCP em uma explicação 3D que eu possa girar.`

Os dois skills se combinam: primeiro o mapa para saber onde o assunto está, depois o 3D para aproximar o conceito que só faz sentido no espaço. O `SKILL.md` de cada um indica quando passar para o outro.

## Como funciona o Knowledge Atlas

O agente escreve apenas um arquivo de dados (`map.json`) e roda `scripts/build_map.py`; o script valida o JSON e gera `index.html` + `map.md`. Quatro camadas, sempre completas:

| Camada | Pergunta que responde | O que o aprendiz ganha |
|---|---|---|
| 1 · Panorama | O que existe neste campo? Onde estou? | Escopo, ramos principais e a posição de cada fragmento trazido pelo usuário |
| 2 · Lista de conceitos | O que é cada parte, na prática? | Definição em linguagem simples, decisão que orienta, erro comum, pergunta de autoteste, prioridade (`must` / `optional` / `later`) |
| 3 · Mecanismos | Por que essas coisas estão ligadas? | Relações tipadas (depende de, causa, contém, restringe, troca, contraste, fluxo, paralelo) e cadeias causais |
| 4 · Caminho de ação | O que fazer primeiro? O que deixar de lado? | Quatro etapas (objetivo, aprender, fazer, critério, tempo), lista do que pular, até 3 perguntas em aberto |

A página interativa traz grafo force-directed (clique, zoom, arrastar, filtros por ramo e prioridade), cartões de detalhe por conceito, localização dos fragmentos, cadeias causais e o caminho por etapas.

## Como funciona o Concept Orbit 3D

O agente escreve apenas um arquivo de cena (`scene.js`, exportando `window.VISUAL`) e roda `scripts/build_visual.py`; o script verifica a sintaxe, embute `three.js` + `OrbitControls` + a cena e gera um único `index.html` offline.

- 3 a 5 cenas por demonstração: conjunto → detalhe → mecanismo → volta ao conjunto
- Cada cena tem conclusão em uma frase, legenda indicando que é esquema, 3 a 5 rótulos com seta e três pontos-chave
- Interação: arrastar para girar, scroll ou ± para zoom, ligar/desligar rótulos, abas ou `←`/`→`, enquadramento automático por cena
- Adaptado a celular: em telas estreitas os rótulos encurtam, somem ou mudam de posição
- Explicitamente esquemático: «ilustração geométrica, fora de escala» — não substitui desenhos científicos ou de engenharia com medidas reais

`references/scene-authoring.md` documenta toda a API geométrica (esfera, caixa, cilindro, tubo, hélice, revolução, haste, rótulo, animação, câmera, paleta); `references/recipes.md` traz estruturas reutilizáveis (bicamada lipídica, organela, engrenagens, DNA, rede, superfícies).

## Estrutura do repositório

```
knowledge-atlas-skills/
├── skills/
│   ├── knowledge-atlas/       # SKILL.md, references/{layers,schema}.md, assets/template.html, scripts/build_map.py
│   └── concept-orbit-3d/      # SKILL.md, references/{scene-authoring,recipes}.md, assets/template.html, scripts/build_visual.py
├── examples/
│   ├── cross-border-ecommerce/map/   # map.json + map.md + index.html gerado
│   └── cell-membrane/                # scene.js + index.html gerado
├── install.sh
└── README*.md                 # en · zh-CN · fr · pt · es
```

Os resultados são gravados na pasta de trabalho atual em `knowledge/<slug>/map/` e `knowledge/<slug>/visual/`. Para mudar o conteúdo, edite `map.json` ou `scene.js` e rode o build de novo — nunca edite o HTML gerado à mão.

## Notas de projeto e limites

- **Nada de números inventados.** Quando um dado importa (preços, regras, valores), o skill exige que o agente verifique ou marque «a verificar».
- **As palavras do usuário são preservadas.** Os fragmentos entram como foram ditos e recebem uma marcação (`mencionado` / `entendido` / `incerto` / `mal compreendido`) em vez de serem reescritos.
- **2D em vez de 3D na dúvida.** Fluxos, listas, comparações e caminhos ficam no atlas 2D; o 3D só entra quando a estrutura espacial é o que precisa ser explicado.
- **Testado.** Os dois skills foram verificados com Playwright em desktop (1440 px) e celular (390 px): zero erros no console, zero requisições externas em execução.

## Créditos

A abordagem partiu da leitura e comparação de vários projetos open source de aprendizado e visualização: Graphify, Understand-Anything, codebase-to-course e visual-teach. `three.js` r128 e `OrbitControls` (MIT) são baixados no build e permanecem sob suas próprias licenças.

## Segurança

Relate vulnerabilidades em privado — veja [SECURITY.md](SECURITY.md).

## Licença

MIT — veja [LICENSE](LICENSE).
