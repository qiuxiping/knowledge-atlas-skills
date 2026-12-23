# 结构配方（可直接抄进 scene.js）

每个配方是一段独立的建模函数，放进 `window.VISUAL` 之前即可。数值都是"示意尺度"，可按 `g.bounds()` 或截图效果再调。

约定：**膜相关的一切** 用 `green` 头部 + `mint/green` 尾部；**通道/受体** 用 `indigo/purple`；**泵/能量** 用 `amber/orange`；**抑制/警示** 用 `coral/red`。同一结构跨幕保持同色。

---

## 1. 磷脂双分子层（膜）— 最常用

效果：上下两排磷脂，头朝外、两条尾链朝内相对；中间可穿插通道与泵。

```js
function buildBilayer(g, o) {
  o = o || {};
  var cols = o.cols || 10, rows = o.rows || 4;
  var gapX = o.gapX || 0.62, gapZ = o.gapZ || 0.62;
  var headY = o.headY || 1.02, headR = o.headR || 0.2, tailLen = o.tailLen || 0.74;
  var at = o.at || [0, 0, 0];
  var grp = g.group(at, o.parent);
  var x0 = -((cols - 1) * gapX) / 2, z0 = -((rows - 1) * gapZ) / 2;

  for (var c = 0; c < cols; c++) {
    for (var r = 0; r < rows; r++) {
      var x = x0 + c * gapX, z = z0 + r * gapZ;
      for (var s = 0; s < 2; s++) {
        var dir = s === 0 ? 1 : -1;                       // 上叶：尾朝下；下叶：尾朝上
        var jitter = ((c * 7 + r * 13 + s * 5) % 5 - 2) * 0.012;
        var hy = dir * (headY + jitter);
        g.sphere({ r: headR, at: [x, hy, z], color: o.headColor || 'green', parent: grp, seg: 12, rough: 0.5 });
        // 两条尾链：从头部内侧向中线延伸，带一点 S 形摆动
        for (var k = 0; k < 2; k++) {
          var side = k === 0 ? -0.062 : 0.062;
          var pts = [];
          for (var j = 0; j <= 3; j++) {
            var tt = j / 3;
            var yy = hy - dir * (headR * 0.75 + tt * tailLen);
            var xx = x + side + Math.sin((r * 1.7 + c * 0.9 + j * 1.6 + k * 2.1 + s) * 1.3) * 0.035 * tt;
            var zz = z + Math.cos((c * 1.1 + r * 0.6 + j * 1.2) * 1.4) * 0.025 * tt;
            pts.push([xx, yy, zz]);
          }
          g.tube({ points: pts, r: 0.043, color: o.tailColor || 'mint', parent: grp, tseg: 10, rseg: 6, rough: 0.6 });
        }
      }
    }
  }
  return grp;
}
```

- 10×4×2 = 80 个磷脂 × 3 个 mesh = 240 个物体，是单幕的安全上限；要更大场面就减到 8×3。
- 头部 y = ±1.02、尾长 0.74 时，上下尾尖在 y ≈ ±0.07 处相对，中间留一条细缝，最像"疏水尾相对"。
- 想加"不饱和尾/弯曲尾"，把某条尾链的 `sin` 幅度改大（0.12），并把 `color` 改成 `gold`，再加标签"不饱和脂肪酸尾链"。

### 跨膜通道（中空圆柱）

```js
var channel = g.lathe({
  points: [[0.30, -1.36], [0.44, -1.36], [0.46, -0.4], [0.42, 0.4], [0.44, 1.36], [0.30, 1.36], [0.30, -1.36]],
  seg: 26, at: [1.55, 0, 0.35], rot: [0, 0, 0.06],
  color: 'indigo', opacity: 0.94, rough: 0.45
});
```

`points` 是 (半径, 高度) 轮廓；首尾都写内径点形成中空管壁，顶部/底部能看到孔口。

### ATP 驱动的泵（纺锤形 + 小分子）

```js
var pump = g.lathe({
  points: [[0.0, -1.5], [0.34, -1.42], [0.44, -0.7], [0.3, -0.05], [0.4, 0.55], [0.28, 1.2], [0.0, 1.42]],
  seg: 22, at: [-1.6, 0, -0.25], color: 'amber', rough: 0.42, metal: 0.08
});
// 能量小球（ATP），可慢慢漂向泵
var atp = g.sphere({ r: 0.11, at: [-0.95, -1.35, -0.05], color: 'gold', emissive: 'amber', emissiveIntensity: 0.5 });
g.animate(function (t) {
  var u = (t * 0.22) % 1;                       // 循环：从远处漂向泵，再消失重置
  atp.position.set(-0.75 - u * 0.55, -1.45 + u * 0.12, -0.2 + u * 0.1);
  atp.scale.setScalar(Math.max(0.001, Math.sin(u * Math.PI)));
});
```

### 在膜上打一个"洞"放蛋白

`buildBilayer` 会在整块矩形排满磷脂。若某处要放通道/泵，先排磷脂，再把该位置附近几列用 `cols/rows` 参数拆成左右两块，或直接接受磷脂与蛋白重叠（蛋白不透明，重叠部分自然被挡住，视觉上像"蛋白嵌在膜里"，这是最简单的做法）。要让通道中间露出孔，把通道 `opacity` 设 1 即可。

---

## 2. 细胞器：线粒体（双层膜 + 嵴）

```js
function buildMitochondrion(g, at) {
  var grp = g.group(at || [0, 0, 0]);
  // 外膜：椭球胶囊，沿 X 轴横放（LatheGeometry 绕 Y 轴，所以旋转 Z 90°）
  var outer = [[0.0, -1.7], [0.42, -1.62], [0.72, -1.25], [0.86, -0.6], [0.88, 0], [0.86, 0.6], [0.72, 1.25], [0.42, 1.62], [0.0, 1.7]];
  g.lathe({ points: outer, seg: 30, rot: [0, 0, Math.PI / 2], color: 'green', opacity: 0.22, rough: 0.35, parent: grp });
  // 内膜（略小、略带琥珀色）
  var inner = outer.map(function (p) { return [p[0] * 0.82, p[1] * 0.88]; });
  g.lathe({ points: inner, seg: 28, rot: [0, 0, Math.PI / 2], color: 'amber', opacity: 0.26, rough: 0.4, parent: grp });
  // 嵴：沿 X 轴间隔排列的环状褶皱（环轴 = X）
  for (var i = 0; i < 7; i++) {
    var x = -0.86 + i * 0.29;
    g.torus({
      r: 0.44 - Math.abs(x) * 0.14, tube: 0.055, arc: Math.PI * 1.35,
      rot: [0, Math.PI / 2, (i % 2 ? 0 : Math.PI) + 0.4], at: [x, 0, 0],
      color: 'coral', rough: 0.5, parent: grp
    });
  }
  // 基质里的核糖体与环状 DNA
  for (var k = 0; k < 9; k++) {
    g.sphere({ r: 0.045, at: [(k % 3 - 1) * 0.35 + (k % 2) * 0.1, (k % 4 - 1.5) * 0.2, (k % 2 ? 0.18 : -0.2)], color: 'gold', parent: grp, seg: 10 });
  }
  g.tube({ points: [[0.1, 0.25, 0.1], [0.3, 0.32, -0.1], [0.5, 0.18, 0.05], [0.34, 0.05, 0.2], [0.12, 0.12, 0.08], [0.1, 0.25, 0.1]], r: 0.03, color: 'teal', parent: grp });
  return grp;
}
```

标注建议：`外膜`（light）、`内膜与嵴`（coral/amber）、`基质`（plain）、`环状 DNA`（teal）。

---

## 3. 蛋白 / 酶：球团 + 结合口袋

```js
function buildProtein(g, at, color) {
  var grp = g.group(at || [0, 0, 0]);
  var blobs = [
    [0, 0.1, 0, 0.62], [0.55, 0.35, 0.1, 0.46], [-0.5, 0.3, -0.12, 0.5],
    [0.12, -0.45, 0.15, 0.5], [-0.34, -0.34, 0.1, 0.38], [0.42, -0.28, -0.2, 0.36],
    [-0.1, 0.55, 0.22, 0.34]
  ];
  blobs.forEach(function (b) {
    g.sphere({ r: b[3], at: [b[0], b[1], b[2]], color: color || 'teal', rough: 0.48, parent: grp, seg: 18 });
  });
  // 口袋：右上侧留空，用一圈小球暗示边缘
  return grp;
}
```

- 把 6–9 个球按"团簇 + 留一个凹口"摆放即可，比追求真实蛋白表面有效得多。
- 底物用 2–3 个球拼成小分子（`g.sphere` + `g.rod`），用 `g.animate` 让它靠近凹口、短暂停留、离开（或变成两个产物球）。

### DNA 双螺旋

```js
var d1 = g.helix({ turns: 2.4, pitch: 0.62, radius: 0.42, r: 0.07, at: [0, 0, 0], color: 'teal' });
var d2 = g.helix({ turns: 2.4, pitch: 0.62, radius: 0.42, r: 0.07, at: [0, 0, 0], rot: [0, Math.PI, 0], color: 'blue' });
// 横档：在若干高度沿两根螺旋之间连短杆
for (var i = 0; i < 9; i++) {
  var y = -0.74 + i * 0.185, ang = (i * 0.5) * Math.PI * 2 / 2.4 * 2.4; // 简化：按同一相位取点
  var t = i / 8 * 2.4 * Math.PI * 2, rr = 0.42 * 0.52;
  g.rod([Math.cos(t) * rr, y, Math.sin(t) * rr], [-Math.cos(t) * rr, y, -Math.sin(t) * rr], 0.035, { color: 'silver' });
}
```

（横档的相位只是示意，不必与螺旋精确对齐；重点是"两条螺旋 + 中间的横档"这个视觉结构。）

---

## 4. 机械 / 器件：齿轮与传动

```js
function gear(g, o) {
  var grp = g.group(o.at || [0, 0, 0], o.parent);
  var r = o.r || 0.8, teeth = o.teeth || 12, h = o.h || 0.22;
  g.cyl({ r: r, h: h, color: o.color || 'silver', rough: 0.35, metal: 0.55, parent: grp, seg: 28 });
  g.cyl({ r: r * 0.32, h: h * 1.25, color: 'slate', rough: 0.4, metal: 0.4, parent: grp, seg: 20 });
  for (var i = 0; i < teeth; i++) {
    var a = i / teeth * Math.PI * 2;
    g.box({ w: r * 0.22, h: h, d: r * 0.2, color: o.color || 'silver', rough: 0.35, metal: 0.55, parent: grp,
            at: [Math.cos(a) * r * 1.06, 0, Math.sin(a) * r * 1.06], rot: [0, -a, 0] });
  }
  if (o.rotAxis === 'x') grp.rotation.z = Math.PI / 2;
  return grp;
}
// 两个啮合齿轮：中心距 ≈ r1 + r2 + 0.05；主动轮转，从动轮反转
var g1 = gear(g, { r: 0.8, teeth: 14, at: [-0.85, 0, 0] });
var g2 = gear(g, { r: 0.55, teeth: 10, at: [0.42, 0, 0] });
g.animate(function (t) { g1.rotation.y = t * 0.4; g2.rotation.y = -t * 0.4 * (14 / 10); });
```

其它机械件：活塞 = `cyl` + `rod` 沿轴向 `sin(t)` 往复；传送带 = 两个 `torus` + 两条 `box`；轴承 = 外圈 `torus` + 内圈 `torus` + 一圈小球。电器件：芯片 = `box` + 四周 `box` 引脚；电池 = 两个 `cyl` 串联 + 顶部小圆柱。所有部件建议挂进同一个 `grp`，便于整体倾斜（`grp.rotation.set(...)`）。

---

## 5. 网络 / 流程：节点 + 连线 + 脉冲

```js
var nodes = [
  { id: 'a', at: [-1.8, 0.5, 0], color: 'teal', name: '输入' },
  { id: 'b', at: [0, 1.1, 0.4], color: 'blue', name: '处理' },
  { id: 'c', at: [0.1, -0.6, -0.2], color: 'amber', name: '缓存' },
  { id: 'd', at: [1.9, 0.3, 0], color: 'coral', name: '输出' }
];
var links = [['a', 'b'], ['a', 'c'], ['b', 'd'], ['c', 'd'], ['b', 'c']];
var byId = {};
nodes.forEach(function (n) {
  byId[n.id] = n;
  g.sphere({ r: 0.34, at: n.at, color: n.color, rough: 0.4, seg: 22 });
  g.label(n.name, n.at, { tone: 'light', dy: -34 });
});
links.forEach(function (l) {
  var a = byId[l[0]], b = byId[l[1]];
  var mid = [(a.at[0] + b.at[0]) / 2, (a.at[1] + b.at[1]) / 2 + 0.28, (a.at[2] + b.at[2]) / 2];
  g.tube({ points: [a.at, mid, b.at], r: 0.035, color: 'slate', opacity: 0.55, tseg: 30, rseg: 6 });
});
// 脉冲：沿一条链路循环移动的发光小球
var pulse = g.sphere({ r: 0.09, color: 'white', emissive: 'amber', emissiveIntensity: 0.8 });
g.animate(function (t) {
  var u = (t * 0.35) % 1;
  pulse.position.set(-1.8 + u * 3.7, 0.5 + Math.sin(u * Math.PI) * 0.7, 0.2);
});
```

- 层级结构（组织架构、概念树）把节点按 y 分层、连线用竖直 `rod` 即可。
- 节点颜色按类别分配，并在同一套演示中复用同一套类别色。

---

## 6. 抽象曲面 / 场（高度场）

```js
var geo = new g.THREE.PlaneGeometry(5.2, 5.2, 42, 42);
geo.rotateX(-Math.PI / 2);
var pos = geo.attributes.position;
for (var i = 0; i < pos.count; i++) {
  var x = pos.getX(i), z = pos.getZ(i);
  var y = Math.exp(-(x * x + z * z) / 2.2) * 1.5 - 0.35;   // 高斯峰；换成任意 f(x,z)
  pos.setY(i, y);
}
geo.computeVertexNormals();
var mat = new g.THREE.MeshStandardMaterial({ color: new g.THREE.Color('#5C9A7E'), roughness: 0.5, metalness: 0.05, side: g.THREE.DoubleSide, wireframe: false });
var surface = new g.THREE.Mesh(geo, mat);
g.root.add(surface);
// 网格线：再叠一层略大的线框面，或只保留主曲面 —— 二选一，别同时开
g.label('峰值', [0, 1.25, 0], { tone: 'amber', dy: -26 });
g.contactShadow({ y: -0.42, size: 6.4, opacity: 0.16 });
```

- 常配合 `camera: { elevation: 32, azimuth: -20 }` 从斜上方看。
- 曲面上的特殊点（极值、鞍点）用小球 + 标签标出。

---

## 7. 快速自检清单（每幕）

- [ ] 模型在舞台里占 45%–75% 宽度，既不满出也不缩成一团（看截图判断，必要时调 `camera.zoom` 或 `frame`）。
- [ ] 左侧文案没有压住主体；标签气泡在模型的上/右/下空白处。
- [ ] 标签 ≤ 5 个；每个都指向明确的结构；同色同义。
- [ ] 至少一个能让用户"转起来看"的立体层次（前后排、内外层、穿插关系），不是一张贴在屏幕上的平面图。
- [ ] 含 `caption` 的示意声明。
- [ ] 转一圈（特别看背面）没有大面积穿帮：镂空、反面消失的平面、悬空的零件。
