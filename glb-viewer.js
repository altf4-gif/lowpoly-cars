/* 3D-просмотрщик low-poly машин (WebGL2, без внешних библиотек).
 *
 * Работает прямо с диска (file://): GLB лежат в models_data.js
 * (base64, генерируется tools/build_glb_data.py), поэтому fetch не нужен.
 *
 * Управление:
 *   - тянуть мышью / пальцем — вращать;
 *   - колесо / щипок двумя пальцами — приблизить-отдалить;
 *   - ПКМ или Shift+тянуть — сдвинуть;
 *   - двойной клик — сброс вида;
 *   - Esc — закрыть, ←/→ — соседняя модель.
 *
 * API: window.Car3D.open(glbHref), window.Car3D.close().
 * Ссылки: index.html#3d=solaris_v6.glb открывает модель сразу.
 */
(function () {
  'use strict';

  var BG = [92 / 255, 130 / 255, 73 / 255];   // оливковый фон серии #5C8249
  var DEFAULT_YAW = 0.72;                     // ~41°: нос вправо-вниз, как в рендерах
  var DEFAULT_PITCH = 0.50;                   // ~29°
  var FOV_DEG = 32;

  // ==========================================================================
  //  Математика (column-major mat4, как в WebGL)
  // ==========================================================================
  function mat4Identity() {
    return new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
  }
  function mat4Mul(a, b) {
    var o = new Float32Array(16);
    for (var c = 0; c < 4; c++) {
      var b0 = b[c * 4], b1 = b[c * 4 + 1], b2 = b[c * 4 + 2], b3 = b[c * 4 + 3];
      o[c * 4] = a[0] * b0 + a[4] * b1 + a[8] * b2 + a[12] * b3;
      o[c * 4 + 1] = a[1] * b0 + a[5] * b1 + a[9] * b2 + a[13] * b3;
      o[c * 4 + 2] = a[2] * b0 + a[6] * b1 + a[10] * b2 + a[14] * b3;
      o[c * 4 + 3] = a[3] * b0 + a[7] * b1 + a[11] * b2 + a[15] * b3;
    }
    return o;
  }
  function mat4FromTRS(t, q, s) {
    var x = q[0], y = q[1], z = q[2], w = q[3];
    var x2 = x + x, y2 = y + y, z2 = z + z;
    var xx = x * x2, xy = x * y2, xz = x * z2;
    var yy = y * y2, yz = y * z2, zz = z * z2;
    var wx = w * x2, wy = w * y2, wz = w * z2;
    var sx = s[0], sy = s[1], sz = s[2];
    return new Float32Array([
      (1 - (yy + zz)) * sx, (xy + wz) * sx, (xz - wy) * sx, 0,
      (xy - wz) * sy, (1 - (xx + zz)) * sy, (yz + wx) * sy, 0,
      (xz + wy) * sz, (yz - wx) * sz, (1 - (xx + yy)) * sz, 0,
      t[0], t[1], t[2], 1
    ]);
  }
  function mat4Perspective(fovy, aspect, near, far) {
    var f = 1 / Math.tan(fovy / 2), nf = 1 / (near - far);
    return new Float32Array([
      f / aspect, 0, 0, 0,
      0, f, 0, 0,
      0, 0, (far + near) * nf, -1,
      0, 0, 2 * far * near * nf, 0
    ]);
  }
  function mat4LookAt(eye, target, up) {
    var zx = eye[0] - target[0], zy = eye[1] - target[1], zz = eye[2] - target[2];
    var zl = Math.sqrt(zx * zx + zy * zy + zz * zz) || 1;
    zx /= zl; zy /= zl; zz /= zl;
    var xx = up[1] * zz - up[2] * zy, xy = up[2] * zx - up[0] * zz, xz = up[0] * zy - up[1] * zx;
    var xl = Math.sqrt(xx * xx + xy * xy + xz * xz) || 1;
    xx /= xl; xy /= xl; xz /= xl;
    var yx = zy * xz - zz * xy, yy = zz * xx - zx * xz, yz = zx * xy - zy * xx;
    return new Float32Array([
      xx, yx, zx, 0,
      xy, yy, zy, 0,
      xz, yz, zz, 0,
      -(xx * eye[0] + xy * eye[1] + xz * eye[2]),
      -(yx * eye[0] + yy * eye[1] + yz * eye[2]),
      -(zx * eye[0] + zy * eye[1] + zz * eye[2]),
      1
    ]);
  }

  // ==========================================================================
  //  Разбор GLB и сборка одной геометрии (позиции/нормали/цвет/индексы)
  // ==========================================================================
  var GLB_MAGIC = 0x46546C67, CHUNK_JSON = 0x4E4F534A, CHUNK_BIN = 0x004E4942;
  var COMP = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };
  var NCOMP = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT2: 4, MAT3: 9, MAT4: 16 };

  function b64ToBytes(b64) {
    var bin = atob(b64);
    var n = bin.length, out = new Uint8Array(n);
    for (var i = 0; i < n; i++) out[i] = bin.charCodeAt(i);
    return out;
  }

  function parseGLB(bytes) {
    var dv = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
    if (dv.getUint32(0, true) !== GLB_MAGIC) throw new Error('Файл не является GLB');
    var off = 12, json = null, bin = null;
    while (off + 8 <= bytes.byteLength) {
      var len = dv.getUint32(off, true), type = dv.getUint32(off + 4, true);
      var start = off + 8;
      if (type === CHUNK_JSON) {
        json = JSON.parse(new TextDecoder('utf-8').decode(bytes.subarray(start, start + len)));
      } else if (type === CHUNK_BIN) {
        bin = bytes.subarray(start, start + len);
      }
      off = start + len;
    }
    if (!json || !bin) throw new Error('Повреждённый GLB');
    return { json: json, bin: bin };
  }

  function readAccessor(g, bin, idx) {
    var acc = g.accessors[idx], bv = g.bufferViews[acc.bufferView];
    var Ctor = COMP[acc.componentType], nc = NCOMP[acc.type], count = acc.count;
    var total = count * nc;
    var base = bin.byteOffset + (bv.byteOffset || 0) + (acc.byteOffset || 0);
    var elemBytes = Ctor.BYTES_PER_ELEMENT * nc;
    var stride = bv.byteStride || 0;
    if ((!stride || stride === elemBytes) && (base % Ctor.BYTES_PER_ELEMENT) === 0) {
      return new Ctor(bin.buffer, base, total);
    }
    var out = new Ctor(total);
    var dv = new DataView(bin.buffer, bin.byteOffset);
    var step = stride || elemBytes;
    for (var i = 0; i < count; i++) {
      var p = (bv.byteOffset || 0) + (acc.byteOffset || 0) + i * step;
      for (var c = 0; c < nc; c++) {
        var q = p + c * Ctor.BYTES_PER_ELEMENT;
        var v = 0;
        if (acc.componentType === 5126) v = dv.getFloat32(q, true);
        else if (acc.componentType === 5123) v = dv.getUint16(q, true);
        else if (acc.componentType === 5125) v = dv.getUint32(q, true);
        else if (acc.componentType === 5121) v = dv.getUint8(q);
        else if (acc.componentType === 5122) v = dv.getInt16(q, true);
        else if (acc.componentType === 5120) v = dv.getInt8(q);
        out[i * nc + c] = v;
      }
    }
    return out;
  }

  function buildModel(g, bin) {
    var mats = (g.materials || []).map(function (m) {
      var p = m.pbrMetallicRoughness || {};
      var c = p.baseColorFactor || [1, 1, 1, 1];
      var e = m.emissiveFactor || [0, 0, 0];
      return {
        r: c[0], g: c[1], b: c[2],
        metal: p.metallicFactor === undefined ? 1 : p.metallicFactor,
        rough: p.roughnessFactor === undefined ? 1 : p.roughnessFactor,
        er: e[0], eg: e[1], eb: e[2]
      };
    });
    var items = [], totalV = 0, totalI = 0;
    var scene = g.scenes[g.scene || 0];
    function visit(ni, parent) {
      var node = g.nodes[ni];
      var local = node.matrix
        ? new Float32Array(node.matrix)
        : mat4FromTRS(node.translation || [0, 0, 0], node.rotation || [0, 0, 0, 1], node.scale || [1, 1, 1]);
      var world = mat4Mul(parent, local);
      if (node.mesh !== undefined) {
        g.meshes[node.mesh].primitives.forEach(function (pr) {
          if ((pr.mode === undefined ? 4 : pr.mode) !== 4) return;
          var pa = g.accessors[pr.attributes.POSITION];
          var ic = pr.indices !== undefined ? g.accessors[pr.indices].count : pa.count;
          items.push({
            prim: pr, world: world, vcount: pa.count, icount: ic - (ic % 3),
            mat: pr.material !== undefined ? mats[pr.material] : null
          });
          totalV += pa.count; totalI += ic - (ic % 3);
        });
      }
      (node.children || []).forEach(function (ch) { visit(ch, world); });
    }
    scene.nodes.forEach(function (ni) { visit(ni, mat4Identity()); });

    var stride = 11; // pos3 + nrm3 + col3 + par2
    var vdata = new Float32Array(totalV * stride);
    var idx = new Uint32Array(totalI);
    var vOff = 0, iOff = 0;
    var minX = 1e9, minY = 1e9, minZ = 1e9, maxX = -1e9, maxY = -1e9, maxZ = -1e9;
    var DEF = { r: 0.75, g: 0.75, b: 0.75, metal: 0, rough: 0.8, er: 0, eg: 0, eb: 0 };

    items.forEach(function (it) {
      var pr = it.prim, m = it.world, mt = it.mat || DEF;
      var P = readAccessor(g, bin, pr.attributes.POSITION);
      var N = pr.attributes.NORMAL !== undefined ? readAccessor(g, bin, pr.attributes.NORMAL) : null;
      var er = mt.er, eg = mt.eg, eb = mt.eb;
      var hasEm = (er + eg + eb) > 0;
      for (var i = 0; i < it.vcount; i++) {
        var x = P[i * 3], y = P[i * 3 + 1], z = P[i * 3 + 2];
        var px = m[0] * x + m[4] * y + m[8] * z + m[12];
        var py = m[1] * x + m[5] * y + m[9] * z + m[13];
        var pz = m[2] * x + m[6] * y + m[10] * z + m[14];
        if (px < minX) minX = px; if (px > maxX) maxX = px;
        if (py < minY) minY = py; if (py > maxY) maxY = py;
        if (pz < minZ) minZ = pz; if (pz > maxZ) maxZ = pz;
        var nx = 0, ny = 1, nz = 0;
        if (N) {
          var ax = N[i * 3], ay = N[i * 3 + 1], az = N[i * 3 + 2];
          nx = m[0] * ax + m[4] * ay + m[8] * az;
          ny = m[1] * ax + m[5] * ay + m[9] * az;
          nz = m[2] * ax + m[6] * ay + m[10] * az;
          var nl = Math.sqrt(nx * nx + ny * ny + nz * nz) || 1;
          nx /= nl; ny /= nl; nz /= nl;
        }
        var o = (vOff + i) * stride;
        vdata[o] = px; vdata[o + 1] = py; vdata[o + 2] = pz;
        vdata[o + 3] = nx; vdata[o + 4] = ny; vdata[o + 5] = nz;
        // emissive-материалы кладём в цвет с запасом, в шейдере учитываем par.z
        vdata[o + 6] = hasEm ? er : mt.r;
        vdata[o + 7] = hasEm ? eg : mt.g;
        vdata[o + 8] = hasEm ? eb : mt.b;
        vdata[o + 9] = mt.metal;
        vdata[o + 10] = mt.rough;
      }
      var I = pr.indices !== undefined
        ? readAccessor(g, bin, pr.indices)
        : (function () { var a = new Uint32Array(it.vcount); for (var k = 0; k < it.vcount; k++) a[k] = k; return a; })();
      for (var k = 0; k < it.icount; k++) idx[iOff + k] = I[k] + vOff;
      vOff += it.vcount; iOff += it.icount;
    });

    var sx = (maxX - minX) / 2, sy = (maxY - minY) / 2, sz = (maxZ - minZ) / 2;
    return {
      vdata: vdata, idx: idx, vcount: totalV, icount: totalI,
      cx: (minX + maxX) / 2, cy: (minY + maxY) / 2, cz: (minZ + maxZ) / 2,
      hx: sx, hy: sy, hz: sz, yMin: minY,
      radius: Math.sqrt(sx * sx + sy * sy + sz * sz) || 1
    };
  }

  // ==========================================================================
  //  Шейдеры
  // ==========================================================================
  var CAR_VS = [
    'attribute vec3 aPos; attribute vec3 aNrm; attribute vec3 aCol; attribute vec2 aPar;',
    'uniform mat4 uVP;',
    'varying vec3 vPos; varying vec3 vNrm; varying vec3 vCol; varying vec2 vPar;',
    'void main(){',
    '  vPos = aPos; vNrm = aNrm; vCol = aCol; vPar = aPar;',
    '  gl_Position = uVP * vec4(aPos, 1.0);',
    '}'
  ].join('\n');

  var CAR_FS = [
    'precision highp float;',
    'varying vec3 vPos; varying vec3 vNrm; varying vec3 vCol; varying vec2 vPar;',
    'uniform vec3 uCam;',
    'void main(){',
    '  vec3 N = normalize(vNrm);',
    '  if (!gl_FrontFacing) N = -N;',
    '  vec3 V = normalize(uCam - vPos);',
    '  vec3 base = vCol;',
    '  float metal = clamp(vPar.x, 0.0, 1.0);',
    '  float rough = clamp(vPar.y, 0.04, 1.0);',
    '  vec3 L1 = normalize(vec3(0.45, 0.85, 0.55));',   // солнце: спереди-справа-сверху
    '  vec3 L2 = normalize(vec3(-0.65, 0.35, -0.45));', // холодная заливка
    '  vec3 diffuseCol = base * (1.0 - 0.85 * metal);',
    '  vec3 specCol = mix(vec3(0.04), base, metal);',
    '  vec3 sky = vec3(0.52, 0.58, 0.66);',
    '  vec3 grd = vec3(0.20, 0.22, 0.16);',
    '  vec3 amb = mix(grd, sky, N.y * 0.5 + 0.5);',
    '  float ndl = max(dot(N, L1), 0.0);',
    '  vec3 col = diffuseCol * (amb * 0.62 + vec3(1.0, 0.97, 0.90) * ndl * 1.45);',
    '  float ndl2 = max(dot(N, L2), 0.0);',
    '  col += diffuseCol * vec3(0.55, 0.65, 0.85) * ndl2 * 0.42;',
    '  vec3 H = normalize(L1 + V);',
    '  float shin = exp2(10.0 * (1.0 - rough) + 1.0);',
    '  float sp = pow(max(dot(N, H), 0.0), shin) * (shin + 8.0) * 0.025;',
    '  col += specCol * sp * ndl * 1.5;',
    '  vec3 R = reflect(-V, N);',
    '  float sy = clamp(R.y * 0.5 + 0.5, 0.0, 1.0);',
    '  vec3 env = mix(vec3(0.10, 0.12, 0.10), vec3(0.86, 0.90, 0.97), sy);',
    '  col += specCol * env * (0.12 + 0.88 * metal) * (1.0 - rough * 0.6);',
    '  col *= 0.82;',
    '  col = (col * (2.51 * col + 0.03)) / (col * (2.43 * col + 0.59) + 0.14);',
    '  col = pow(clamp(col, 0.0, 1.0), vec3(1.0 / 2.2));',
    '  gl_FragColor = vec4(col, 1.0);',
    '}'
  ].join('\n');

  var GND_VS = [
    'attribute vec2 aXZ;',
    'uniform mat4 uVP; uniform vec3 uCenter; uniform float uGroundY;',
    'varying vec3 vPos;',
    'void main(){',
    '  vPos = vec3(uCenter.x + aXZ.x, uGroundY, uCenter.z + aXZ.y);',
    '  gl_Position = uVP * vec4(vPos, 1.0);',
    '}'
  ].join('\n');

  var GND_FS = [
    'precision highp float;',
    'varying vec3 vPos;',
    'uniform vec2 uCenterXZ; uniform vec2 uRad; uniform float uExt; uniform vec3 uBg;',
    'void main(){',
    '  vec2 d = (vPos.xz - uCenterXZ) / uRad;',
    '  float r = length(d);',
    '  float core = smoothstep(0.25, 1.10, r);',            // контактная тень под машиной
    '  float soft = smoothstep(0.55, 1.75, r);',
    '  float sh = mix(core, soft, 0.42);',
    '  vec3 col = uBg * mix(0.58, 1.0, sh);',
    '  float dist = length(vPos.xz - uCenterXZ) / uExt;',
    '  float fade = smoothstep(0.30, 0.92, dist);',
    '  col = mix(col, uBg, fade);',
    '  gl_FragColor = vec4(col, 1.0);',
    '}'
  ].join('\n');

  function compile(gl, type, src) {
    var s = gl.createShader(type);
    gl.shaderSource(s, src); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) {
      throw new Error('Shader: ' + gl.getShaderInfoLog(s));
    }
    return s;
  }
  function makeProgram(gl, vs, fs) {
    var p = gl.createProgram();
    gl.attachShader(p, compile(gl, gl.VERTEX_SHADER, vs));
    gl.attachShader(p, compile(gl, gl.FRAGMENT_SHADER, fs));
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) {
      throw new Error('Program: ' + gl.getProgramInfoLog(p));
    }
    return p;
  }

  // ==========================================================================
  //  Стили и разметка модального 3D-просмотра
  // ==========================================================================
  var CSS = [
    '.lnk.v3d{background:rgba(92,130,73,.28); border-color:rgba(169,201,107,.55); color:#cfe6a2; cursor:pointer; font:inherit; font-size:12px; padding:4px 9px; border-radius:8px; transition:background .18s, border-color .18s, color .18s;}',
    '.lnk.v3d:hover{background:var(--accent, #a9c96b); color:#141a0e; border-color:var(--accent, #a9c96b);}',
    '.vw{position:fixed; inset:0; z-index:95; display:flex; opacity:0; visibility:hidden; pointer-events:none; transition:opacity .22s ease, visibility .22s ease; background:#0d100b;}',
    '.vw.open{opacity:1; visibility:visible; pointer-events:auto;}',
    '#v3dCanvas{position:absolute; inset:0; width:100%; height:100%; display:block; touch-action:none; cursor:grab; outline:none;}',
    '#v3dCanvas.drag{cursor:grabbing;}',
    '.vw-top{position:absolute; left:0; right:0; top:0; padding:12px 16px; display:flex; align-items:flex-start; gap:12px; pointer-events:none; background:linear-gradient(rgba(13,16,11,.72), rgba(13,16,11,0));}',
    '.vw-top > *{pointer-events:auto;}',
    '.vw-title{flex:1; min-width:0; color:#f2f6e8; text-shadow:0 1px 3px rgba(0,0,0,.55); line-height:1.3;}',
    '.vw-title strong{display:block; font-size:17px; font-weight:650;}',
    '.vw-title small{display:block; color:rgba(240,246,228,.8); font-size:12px;}',
    '.vw-btns{display:flex; gap:8px; align-items:center;}',
    '.vw-btn{border:1px solid rgba(255,255,255,.22); background:rgba(17,21,15,.72); color:#eef3e2; border-radius:999px; padding:7px 13px; font:inherit; font-size:13px; cursor:pointer; backdrop-filter:blur(6px); -webkit-backdrop-filter:blur(6px); transition:background .15s, color .15s, border-color .15s;}',
    '.vw-btn:hover{background:#a9c96b; color:#141a0e; border-color:#a9c96b;}',
    '.vw-btn.on{background:#a9c96b; color:#141a0e; border-color:#a9c96b;}',
    '.vw-btn:focus-visible{outline:2px solid #a9c96b; outline-offset:2px;}',
    '.vw-close{width:40px; height:40px; padding:0; font-size:18px; border-radius:50%;}',
    '.vw-bottom{position:absolute; left:50%; transform:translateX(-50%); bottom:16px; display:flex; gap:6px; align-items:center; background:rgba(17,21,15,.78); border:1px solid rgba(255,255,255,.14); border-radius:999px; padding:5px 8px; backdrop-filter:blur(6px); -webkit-backdrop-filter:blur(6px);}',
    '.vw-nav{width:36px; height:36px; padding:0; font-size:20px; line-height:1; border-radius:50%;}',
    '.vw-count{color:#eef3e2; font-size:13px; min-width:64px; text-align:center; font-variant-numeric:tabular-nums;}',
    '.vw-hint{position:absolute; left:16px; bottom:20px; color:rgba(244,248,235,.92); font-size:12px; line-height:1.45; text-shadow:0 1px 3px rgba(0,0,0,.65); pointer-events:none; max-width:34vw;}',
    '.vw-hint b{color:#fff; font-weight:600;}',
    '.vw-dl{position:absolute; right:16px; bottom:16px;}',
    '.vw-load{position:absolute; inset:0; display:grid; place-items:center; color:#f2f6e8; font-size:15px; letter-spacing:.2px; pointer-events:none; opacity:0; transition:opacity .15s; text-shadow:0 1px 3px rgba(0,0,0,.5);}',
    '.vw-load.show{opacity:1;}',
    '.vw-err{position:absolute; left:50%; top:50%; transform:translate(-50%,-50%); max-width:520px; text-align:center; color:#f2f6e8; background:rgba(17,21,15,.86); border:1px solid rgba(255,255,255,.18); border-radius:12px; padding:16px 20px; display:none;}',
    '@media (max-width:760px){',
    '  .vw-hint{display:none;}',
    '  .vw-dl{bottom:72px; right:50%; transform:translateX(50%);}',
    '  .vw-title strong{font-size:14px;}',
    '  .vw-btn{padding:6px 10px; font-size:12px;}',
    '}'
  ].join('\n');

  var dom = null;
  function buildDom() {
    if (dom) return dom;
    var st = document.createElement('style');
    st.id = 'v3d-style';
    st.textContent = CSS;
    document.head.appendChild(st);

    var w = document.createElement('div');
    w.className = 'vw';
    w.id = 'vw';
    w.setAttribute('role', 'dialog');
    w.setAttribute('aria-modal', 'true');
    w.setAttribute('aria-label', '3D-просмотр модели');
    w.innerHTML =
      '<canvas id="v3dCanvas" tabindex="0"></canvas>' +
      '<div class="vw-top">' +
        '<div class="vw-title"><strong id="vwName"></strong><small id="vwSub"></small></div>' +
        '<div class="vw-btns">' +
          '<button type="button" class="vw-btn" id="vwReset" title="Сбросить ракурс (двойной клик)">&#8634; Сброс</button>' +
          '<button type="button" class="vw-btn" id="vwAuto" title="Автоматическое вращение">&#9654; Вращение</button>' +
          '<button type="button" class="vw-btn vw-close" id="vwClose" aria-label="Закрыть">&#10005;</button>' +
        '</div>' +
      '</div>' +
      '<div class="vw-hint"><b>Тянуть</b> — вращать · <b>колесо</b> / щипок — приблизить · <b>ПКМ</b> или Shift — сдвинуть · <b>2× клик</b> — сброс</div>' +
      '<a class="vw-btn vw-dl" id="vwDl" href="#" download>GLB &#8595;</a>' +
      '<div class="vw-bottom">' +
        '<button type="button" class="vw-btn vw-nav" id="vwPrev" aria-label="Предыдущая модель">&#8249;</button>' +
        '<span class="vw-count" id="vwCount"></span>' +
        '<button type="button" class="vw-btn vw-nav" id="vwNext" aria-label="Следующая модель">&#8250;</button>' +
      '</div>' +
      '<div class="vw-load" id="vwLoad">Загрузка 3D-модели…</div>' +
      '<div class="vw-err" id="vwErr"></div>';
    document.body.appendChild(w);
    w.addEventListener('click', function (e) { if (e.target === w) closeViewer(); });
    dom = {
      root: w,
      canvas: document.getElementById('v3dCanvas'),
      name: document.getElementById('vwName'),
      sub: document.getElementById('vwSub'),
      count: document.getElementById('vwCount'),
      load: document.getElementById('vwLoad'),
      err: document.getElementById('vwErr'),
      dl: document.getElementById('vwDl'),
      btnReset: document.getElementById('vwReset'),
      btnAuto: document.getElementById('vwAuto'),
      btnClose: document.getElementById('vwClose'),
      btnPrev: document.getElementById('vwPrev'),
      btnNext: document.getElementById('vwNext')
    };
    return dom;
  }

  // ==========================================================================
  //  Состояние просмотрщика и WebGL
  // ==========================================================================
  var reduceMotion = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  var gl = null, glCar = null, glGnd = null, locCar = null, locGnd = null;
  var glBuf = null;          // { vbo, ibo, quad }
  var gfxModel = null;       // текущая модель (данные)
  var modelName = null;
  var isOpen = false;
  var rafId = 0, lastT = 0;
  var state = {
    yaw: DEFAULT_YAW, pitch: DEFAULT_PITCH, zoom: 1, auto: !reduceMotion,
    dist: 1, fit: 1, target: [0, 0, 0], center: [0, 0, 0]
  };

  function glInit() {
    if (gl) return true;
    var d = buildDom();
    gl = d.canvas.getContext('webgl2', { antialias: true, alpha: false, powerPreference: 'high-performance' });
    if (!gl) {
      showError('Браузер не поддерживает WebGL2 — 3D-просмотр недоступен.');
      return false;
    }
    glCar = makeProgram(gl, CAR_VS, CAR_FS);
    glGnd = makeProgram(gl, GND_VS, GND_FS);
    locCar = {
      aPos: gl.getAttribLocation(glCar, 'aPos'), aNrm: gl.getAttribLocation(glCar, 'aNrm'),
      aCol: gl.getAttribLocation(glCar, 'aCol'), aPar: gl.getAttribLocation(glCar, 'aPar'),
      uVP: gl.getUniformLocation(glCar, 'uVP'), uCam: gl.getUniformLocation(glCar, 'uCam')
    };
    locGnd = {
      aXZ: gl.getAttribLocation(glGnd, 'aXZ'), uVP: gl.getUniformLocation(glGnd, 'uVP'),
      uCenterXZ: gl.getUniformLocation(glGnd, 'uCenterXZ'), uRad: gl.getUniformLocation(glGnd, 'uRad'),
      uExt: gl.getUniformLocation(glGnd, 'uExt'), uBg: gl.getUniformLocation(glGnd, 'uBg'),
      uGroundY: gl.getUniformLocation(glGnd, 'uGroundY')
    };
    glBuf = { vbo: gl.createBuffer(), ibo: gl.createBuffer(), quad: gl.createBuffer() };
    return true;
  }

  function freeModelBuffers() {
    if (!gl || !glBuf) return;
    gl.bindBuffer(gl.ARRAY_BUFFER, null);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, null);
    gfxModel = null;
  }

  function uploadModel(m) {
    gl.bindBuffer(gl.ARRAY_BUFFER, glBuf.vbo);
    gl.bufferData(gl.ARRAY_BUFFER, m.vdata, gl.STATIC_DRAW);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, glBuf.ibo);
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, m.idx, gl.STATIC_DRAW);
  }

  function showError(msg) {
    var d = buildDom();
    d.err.textContent = msg;
    d.err.style.display = 'block';
    d.load.classList.remove('show');
  }
  function hideError() { if (dom) { dom.err.style.display = 'none'; } }

  // ==========================================================================
  //  Загрузка модели
  // ==========================================================================
  function fitDistance(m, aspect) {
    var fov = FOV_DEG * Math.PI / 180;
    var hv = Math.tan(fov / 2) * aspect;
    var hf = Math.atan(hv);
    var halfMin = Math.min(fov / 2, hf);
    return m.radius / Math.sin(halfMin) * 0.92;
  }

  function resize() {
    var d = dom;
    var cw = d.canvas.clientWidth || window.innerWidth;
    var ch = d.canvas.clientHeight || window.innerHeight;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var w = Math.max(1, Math.round(cw * dpr)), h = Math.max(1, Math.round(ch * dpr));
    if (d.canvas.width !== w || d.canvas.height !== h) {
      d.canvas.width = w; d.canvas.height = h;
    }
    if (gfxModel) {
      state.fit = fitDistance(gfxModel, cw / ch);
    }
  }

  function loadModel(glbName) {
    hideError();
    if (!glInit()) return;
    var raw = window.GLB_DATA && window.GLB_DATA[glbName];
    if (!raw) {
      showError('Модель «' + glbName + '» не найдена в models_data.js. Пересоберите его: python tools/build_glb_data.py');
      gfxModel = null;
      return;
    }
    dom.load.classList.add('show');
    modelName = glbName;
    try {
      var bytes = b64ToBytes(raw);
      var parsed = parseGLB(bytes);
      var m = buildModel(parsed.json, parsed.bin);
      gfxModel = m;
      uploadModel(m);
      state.center = [m.cx, m.cy, m.cz];
      state.target = [m.cx, m.cy, m.cz];
      state.yaw = DEFAULT_YAW; state.pitch = DEFAULT_PITCH; state.zoom = 1;
      state.auto = !reduceMotion;
      resize();
      updateAutoBtn();
      dom.load.classList.remove('show');
    } catch (err) {
      gfxModel = null;
      showError('Не удалось загрузить модель: ' + (err && err.message ? err.message : err));
    }
  }

  // ==========================================================================
  //  Отрисовка
  // ==========================================================================
  function currentBasis() {
    var cy = Math.cos(state.yaw), sy = Math.sin(state.yaw);
    var cp = Math.cos(state.pitch), sp = Math.sin(state.pitch);
    var dir = [cp * sy, sp, cp * cy];                 // от цели к камере
    var right = [cy, 0, -sy];
    var up = [-sp * sy, cp, -sp * cy];
    return { dir: dir, right: right, up: up };
  }

  function draw() {
    if (!gl || !gfxModel) {
      if (gl) {
        gl.viewport(0, 0, dom.canvas.width, dom.canvas.height);
        gl.clearColor(BG[0], BG[1], BG[2], 1);
        gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      }
      return;
    }
    var m = gfxModel;
    var cw = dom.canvas.clientWidth || 1, ch = dom.canvas.clientHeight || 1;
    var aspect = cw / ch;
    state.fit = fitDistance(m, aspect);
    state.dist = state.fit * state.zoom;
    var b = currentBasis();
    var t = state.target;
    var eye = [t[0] + b.dir[0] * state.dist, t[1] + b.dir[1] * state.dist, t[2] + b.dir[2] * state.dist];
    var near = Math.max(m.radius * 0.02, 0.01), far = m.radius * 80 + state.dist * 4;
    var proj = mat4Perspective(FOV_DEG * Math.PI / 180, aspect, near, far);
    var view = mat4LookAt(eye, t, [0, 1, 0]);
    var vp = mat4Mul(proj, view);

    gl.viewport(0, 0, dom.canvas.width, dom.canvas.height);
    gl.clearColor(BG[0], BG[1], BG[2], 1);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST);
    gl.depthFunc(gl.LEQUAL);
    gl.disable(gl.CULL_FACE);
    gl.disable(gl.BLEND);

    // --- пол с мягкой тенью ---
    var E = Math.max(m.radius * 8, 1);
    gl.useProgram(glGnd);
    gl.bindBuffer(gl.ARRAY_BUFFER, glBuf.quad);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([
      -E, -E, E, -E, -E, E, -E, E, E, -E, E, E
    ]), gl.DYNAMIC_DRAW);
    gl.enableVertexAttribArray(locGnd.aXZ);
    gl.vertexAttribPointer(locGnd.aXZ, 2, gl.FLOAT, false, 0, 0);
    gl.uniformMatrix4fv(locGnd.uVP, false, vp);
    gl.uniform2f(locGnd.uCenterXZ, m.cx, m.cz);
    gl.uniform2f(locGnd.uRad, Math.min(Math.max(m.hx * 1.18, m.radius * 0.45), m.radius * 0.95), Math.min(Math.max(m.hz * 1.12, m.radius * 0.55), m.radius * 0.95));
    gl.uniform1f(locGnd.uExt, E);
    gl.uniform3f(locGnd.uBg, BG[0], BG[1], BG[2]);
    gl.uniform1f(locGnd.uGroundY, m.yMin - Math.max(0.0005, m.radius * 0.0006));
    gl.drawArrays(gl.TRIANGLES, 0, 6);
    gl.disableVertexAttribArray(locGnd.aXZ);

    // --- машина ---
    gl.useProgram(glCar);
    gl.bindBuffer(gl.ARRAY_BUFFER, glBuf.vbo);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, glBuf.ibo);
    var stride = 11 * 4;
    gl.enableVertexAttribArray(locCar.aPos);
    gl.vertexAttribPointer(locCar.aPos, 3, gl.FLOAT, false, stride, 0);
    gl.enableVertexAttribArray(locCar.aNrm);
    gl.vertexAttribPointer(locCar.aNrm, 3, gl.FLOAT, false, stride, 3 * 4);
    gl.enableVertexAttribArray(locCar.aCol);
    gl.vertexAttribPointer(locCar.aCol, 3, gl.FLOAT, false, stride, 6 * 4);
    gl.enableVertexAttribArray(locCar.aPar);
    gl.vertexAttribPointer(locCar.aPar, 2, gl.FLOAT, false, stride, 9 * 4);
    gl.uniformMatrix4fv(locCar.uVP, false, vp);
    gl.uniform3f(locCar.uCam, eye[0], eye[1], eye[2]);
    gl.drawElements(gl.TRIANGLES, m.icount, gl.UNSIGNED_INT, 0);
    gl.disableVertexAttribArray(locCar.aPos);
    gl.disableVertexAttribArray(locCar.aNrm);
    gl.disableVertexAttribArray(locCar.aCol);
    gl.disableVertexAttribArray(locCar.aPar);
  }

  function tick(now) {
    rafId = 0;
    if (!isOpen) return;
    var dt = lastT ? Math.min((now - lastT) / 1000, 0.06) : 0.016;
    lastT = now;
    if (state.auto && !drag.active) state.yaw += dt * 0.32;
    draw();
    rafId = requestAnimationFrame(tick);
  }
  function startLoop() {
    lastT = 0;
    if (!rafId) rafId = requestAnimationFrame(tick);
  }
  function stopLoop() {
    if (rafId) { cancelAnimationFrame(rafId); rafId = 0; }
  }

  // ==========================================================================
  //  Управление (вращение / зум / сдвиг)
  // ==========================================================================
  var drag = { active: false, mode: null, ptrs: {}, pinch: null };

  function updateAutoBtn() {
    if (!dom) return;
    dom.btnAuto.classList.toggle('on', !!state.auto);
    dom.btnAuto.innerHTML = state.auto ? '&#10074;&#10074; Вращение' : '&#9654; Вращение';
    dom.btnAuto.setAttribute('aria-pressed', state.auto ? 'true' : 'false');
  }
  function resetView() {
    if (!gfxModel) return;
    state.yaw = DEFAULT_YAW; state.pitch = DEFAULT_PITCH; state.zoom = 1;
    state.target = [gfxModel.cx, gfxModel.cy, gfxModel.cz];
    state.auto = !reduceMotion;
    updateAutoBtn();
  }
  function zoomBy(f) {
    state.zoom = Math.max(0.38, Math.min(4.0, state.zoom * f));
  }
  function panBy(dx, dy) {
    var b = currentBasis();
    var ch = dom.canvas.clientHeight || 1;
    var s = 2 * state.dist * Math.tan(FOV_DEG * Math.PI / 360) / ch;
    var tx = state.target[0] + (-b.right[0] * dx + b.up[0] * dy) * s;
    var ty = state.target[1] + (-b.right[1] * dx + b.up[1] * dy) * s;
    var tz = state.target[2] + (-b.right[2] * dx + b.up[2] * dy) * s;
    var c = state.center, lim = gfxModel ? gfxModel.radius * 1.4 : 1;
    state.target = [
      Math.max(c[0] - lim, Math.min(c[0] + lim, tx)),
      Math.max(c[1] - lim, Math.min(c[1] + lim, ty)),
      Math.max(c[2] - lim, Math.min(c[2] + lim, tz))
    ];
  }
  function ptrCount() {
    var n = 0; for (var k in drag.ptrs) if (drag.ptrs.hasOwnProperty(k)) n++;
    return n;
  }
  function pinchInfo() {
    var ids = Object.keys(drag.ptrs);
    var a = drag.ptrs[ids[0]], b = drag.ptrs[ids[1]];
    var dx = a.x - b.x, dy = a.y - b.y;
    return { dist: Math.sqrt(dx * dx + dy * dy) || 1, mx: (a.x + b.x) / 2, my: (a.y + b.y) / 2 };
  }
  function userInteract() {
    if (state.auto) { state.auto = false; updateAutoBtn(); }
  }

  function bindControls() {
    var cv = dom.canvas;
    cv.addEventListener('pointerdown', function (e) {
      if (!gfxModel) return;
      try { cv.setPointerCapture(e.pointerId); } catch (err) {}
      drag.ptrs[e.pointerId] = { x: e.clientX, y: e.clientY };
      var n = ptrCount();
      if (n === 1) {
        drag.active = true;
        drag.mode = (e.button === 2 || e.shiftKey) ? 'pan' : 'rot';
        drag.pinch = null;
        userInteract();
      } else if (n === 2) {
        drag.active = true;
        drag.mode = 'pinch';
        drag.pinch = pinchInfo();
        userInteract();
      }
      cv.classList.add('drag');
      e.preventDefault();
    });
    cv.addEventListener('pointermove', function (e) {
      var p = drag.ptrs[e.pointerId];
      if (!p || !gfxModel) return;
      var dx = e.clientX - p.x, dy = e.clientY - p.y;
      p.x = e.clientX; p.y = e.clientY;
      if (drag.mode === 'rot' && ptrCount() === 1) {
        state.yaw -= dx * 0.0078;
        state.pitch = Math.max(0.03, Math.min(1.50, state.pitch + dy * 0.0062));
      } else if (drag.mode === 'pan' && ptrCount() === 1) {
        panBy(dx, dy);
      } else if (drag.mode === 'pinch' && ptrCount() >= 2) {
        var pi = pinchInfo();
        if (drag.pinch) {
          zoomBy(drag.pinch.dist / pi.dist);
          panBy(pi.mx - drag.pinch.mx, pi.my - drag.pinch.my);
        }
        drag.pinch = pi;
      }
      e.preventDefault();
    });
    function up(e) {
      if (!drag.ptrs[e.pointerId]) return;
      delete drag.ptrs[e.pointerId];
      if (ptrCount() < 2) drag.pinch = null;
      if (ptrCount() === 0) { drag.active = false; drag.mode = null; cv.classList.remove('drag'); }
      else if (ptrCount() === 1) { drag.mode = 'rot'; }
    }
    cv.addEventListener('pointerup', up);
    cv.addEventListener('pointercancel', up);
    cv.addEventListener('wheel', function (e) {
      if (!gfxModel) return;
      e.preventDefault();
      userInteract();
      zoomBy(Math.exp(e.deltaY * 0.0011));
    }, { passive: false });
    cv.addEventListener('contextmenu', function (e) { e.preventDefault(); });
    cv.addEventListener('dblclick', function (e) { e.preventDefault(); resetView(); });
    window.addEventListener('resize', function () { if (isOpen) resize(); });
  }

  // ==========================================================================
  //  Список моделей и навигация
  // ==========================================================================
  function glbOfCard(card) {
    var a = card.querySelector('.links a[href$=".glb"], .links a[href$=".GLB"]');
    return a ? a.getAttribute('href') : null;
  }
  function visibleCards() {
    return Array.prototype.slice.call(document.querySelectorAll('.card')).filter(function (c) {
      var sec = c.closest('section.cat');
      return (!sec || !sec.hidden) && !c.hidden && glbOfCard(c);
    });
  }
  var list = [];   // [{ glb, card }]
  var cur = 0;

  function setHash(glb) {
    var base = location.pathname + location.search;
    try {
      history.replaceState(null, '', glb ? base + '#3d=' + encodeURIComponent(glb) : base);
    } catch (err) {}
  }
  function parseHash() {
    var m = /[#&]3d=([^&]+)/.exec(location.hash || '');
    return m ? decodeURIComponent(m[1]) : null;
  }

  function updateHeader() {
    var item = list[cur];
    if (!item) return;
    var card = item.card;
    var title = (card && card.dataset.title) || item.glb;
    var parts = title.split(' — ');
    dom.name.textContent = parts.length > 1 ? parts.slice(1).join(' — ') : title;
    dom.sub.textContent = (parts.length > 1 ? parts[0] + ' · ' : '') + '3D-просмотр (GLB)';
    dom.count.textContent = (cur + 1) + ' / ' + list.length;
    dom.dl.href = item.glb;
    dom.dl.setAttribute('download', item.glb);
    document.title = (parts.length > 1 ? parts[0] + ' — ' : '') + '3D: ' + (card ? card.dataset.title : item.glb);
  }

  function showModel(i) {
    if (!list.length) return;
    cur = (i + list.length) % list.length;
    var item = list[cur];
    updateHeader();
    loadModel(item.glb);
    setHash(item.glb);
  }

  function openViewer(glb) {
    var d = buildDom();
    if (!gl) {
      if (!glInit()) {
        // WebGL2 недоступен — показываем сообщение, но даём закрыть окно
        isOpen = true;
        d.root.classList.add('open');
        document.body.style.overflow = 'hidden';
        bindButtons();
        return;
      }
      bindControls();
      bindButtons();
    }
    var cards = visibleCards();
    list = cards.map(function (c) { return { glb: glbOfCard(c), card: c }; });
    var i = -1;
    for (var k = 0; k < list.length; k++) if (list[k].glb === glb) { i = k; break; }
    if (i < 0) {
      // модель скрыта фильтром или ссылка без карточки — ищем по всем карточкам
      var all = Array.prototype.slice.call(document.querySelectorAll('.card'));
      var found = null;
      all.forEach(function (c) { if (glbOfCard(c) === glb) found = c; });
      if (found) {
        list = all.filter(function (c) { return glbOfCard(c); }).map(function (c) { return { glb: glbOfCard(c), card: c }; });
        for (var k2 = 0; k2 < list.length; k2++) if (list[k2].glb === glb) { i = k2; break; }
      } else {
        list = [{ glb: glb, card: found }];
        i = 0;
      }
    }
    cur = Math.max(0, i);
    var lb = document.getElementById('lb');
    if (lb) lb.classList.remove('open');
    isOpen = true;
    d.root.classList.add('open');
    document.body.style.overflow = 'hidden';
    updateHeader();
    resize();
    loadModel(list[cur].glb);
    setHash(list[cur].glb);
    startLoop();
    try { d.btnClose.focus({ preventScroll: true }); } catch (err) { d.btnClose.focus(); }
  }

  function closeViewer() {
    if (!isOpen) return;
    isOpen = false;
    stopLoop();
    drag.ptrs = {}; drag.active = false; drag.mode = null; drag.pinch = null;
    if (dom) { dom.root.classList.remove('open'); dom.load.classList.remove('show'); }
    freeModelBuffers();
    if (document.getElementById('lb') && !document.getElementById('lb').classList.contains('open')) {
      document.body.style.overflow = '';
    } else if (!document.getElementById('lb')) {
      document.body.style.overflow = '';
    }
    document.title = 'Low-poly полицейские машины — галерея';
    setHash(null);
  }

  function bindButtons() {
    var d = dom;
    d.btnClose.addEventListener('click', closeViewer);
    d.btnReset.addEventListener('click', function () { resetView(); });
    d.btnAuto.addEventListener('click', function () { state.auto = !state.auto; updateAutoBtn(); });
    d.btnPrev.addEventListener('click', function () { showModel(cur - 1); });
    d.btnNext.addEventListener('click', function () { showModel(cur + 1); });
    document.addEventListener('keydown', function (e) {
      if (!isOpen) return;
      if (e.key === 'Escape') { e.preventDefault(); closeViewer(); }
      else if (e.key === 'ArrowLeft') { e.preventDefault(); showModel(cur - 1); }
      else if (e.key === 'ArrowRight') { e.preventDefault(); showModel(cur + 1); }
      else if (e.key === 'Home') { e.preventDefault(); showModel(0); }
      else if (e.key === 'End') { e.preventDefault(); showModel(list.length - 1); }
    });
    window.addEventListener('hashchange', function () {
      var g = parseHash();
      if (g) { if (!isOpen || !list[cur] || list[cur].glb !== g) openViewer(g); }
      else if (isOpen) closeViewer();
    });
  }

  // ==========================================================================
  //  Интеграция со страницей: кнопки «3D» в карточках + запуск
  // ==========================================================================
  function injectCardButtons() {
    var cards = document.querySelectorAll('.card');
    Array.prototype.forEach.call(cards, function (card) {
      var links = card.querySelector('.links');
      var glb = glbOfCard(card);
      if (!links || !glb || links.querySelector('.v3d')) return;
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'lnk v3d';
      b.setAttribute('data-view3d', glb);
      b.title = 'Открыть 3D-модель: вращение и приближение';
      b.innerHTML = '3D &#8635;';
      var anchor = links.querySelector('a[href$=".glb"], a[href$=".GLB"]');
      if (anchor) links.insertBefore(b, anchor); else links.appendChild(b);
    });
  }

  // клик по любой кнопке [data-view3d] (карточки, лайтбокс)
  document.addEventListener('click', function (e) {
    var t = e.target && e.target.closest ? e.target.closest('[data-view3d]') : null;
    if (!t) return;
    e.preventDefault();
    e.stopPropagation();
    openViewer(t.getAttribute('data-view3d'));
  }, true);

  function init() {
    buildDom();
    injectCardButtons();
    var g = parseHash();
    if (g && window.GLB_DATA && window.GLB_DATA[g]) {
      if (!gl) { if (!glInit()) return; bindControls(); bindButtons(); }
      openViewer(g);
    }
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

  window.Car3D = {
    open: function (glb) { openViewer(glb); },
    close: closeViewer,
    refreshButtons: injectCardButtons
  };
})();
