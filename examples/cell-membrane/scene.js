/* 知识可视化 · 细胞膜与跨膜运输
 * 四幕：01 流动镶嵌模型 / 02 磷脂双分子层 / 03 跨膜运输 / 04 线粒体
 * 三维几何示意，非按比例。改完本文件后重跑 build_visual.py 即可。
 */
(function () {
  'use strict';

  var C_HEAD = '#5C9A7E';
  var C_TAIL = '#3E8166';

  /* ---------- 通用：磷脂双分子层 ---------- */
  function bilayer(g, o) {
    o = o || {};
    var cols = o.cols || 10, rows = o.rows || 4;
    var gapX = o.gapX || 0.62, gapZ = o.gapZ || 0.62;
    var headY = o.headY || 1.02, headR = o.headR || 0.2, tailLen = o.tailLen || 0.74;
    var grp = g.group(o.at || [0, 0, 0], o.parent);
    var x0 = -((cols - 1) * gapX) / 2, z0 = -((rows - 1) * gapZ) / 2;

    for (var c = 0; c < cols; c++) {
      for (var r = 0; r < rows; r++) {
        var x = x0 + c * gapX, z = z0 + r * gapZ;
        for (var s = 0; s < 2; s++) {
          var dir = s === 0 ? 1 : -1;
          var jitter = ((c * 7 + r * 13 + s * 5) % 5 - 2) * 0.012;
          var hy = o.at ? dir * (headY + jitter) : dir * (headY + jitter);
          var hx = o.at ? x : x, hz = o.at ? z : z;
          g.sphere({ r: headR, at: [hx, hy, hz], color: C_HEAD, parent: grp, seg: 14, rough: 0.52 });
          for (var k = 0; k < 2; k++) {
            var side = k === 0 ? -headR * 0.31 : headR * 0.31;
            var pts = [];
            for (var j = 0; j <= 3; j++) {
              var tt = j / 3;
              var yy = hy - dir * (headR * 0.78 + tt * tailLen);
              var xx = hx + side + Math.sin((r * 1.7 + c * 0.9 + j * 1.6 + k * 2.1 + s) * 1.3) * 0.034 * tt;
              var zz = hz + Math.cos((c * 1.1 + r * 0.6 + j * 1.2) * 1.4) * 0.024 * tt;
              pts.push([xx, yy, zz]);
            }
            g.tube({ points: pts, r: headR * 0.215, color: o.tailColor || C_TAIL, parent: grp, tseg: 10, rseg: 6, rough: 0.62 });
          }
        }
      }
    }
    return grp;
  }

  /* ---------- 通用：跨膜通道（中空） ---------- */
  function channel(g, at, scale, color) {
    scale = scale || 1;
    return g.lathe({
      points: [[0.30, -1.38], [0.44, -1.38], [0.46, -0.4], [0.42, 0.4], [0.44, 1.38], [0.30, 1.38], [0.30, -1.38]],
      seg: 26, at: at, rot: [0, 0, 0.05], scale: scale,
      color: color || 'indigo', opacity: 0.95, rough: 0.42, metal: 0.05
    });
  }

  /* ---------- 通用：ATP 驱动的泵 ---------- */
  function pump(g, at, scale, color) {
    scale = scale || 1;
    return g.lathe({
      points: [[0.0, -1.5], [0.34, -1.42], [0.44, -0.7], [0.3, -0.05], [0.4, 0.55], [0.28, 1.2], [0.0, 1.42]],
      seg: 24, at: at, scale: scale,
      color: color || 'amber', rough: 0.42, metal: 0.08
    });
  }

  /* ---------- 通用：小离子球 ---------- */
  function ion(g, color, r) {
    return g.sphere({ r: r || 0.1, color: color || 'sky', rough: 0.35, emissive: color || 'sky', emissiveIntensity: 0.18, seg: 14 });
  }

  window.VISUAL = {
    title: '细胞膜与跨膜运输',
    subject: '生物学 · 细胞结构',
    intro: '从流动镶嵌的整体，到磷脂双分子层的疏水核心，再到三种跨膜运输与线粒体内膜——用四幕把“膜如何决定物质进出”转出来看。每幕都可拖动旋转。',
    scenes: [

      /* ============================ 01 整体 ============================ */
      {
        tab: '01 流动镶嵌',
        title: '膜不是一堵墙',
        lead: '磷脂铺成双层，蛋白质嵌在其中、浮在表面，糖链只朝膜外侧。',
        caption: '三维几何示意 · 非按比例 · 已省略部分膜蛋白',
        camera: { azimuth: -22, elevation: 20, zoom: 1.0 },
        frame: { wide: [0.64, 0.5], narrow: [0.5, 0.62] },
        notes: [
          '磷脂双分子层是膜的基本骨架',
          '膜蛋白有的贯穿、有的附在表面',
          '糖链只分布在细胞外侧，参与识别'
        ],
        build: function (g) {
          bilayer(g, { cols: 10, rows: 4, gapX: 0.62, gapZ: 0.62, headY: 1.02, headR: 0.2, tailLen: 0.74 });

          // 贯穿膜的通道蛋白（前排偏右）
          channel(g, [1.72, 0, 0.42], 1);

          // 贯穿膜的泵（后排偏左）
          pump(g, [-1.78, 0, 0.2], 1);

          // 膜蛋白（受体）：表在膜上、向上突起
          g.cyl({ r: 0.27, h: 2.2, at: [0.05, 0.02, 1.16], color: 'teal', rough: 0.45, seg: 20 });
          g.sphere({ r: 0.33, at: [0.05, 1.12, 1.16], color: '#177565', rough: 0.42, seg: 20 });
          // 糖链：从受体顶部伸向膜外
          var sugar = [
            [0.05, 1.42, 1.16], [0.22, 1.68, 1.14], [0.12, 1.92, 1.08],
            [0.3, 2.12, 1.04], [0.5, 2.0, 1.0], [0.46, 2.26, 0.96]
          ];
          sugar.forEach(function (p, i) {
            g.sphere({ r: 0.085 - i * 0.004, at: p, color: 'coral', rough: 0.5, seg: 12 });
          });

          // 胆固醇：夹在双层内部的短小金色分子
          [[-0.95, 0.2, 1.0], [-0.3, 0.18, 0.99], [0.95, 0.2, 1.0], [1.18, 0.16, 0.36], [-1.25, 0.16, 0.36]].forEach(function (p, i) {
            g.sphere({ r: 0.11, at: p, color: 'gold', scale: [0.62, 1.7, 0.62], rot: [0.15, i * 0.6, 0.1], seg: 12, rough: 0.45 });
          });

          g.label('磷脂双分子层', [2.86, 1.2, 0.42], { tone: 'teal', dx: 6, dy: -26 });
          g.label('膜蛋白（贯穿膜）', [-1.78, 1.46, 0.2], { tone: 'amber', dx: -8, dy: -28 });
          g.label('糖链（只朝膜外）', [0.52, 2.34, 0.96], { tone: 'light', dx: 14, dy: -24, narrowText: '糖链（膜外）' });
          g.label('胆固醇', [1.18, 0.16, 0.36], { tone: 'light', dx: 78, dy: 58, narrowHide: true });
          g.label('受体蛋白', [0.05, 1.3, 1.16], { tone: 'light', dx: -78, dy: -10, narrowHide: true });
        }
      },

      /* ============================ 02 磷脂双分子层 ============================ */
      {
        tab: '02 磷脂双层',
        title: '进入膜的磷脂双层',
        lead: '亲水头朝向两侧的水，疏水尾相对藏在内部；通道与泵穿插其中。',
        caption: '三维几何示意 · 非按比例 · 外层闭合示意',
        camera: { azimuth: 0, elevation: 7, zoom: 0.96, fov: 36 },
        frame: { wide: [0.64, 0.5], narrow: [0.5, 0.66] },
        notes: [
          '头部亲水朝外，尾部疏水朝内',
          '疏水核心让带电离子难以直接穿过',
          '通道与泵提供了跨膜的“专用通路”'
        ],
        build: function (g) {
          var grp = bilayer(g, { cols: 9, rows: 2, gapX: 0.74, gapZ: 0.74, headY: 1.16, headR: 0.265, tailLen: 0.86, tailColor: '#3B7E63' });

          // 离子通道（前排偏右）与 ATP 泵（偏左）
          channel(g, [1.62, 0, 0.37], 1.06, '#5A57A6');
          pump(g, [-1.86, 0, -0.15], 1.04);

          // 水环境示意：膜的上下两侧散布少量水分子
          for (var i = 0; i < 12; i++) {
            var side = i % 2 === 0 ? 1 : -1;
            var wx = -2.15 + (i * 0.93) % 4.3;
            var wz = -0.6 + ((i * 1.9) % 3.0) * 0.55;
            var wy = side * (1.64 + ((i * 37) % 10) * 0.055);
            g.sphere({ r: 0.055 + (i % 3) * 0.012, at: [wx, wy, wz], color: 'sky', opacity: 0.5, seg: 10, rough: 0.3 });
          }

          // DHA：一条更弯的不饱和尾链（示意）
          [0.6, 0.72].forEach(function (sx, k) {
            var pts = [];
            for (var j = 0; j <= 4; j++) {
              var tt = j / 4;
              pts.push([sx + (k ? 0.08 : -0.06) + Math.sin(tt * 6.4 + k * 2.2) * (0.04 + tt * 0.12), 0.94 - tt * 0.84, 0.55 + tt * 0.08]);
            }
            g.tube({ points: pts, r: 0.058, color: 'gold', tseg: 28, rseg: 8, rough: 0.45, parent: grp });
          });

          g.label('亲水头 / 两侧水环境', [2.86, 1.34, 0.37], { tone: 'teal', dx: 12, dy: -30, narrowText: '亲水头', narrowDx: 8, narrowDy: -26 });
          g.label('疏水尾 / 双层内部', [2.28, -0.32, 0.37], { tone: 'teal', dx: 46, dy: 112, narrowText: '疏水尾', narrowDx: -26, narrowDy: 96 });
          g.label('离子通道', [1.62, 1.56, 0.37], { tone: 'light', dx: -22, dy: -28 });
          g.label('ATP 驱动的泵', [-1.86, 1.54, -0.15], { tone: 'amber', dx: -10, dy: -28 });
          g.label('DHA 可在部分尾链中', [0.72, 0.4, 0.62], { tone: 'light', dx: -46, dy: 142, narrowHide: true });
        }
      },

      /* ============================ 03 跨膜运输 ============================ */
      {
        tab: '03 跨膜运输',
        title: '三条过膜的路',
        lead: '通道和载体顺浓度、不耗能；钠钾泵逆浓度，要花 ATP。',
        caption: '三维几何示意 · 非按比例 · 离子数量为示意',
        camera: { azimuth: 0, elevation: 9, zoom: 1.0, fov: 36 },
        frame: { wide: [0.62, 0.5], narrow: [0.5, 0.66] },
        notes: [
          '通道蛋白：离子顺浓度快速通过',
          '载体蛋白：结合后改变构象再释放',
          '钠钾泵：逆浓度运输，消耗 ATP'
        ],
        build: function (g) {
          bilayer(g, { cols: 10, rows: 3, gapX: 0.66, gapZ: 0.62, headY: 1.04, headR: 0.19, tailLen: 0.74 });

          /* --- 左：通道蛋白（易化扩散） --- */
          channel(g, [-2.05, 0, 0.42], 0.98, '#5A57A6');
          var chIons = [];
          for (var i = 0; i < 3; i++) { chIons.push(ion(g, 'sky', 0.095)); }
          g.animate(function (t) {
            for (var k = 0; k < chIons.length; k++) {
              var u = (t * 0.24 + k / 3) % 1;
              chIons[k].position.set(-2.05 + Math.sin(k * 2.1 + t * 0.4) * 0.03, 1.72 - u * 3.44, 0.42);
              chIons[k].visible = u > 0.05 && u < 0.95;
            }
          });

          /* --- 中：载体蛋白（构象变化） --- */
          var leftLobe = g.sphere({ r: 0.36, at: [-0.36, 0, 0.45], color: 'teal', scale: [0.72, 3.15, 0.85], rough: 0.45, seg: 20 });
          var rightLobe = g.sphere({ r: 0.36, at: [0.36, 0, 0.45], color: 'teal', scale: [0.72, 3.15, 0.85], rough: 0.45, seg: 20 });
          var carrierIon = ion(g, 'amber', 0.1);
          g.animate(function (t) {
            var u = (t * 0.18) % 1;
            var open = 0.05 + Math.abs(Math.sin(u * Math.PI * 2)) * 0.06;
            leftLobe.position.x = -0.36 - open;
            rightLobe.position.x = 0.36 + open;
            // 离子在中间停一下，再被释放到下方
            var y = u < 0.45 ? 1.55 - u * 1.6 : (u < 0.62 ? 0.83 : 0.83 - (u - 0.62) * 4.6);
            carrierIon.position.set(0, y, 0.45);
            carrierIon.scale.setScalar(u > 0.9 ? Math.max(0.001, (1 - u) * 10) : 1);
          });
          g.label('载体蛋白 · 构象变化', [0.0, 1.46, 0.45], { tone: 'light', dx: 0, dy: -46, narrowText: '载体蛋白' });

          /* --- 右：钠钾泵（主动运输） --- */
          pump(g, [2.05, 0, 0.42], 1.0);
          var pumpIon = ion(g, 'gold', 0.1);
          var atpBall = g.sphere({ r: 0.12, color: 'coral', emissive: 'coral', emissiveIntensity: 0.35, seg: 14 });
          g.animate(function (t) {
            var u = (t * 0.22) % 1;
            pumpIon.position.set(2.05, -1.7 + u * 3.4, 0.42);
            pumpIon.visible = u > 0.06 && u < 0.94;
            var v = (t * 0.42) % 1;
            atpBall.position.set(2.05 - 0.55 - v * 0.55, -0.2 + Math.sin(v * Math.PI) * 0.25, 0.95);
            atpBall.scale.setScalar(Math.max(0.001, Math.sin(v * Math.PI)));
          });
          g.label('钠钾泵 · 耗 ATP', [2.05, 1.5, 0.42], { tone: 'amber', dx: 12, dy: -32, narrowText: '钠钾泵', narrowDx: 0, narrowDy: -30 });

          g.label('通道蛋白 · 顺浓度', [-2.05, 1.5, 0.42], { tone: 'light', dx: -4, dy: -34, narrowText: '通道蛋白', narrowDx: -8, narrowDy: -32 });
          g.label('细胞外', [-3.42, 2.0, 0.42], { tone: 'plain', dx: 0, dy: 0, narrowHide: true });
          g.label('细胞内', [-3.42, -2.05, 0.42], { tone: 'plain', dx: 0, dy: 0, narrowHide: true });
        }
      },

      /* ============================ 04 线粒体 ============================ */
      {
        tab: '04 线粒体',
        title: '内膜为什么折叠成嵴',
        lead: '内膜向内折成嵴，把膜面积放大，才能装下更多 ATP 合酶。',
        caption: '三维几何示意 · 非按比例 · 仅展示 7 个嵴',
        camera: { azimuth: -26, elevation: 18, zoom: 0.86 },
        frame: { wide: [0.62, 0.5], narrow: [0.5, 0.64] },
        notes: [
          '双层膜：外膜平滑，内膜向内折叠',
          '嵴极大增加了内膜的表面积',
          '基质中含环状 DNA 与核糖体'
        ],
        build: function (g) {
          var grp = g.group([0, 0, 0]);
          // 外膜
          var outer = [[0.0, -1.7], [0.42, -1.62], [0.72, -1.25], [0.86, -0.6], [0.88, 0], [0.86, 0.6], [0.72, 1.25], [0.42, 1.62], [0.0, 1.7]];
          g.lathe({ points: outer, seg: 32, rot: [0, 0, Math.PI / 2], color: 'green', opacity: 0.34, rough: 0.3, parent: grp });
          // 内膜
          g.lathe({
            points: outer.map(function (p) { return [p[0] * 0.8, p[1] * 0.86]; }),
            seg: 28, rot: [0, 0, Math.PI / 2], color: 'amber', opacity: 0.3, rough: 0.36, parent: grp
          });
          // 嵴：沿长轴间隔排列的环状褶皱
          for (var i = 0; i < 7; i++) {
            var x = -0.84 + i * 0.28;
            g.torus({
              r: 0.42 - Math.abs(x) * 0.14, tube: 0.052, arc: Math.PI * 1.35,
              rot: [0, Math.PI / 2, (i % 2 ? 0 : Math.PI) + 0.4], at: [x, 0, 0],
              color: 'coral', rough: 0.48, parent: grp
            });
          }
          // 基质里的核糖体与环状 DNA
          for (var k = 0; k < 9; k++) {
            g.sphere({
              r: 0.045,
              at: [(k % 3 - 1) * 0.36 + (k % 2) * 0.12, (k % 4 - 1.5) * 0.2, (k % 2 ? 0.17 : -0.19)],
              color: 'gold', parent: grp, seg: 10
            });
          }
          g.tube({
            points: [[0.12, 0.26, 0.1], [0.32, 0.34, -0.1], [0.54, 0.18, 0.04], [0.36, 0.04, 0.2], [0.12, 0.1, 0.08], [0.12, 0.26, 0.1]],
            r: 0.032, color: 'teal', parent: grp
          });

          g.label('外膜', [1.28, 1.06, 0], { tone: 'light', dx: 40, dy: -20 });
          g.label('内膜与嵴', [0.16, 0.52, 0.44], { tone: 'coral', dx: 20, dy: -62 });
          g.label('基质', [0.42, -0.42, 0.42], { tone: 'plain', dx: 34, dy: 46 });
          g.label('环状 DNA', [0.5, 0.24, 0.1], { tone: 'teal', dx: 66, dy: -22 });
        }
      }
    ]
  };
})();
