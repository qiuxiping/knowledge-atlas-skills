# scene.js 编写契约

## 1. 顶层对象

```js
window.VISUAL = {
  title:   '细胞膜与跨膜运输',      // 页面大标题（必填，≤ 18 字）
  subject: '生物学 · 细胞结构',     // 主题标签（必填）
  intro:   '两句话说明这套演示带你看懂什么。', // 必填，40–80 字
  scenes:  [ /* 3–5 个场景 */ ]
};
```

每个场景对象：

| 字段 | 必填 | 说明 |
|---|---|---|
| `tab` | 是 | 分幕按钮上的短名，如 `03 细胞膜`，≤ 10 字 |
| `title` | 是 | 幕内大标题，≤ 16 字 |
| `lead` | 是 | 一句话结论，≤ 45 字 |
| `notes` | 是 | 3 条要点，每条 ≤ 28 字；页面底部"看这一屏，抓住三件事" |
| `caption` | 建议 | 图注，写 `三维几何示意 · 非按比例` 等 |
| `camera` | 否 | `{ azimuth, elevation, zoom, fov, target:[x,y,z] }`，见第 4 节 |
| `frame` | 否 | `{ wide:[x,y], narrow:[x,y] }`，模型视觉中心落在舞台的哪个比例位置；默认桌面 `[0.62,0.5]`、窄屏 `[0.5,0.64]` |
| `build(g)` | 是 | 只写建模代码：几何体、标签、动画 |

约束：`build` 只调用一次（首次切到该幕时）；不要在里面开定时器、不要 `requestAnimationFrame`、不要碰 `document`（用 `g.label`）。可以用 `g.THREE` 里的任何 three.js 类做高级几何，但请用 `new g.THREE.Mesh(geo, mat)` 并 `g.root.add(mesh)` 或 `g.group()` 的结果 `add`，这样才会纳入自动取景。

## 2. `g` 几何 API

所有 `*` 选项对象通用：`color`（调色板名或 `#RRGGBB`）、`at:[x,y,z]`、`rot:[rx,ry,rz]`（弧度）、`scale`（数字或三元组）、`opacity`（<1 时半透明）、`rough`（粗糙度，默认 0.55）、`metal`（金属度，默认 0.04）、`emissive` + `emissiveIntensity`、`flat:true`（低多边形硬边）、`parent`（挂到某个 group，默认 `g.root`）、`seg`（分段数，默认见下）。

| 调用 | 几何 | 说明 / 默认 |
|---|---|---|
| `g.sphere({r, at, ...})` | 球 | `r` 默认 0.3，`seg` 默认 24 |
| `g.cyl({r, rTop, rBot, h, at, rot, ...})` | 圆柱/圆台 | 沿 Y 轴居中，`h` 默认 1 |
| `g.box({w, h, d, at, rot, ...})` | 立方体 | 默认 1×1×1 |
| `g.cone({r, h, ...})` | 圆锥 | 默认 r 0.3 h 0.8 |
| `g.torus({r, tube, arc, ...})` | 环/弧 | 默认 r 0.5 tube 0.1 |
| `g.tube({points:[[x,y,z],...], r, closed, tension, ...})` | 沿路径的管 | `r` 默认 0.05；`closed:true` 闭合；适合膜、链条、血管、曲线 |
| `g.rod(a, b, r, opts)` | 两点之间的圆柱 | 最常用：化学键、磷脂尾、连杆、支腿、连线；`a` `b` 为 `[x,y,z]` |
| `g.helix({turns, pitch, radius, r, at, rot, ...})` | 螺旋管 | 沿 Y 轴；DNA、α 螺旋、弹簧；`pitch` 每圈高度，`turns` 圈数 |
| `g.lathe({points:[[r,y],...], seg, ...})` | 旋转体 | 用 (半径, 高度) 轮廓生成， organelles、瓶罐、灯泡 |
| `g.plane({w, h, wseg, hseg, at, rot, ...})` | 平面 | 可当水面、地面、基底；配合高级用法做曲面 |
| `g.group([x,y,z], parent)` | 空组 | 返回 `THREE.Group`，把成组部件挂进去，统一旋转/移动 |
| `g.contactShadow({y, radius|size, opacity, at})` | 接触阴影 | 径向渐变贴片，放在模型下方制造落影（不是真实光源阴影） |

`g.rod` 的半径参数在前：`g.rod([0,0,0], [0,1,0], 0.08, {color:'green'})`。

## 3. 标签 API

```js
g.label('亲水头 / 两侧水环境', [2.4, 0.9, 0.6], { tone: 'teal', dx: 0, dy: -34 });
```

选项：`tone`、`dx`、`dy`，以及四个窄屏适配项：

| 选项 | 作用 |
|---|---|
| `narrowText` | 窄屏（舞台宽 < 620px，约等于手机）时改用的短文案，如 `'亲水头'` |
| `narrowHide` | `true` 时窄屏隐藏该标签（仍保留在桌面端），用来把窄屏标签压到 3–4 个 |
| `narrowDx` / `narrowDy` | 窄屏时的气泡偏移（像素），覆盖 `dx` / `dy` |

- `tone`：`teal`（深绿底白字，主结构）、`amber`（琥珀底深字，强调/能量/泵）、`light`（白底深字，默认，次要结构）、`coral`（砖红底白字，警示/抑制）、`plain`（浅底灰字，补充说明）。
- 标签的锚点是 3D 坐标（相对 `g.root`），气泡默认在锚点上方 36px（`dy:-36`）；`dx` 向右、`dy` 向下（屏幕像素）。用它们把气泡放到空白处，指引线会自动从锚点拉到气泡。
- 出界时气泡会被夹在舞台边缘（按气泡实际宽度留边，窄屏底部给控件留出 88px），指引线仍指向锚点；锚点在镜头背后时自动隐藏。
- 每幕 3–5 个（窄屏必须 ≤ 4：用 `narrowText` 缩短、`narrowHide` 隐藏次要项）；短词 ≤ 10 字；同一个对象只有一个标签，不要在多个位置重复标。
- 左侧文案区（桌面）宽约 420px，标签尽量放在模型上方、右侧、下方，避免 `dx` 取大负数把气泡推到文案下面。
- 窄屏时文案在上、模型在下（默认 `frame.narrow = [0.5, 0.64]`），气泡应放在模型上方或下缘，别压到结构本身。

## 4. 相机与取景

模板在 `build` 之后用 `Box3` 自动计算模型中心与半径，并自动拉到合适距离，所以**通常不需要写 `camera`**。需要微调时：

```js
camera: {
  azimuth: -22,      // 水平转角（度）。0 = 正对 +Z 看；正数把相机转向右侧
  elevation: 14,     // 俯仰角（度）。正数从上方看，负数从下方看
  zoom: 1.05,        // 1 = 刚好装下；<1 更近，>1 更远
  fov: 38,           // 视野角，默认 38
  target: [0, 0.2, 0] // 旋转中心（世界坐标），默认模型包围球中心
}
```

- 主体是扁平结构（膜、片层、剖面）时，用 `elevation: 10~25`、`azimuth: 0~-25` 斜视，既能看到厚度又有立体感；不要正对（`elevation:0, azimuth:0`）变成一张 2D 图。
- 模型如果天然偏左/偏右，用 `frame: { wide:[0.64,0.5], narrow:[0.5,0.66] }` 调视觉中心，比硬挪几何更稳。
- 想让文案区绝对不压到模型：桌面端把模型默认居中偏右即可，模板默认 `wide:[0.62,0.5]`。

## 5. 动画

```js
build(g) {
  const dot = g.sphere({ r: 0.12, color: 'amber', at: [0, 1.5, 0] });
  g.animate((t) => {
    dot.position.y = 1.5 + Math.sin(t * 1.4) * 0.18;  // t 为秒
  });
}
```

- 回调签名 `(t, dt, g)`，`t` 从页面加载起累计的秒数。
- 只做"解释性动画"：物质穿过通道、齿轮转动、脉冲沿链路传递、轻微呼吸。幅度要小，别让人眼晕。
- 需要记录初始位置的，在 `build` 里闭包保存变量即可。
- 不要依赖固定帧率；用 `t` 或 `dt` 驱动。

## 6. 调色板

`g.palette` 与 `color` 字符串可直接使用的名字（也可直接写 `#RRGGBB`）：

| 名称 | 色值 | 语义建议 |
|---|---|---|
| `teal` | `#0E6B5C` | 主结构 / 品牌色 |
| `green` `mint` `sage` | `#5C9A7E` `#A9D2BD` `#C9DED0` | 膜、头部、植物、柔和结构 |
| `amber` `gold` `orange` | `#E0A23A` `#D4A64A` `#D9822B` | 能量、泵、重点高亮 |
| `coral` `red` | `#D2644A` `#C2453E` | 警示、抑制、热 |
| `blue` `sky` `indigo` | `#3F6FA3` `#7FB2D9` `#4B4E8C` | 水、通道、冷色结构 |
| `purple` | `#7B5EA7` | 通道蛋白、特殊分子 |
| `ink` `slate` `gray` `silver` | `#22302C` `#5F6E69` `#9AA5A0` `#CBD3CF` | 背景结构、金属、中性 |
| `sand` `cream` `white` `brown` | `#DCCBA8` `#F2ECDD` `#F7F4EC` `#8A6A4A` | 骨骼、基底、地层 |

语义色在同一套演示的所有幕之间保持一致（例如磷脂头始终 `green`、通道始终 `purple`、泵始终 `amber`）。

## 7. 光照与背景（模板已内置，不要重复创建）

- HemisphereLight（天光）+ 两盏 DirectionalLight（暖主光 + 冷补光）+ 一盏背光；材质为 `MeshStandardMaterial`。
- 画布透明，背景由 CSS 浅米绿渐变提供；不要给 `scene.background` 赋值。
- 不要创建自己的 `WebGLRenderer`、`Scene`、`Camera`、`OrbitControls`；`g.root` 已经是挂在场景里的组。
- 不要用 `MeshBasicMaterial`（没有明暗，会显得像贴纸），除非要画接触阴影/发光点。

## 8. 性能与稳定性

- 每幕 mesh ≤ 350 个；球体 `seg` 16–24 足够；成百个重复小球用 `seg: 10~12`。
- 不要在 `build` 里循环创建上千个对象；重复单元用参数化函数生成 6–12 个代表，其余用"示意性省略"。
- 不要做递归、死循环、超大坐标（> 100 单位）；所有几何围绕原点。
- 不要写 `innerHTML`、`eval`、`fetch`、外链资源。
- 所有文案用中文标点；文案里 `'` `"` 注意转义，推荐统一用单引号字符串 + 中文引号。

## 9. 最小可用骨架

```js
window.VISUAL = {
  title: '突触传递',
  subject: '生物学 · 神经',
  intro: '三步看懂电信号如何变成化学信号，再变回电信号。',
  scenes: [
    {
      tab: '01 突触前膜',
      title: '电信号到达',
      lead: '动作电位到达轴突末梢，钙通道打开。',
      caption: '三维几何示意 · 非按比例',
      notes: ['动作电位沿轴突传来', '钙离子内流触发囊泡', '递质准备释放'],
      build(g) {
        g.sphere({ r: 1.2, color: 'sage', opacity: 0.35, seg: 24 });      // 末梢轮廓
        g.torus({ r: 1.2, tube: 0.05, color: 'green', rot: [Math.PI / 2, 0, 0] }); // 膜
        g.label('钙通道', [0.9, 0.7, 0], { tone: 'purple', dx: 26, dy: -26 });
        const ca = g.sphere({ r: 0.12, color: 'amber', at: [0.9, 1.4, 0] });
        g.animate((t) => { ca.position.y = 1.4 - ((t * 0.5) % 1) * 1.2; });
      }
    }
    // 至少再来 2 幕
  ]
};
```
