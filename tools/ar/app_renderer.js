// Draws a shipped model in a browser with the app's own shader files, in the same passes as
// MonumentMesh.kt. Used by the demo page and for checking the shaders on a desktop.
// materials: the two shared surface pictures (assets/ar/materials), as loaded images.
function appRenderer(gl, source, bytes, image, materials) {
  const program = (v, f) => {
    const p = gl.createProgram();
    for (const [type, text] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) {
      const s = gl.createShader(type); gl.shaderSource(s, text.trim()); gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
      gl.attachShader(p, s);
    }
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    const seen = {}; return { p, at: n => seen[n] ??= gl.getUniformLocation(p, n) };
  };
  const main = program(source.vert, source.frag), shade = program(source.shadowVert, source.shadowFrag);
  const d = new DataView(bytes.buffer, bytes.byteOffset), n = d.getUint32(12, true);
  const doc = JSON.parse(new TextDecoder().decode(bytes.subarray(20, 20 + n))), base = 28 + n;
  const part = v => bytes.subarray(base + v.byteOffset, base + v.byteOffset + v.byteLength);
  const levels = doc.meshes.map(m => {
    const prim = m.primitives[0], vao = gl.createVertexArray(); gl.bindVertexArray(vao);
    [['POSITION', 3], ['NORMAL', 3], ['COLOR_0', 4], ['TEXCOORD_0', 2], ['_SURFACE', 2], ['_TODAY', 1]].forEach(([name, size], slot) => {
      if (prim.attributes[name] === undefined) return;
      const a = doc.accessors[prim.attributes[name]], v = doc.bufferViews[a.bufferView];
      gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, part(v), gl.STATIC_DRAW);
      gl.enableVertexAttribArray(slot); gl.vertexAttribPointer(slot, size, a.componentType, !!a.normalized, v.byteStride || 0, a.byteOffset || 0);
    });
    const ia = doc.accessors[prim.indices];
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, part(doc.bufferViews[ia.bufferView]), gl.STATIC_DRAW);
    gl.bindVertexArray(null);
    return { vao, ranges: doc.asset.extras?.ranges?.[m.name.slice(3)] ?? null, count: ia.count, box: doc.accessors[prim.attributes.POSITION] };
  });
  gl.vertexAttrib4f(1, 0, 0, 1, 0); gl.vertexAttrib4f(2, 1, 1, 1, 1); gl.vertexAttrib4f(4, 0, 0, 0, 0); gl.vertexAttrib4f(5, .9, 0, 0, 0);
  const masonry = new Float32Array(28); (doc.asset.extras?.masonry ?? []).slice(0, 7).forEach((m, i) => masonry.set(m, i * 4));
  // Only the building throws shadows, so the shadow map covers its parts and no empty ground (as in MonumentMesh.kt).
  const [low, high] = (() => {
    const A = doc.meshes[0].primitives[0].attributes, a = doc.accessors[A.POSITION], c = doc.accessors[A.COLOR_0], lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    if (!c || a.componentType !== 5126) return [levels[0].box.min, levels[0].box.max];
    const v = doc.bufferViews[a.bufferView], w = doc.bufferViews[c.bufferView], from = base + v.byteOffset + (a.byteOffset || 0), alpha = base + w.byteOffset + (c.byteOffset || 0) + 3;
    for (let i = 0; i < a.count; i++) if (d.getUint8(alpha + i * (w.byteStride || 4)) >= 80) for (let k = 0; k < 3; k++) {
      const x = d.getFloat32(from + i * (v.byteStride || 12) + k * 4, true); if (x < lo[k]) lo[k] = x; if (x > hi[k]) hi[k] = x;
    }
    return hi[0] < lo[0] ? [levels[0].box.min, levels[0].box.max] : [lo, hi];
  })(), SHADOW = 2048;
  const texture = (kind, unit) => { gl.activeTexture(gl.TEXTURE0 + unit); const t = gl.createTexture(); gl.bindTexture(kind, t); return t; };
  texture(gl.TEXTURE_2D, 0);
  if (image) { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image); gl.generateMipmap(gl.TEXTURE_2D); }
  else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([255, 255, 255, 255]));
  texture(gl.TEXTURE_2D, 1);
  const near = k => [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER].forEach(p => gl.texParameteri(gl.TEXTURE_2D, p, k));
  gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
  const depth = mm => { gl.activeTexture(gl.TEXTURE1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RG8, mm.length, 1, 0, gl.RG, gl.UNSIGNED_BYTE, new Uint8Array(mm.flatMap(v => [v & 255, v >> 8]))); near(gl.NEAREST); };
  depth([0]);
  texture(gl.TEXTURE_3D, 2);
  let seed = 11; const noise = new Uint8Array(32768).map(() => (seed = (seed * 1103515245 + 12345) >>> 0) >>> 20);
  gl.texImage3D(gl.TEXTURE_3D, 0, gl.R8, 32, 32, 32, 0, gl.RED, gl.UNSIGNED_BYTE, noise); gl.generateMipmap(gl.TEXTURE_3D);
  gl.texParameteri(gl.TEXTURE_3D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
  const shadowMap = texture(gl.TEXTURE_2D, 3);
  gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, SHADOW, SHADOW); near(gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE);
  [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T].forEach(w => gl.texParameteri(gl.TEXTURE_2D, w, gl.CLAMP_TO_EDGE));
  // Ten square tiles, one above the other, become the ten layers.
  (materials ?? [null, null]).forEach((picture, i) => {
    texture(gl.TEXTURE_2D_ARRAY, 4 + i);
    let side = 1, layers = 10, data = new Uint8Array(40).fill(128);
    if (picture) {
      side = picture.naturalWidth || picture.width; layers = (picture.naturalHeight || picture.height) / side;
      const c = document.createElement('canvas'); c.width = side; c.height = side * layers;
      const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(picture, 0, 0); data = new Uint8Array(g.getImageData(0, 0, side, side * layers).data.buffer);
    }
    gl.texImage3D(gl.TEXTURE_2D_ARRAY, 0, gl.RGBA8, side, side, layers, 0, gl.RGBA, gl.UNSIGNED_BYTE, data); gl.generateMipmap(gl.TEXTURE_2D_ARRAY);
    gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    const sharp = gl.getExtension('EXT_texture_filter_anisotropic'); if (sharp) gl.texParameterf(gl.TEXTURE_2D_ARRAY, sharp.TEXTURE_MAX_ANISOTROPY_EXT, 4);
  });
  const buffer = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, buffer);
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, shadowMap, 0); gl.drawBuffers([gl.NONE]);
  gl.bindFramebuffer(gl.FRAMEBUFFER, null);

  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const unit = v => { const l = Math.hypot(...v); return v.map(k => k / l); };
  // Same fit as ShadowView.fit in Lighting.kt.
  const fit = sun => {
    const z = unit(sun), x = unit(cross(Math.abs(z[1]) > .9 ? [0, 0, 1] : [0, 1, 0], z)), axes = [x, cross(z, x), z], out = new Float32Array(16); out[15] = 1;
    axes.forEach((axis, row) => {
      let a = 1e9, b = -1e9;
      for (let c = 0; c < 8; c++) { const v = axis.reduce((s, k, i) => s + k * (c >> i & 1 ? high[i] : low[i]), 0); a = Math.min(a, v); b = Math.max(b, v); }
      const margin = row === 2 ? 40 : 1; a -= margin; b += margin;
      const scale = (row === 2 ? -2 : 2) / (b - a);
      for (let i = 0; i < 3; i++) out[i * 4 + row] = axis[i] * scale;
      out[12 + row] = -(a + b) / 2 * scale;
    });
    return out;
  };
  const SKY = new Float32Array(27); SKY.set([.28, .295, .32, .018, .052, .10]);
  const identity = new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
  let shadow = null, key = '';
  /** look: view, projection, width, height, sun, sunLight, sky, opacity, split, min, reveal, focus, lod, ground, people */
  return function draw(look) {
    // A photo from a dark hall into a bright court has two lights: what lies farther away than photoLight.beyond metres is drawn first, with the light of photoLight.far.
    if (look.photoLight?.far) {
      const { far, beyond, ...near } = look.photoLight, P = look.projection, first = P[14] / (P[10] - 1), last = P[14] / (P[10] + 1);
      const range = (n, f) => { const Q = Float32Array.from(P); Q[10] = -(f + n) / (f - n); Q[14] = -2 * f * n / (f - n); return Q; };
      draw({ ...look, photoLight: far, projection: range(beyond, last) });
      draw({ ...look, photoLight: near, projection: range(first, beyond), over: true });
      return;
    }
    const L = { opacity: 1, split: 1e9, min: .2, reveal: 1000, focus: [0, 0, 0, 0], lod: 0, ground: true, sunLight: [2.95, 2.85, 2.62], sky: SKY, light: [1, 1, 1], ...look };
    // photoLight: how strong and what colour the sun and the sky were in this photo, measured on the standing stones (simulation_match.py).
    if (L.photoLight) { L.sunLight = L.sunLight.map((v, i) => v * L.photoLight.sun[i]); L.sky = Float32Array.from(L.sky, (v, i) => v * L.photoLight.sky[i % 3]); }
    const sun = unit(L.sun), level = levels[Math.min(L.lod, levels.length - 1)];
    if (!image && key !== (key = [sun, L.min, L.lod].join())) {
      shadow = fit(sun);
      gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, null);
      gl.bindFramebuffer(gl.FRAMEBUFFER, buffer); gl.viewport(0, 0, SHADOW, SHADOW); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.depthFunc(gl.LEQUAL); gl.disable(gl.BLEND);
      gl.clear(gl.DEPTH_BUFFER_BIT); gl.useProgram(shade.p); gl.uniformMatrix4fv(shade.at('uShadowMatrix'), false, shadow); gl.uniform1f(shade.at('uMinEvidence'), Math.max(L.min, .2));
      gl.bindVertexArray(level.vao); gl.drawElements(gl.TRIANGLES, level.count, gl.UNSIGNED_INT, 0);
      gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.bindTexture(gl.TEXTURE_2D, shadowMap);
    }
    gl.viewport(0, 0, L.width, L.height); gl.depthMask(true); gl.clearColor(0, 0, 0, 0); gl.clear((L.over ? 0 : gl.COLOR_BUFFER_BIT) | gl.DEPTH_BUFFER_BIT);
    if (L.opacity <= .01 || L.split <= 0) return;
    const u = main.at; gl.useProgram(main.p);
    gl.uniformMatrix4fv(u('uModelView'), false, L.view); gl.uniformMatrix4fv(u('uProjection'), false, L.projection); gl.uniformMatrix4fv(u('uModel'), false, identity);
    gl.uniformMatrix4fv(u('uShadowMatrix'), false, shadow || identity);
    gl.uniformMatrix3fv(u('uTurn'), false, [1, 0, 0, 0, 1, 0, 0, 0, 1]); gl.uniform4fv(u('uMasonry'), masonry);
    ['uTexture', 'uDepth', 'uGrain', 'uShadow', 'uColors', 'uSurfaces'].forEach((name, i) => gl.uniform1i(u(name), i));
    gl.uniform1f(u('uTextured'), image ? 1 : 0); gl.uniform1f(u('uMinEvidence'), L.min); gl.uniform1f(u('uOpacity'), L.opacity); gl.uniform1f(u('uSplit'), L.split);
    gl.uniform1f(u('uReveal'), L.reveal); gl.uniform4fv(u('uFocus'), L.focus); gl.uniform3fv(u('uFocusDepth'), L.focusDepth ?? [-1000, 1000, 0]); gl.uniform4fv(u('uFocusPlace'), L.focusPlace ?? [0, 0, 1, 0]); gl.uniform3fv(u('uSun'), sun); gl.uniform3fv(u('uSunLight'), L.sunLight);
    gl.uniform3fv(u('uSky'), L.sky); gl.uniform3fv(u('uLight'), L.light); gl.uniform1f(u('uShadows'), image ? 0 : 1); gl.uniform2f(u('uViewport'), L.width, L.height);
    gl.uniform1f(u('uUseDepth'), L.people ? 1 : 0); gl.uniform2f(u('uDepthOrigin'), 0, 0); gl.uniform2f(u('uDepthX'), 1, 0); gl.uniform2f(u('uDepthY'), 0, 1);
    if (L.people) depth(L.people);
    gl.bindVertexArray(level.vao); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL);
    gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    // Triangles are sorted: measured, inferred, hypothetical, platform, ground. Each pass draws only what it needs.
    const R = level.ranges, end = !R ? 0 : L.min > .7 ? R[0] : L.min > .35 ? R[1] : L.min > .1 ? R[2] : R[4];
    const parts = kind => !R ? [[0, level.count]] : kind > 1.5 ? [[R[3], R[4]]] : kind > .5 && end < R[3] ? [[0, end], [R[2], R[3]]] : [[0, end]];
    const pass = kind => { gl.uniform1f(u('uPass'), kind); for (const [a, b] of parts(kind)) if (b > a) gl.drawElements(gl.TRIANGLES, b - a, gl.UNSIGNED_INT, a * 4); };
    const hidden = kind => { gl.disable(gl.BLEND); gl.colorMask(false, false, false, false); pass(kind); gl.colorMask(true, true, true, true); gl.enable(gl.BLEND); };
    if (L.ground && !image && L.reveal > 90) { hidden(3); gl.depthMask(false); pass(2); gl.depthMask(true); gl.clear(gl.DEPTH_BUFFER_BIT); }
    hidden(1);
    pass(0); gl.disable(gl.BLEND); gl.bindVertexArray(null);
  };
}
/** Column-major view matrix for a camera in the monument frame: x, y, z, yaw, pitch, roll. */
function viewFrom([x, y, z, yaw, pitch, roll]) {
  const mul = (a, b) => { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) o[c * 4 + r] += a[k * 4 + r] * b[c * 4 + k]; return o; };
  const C = Math.cos, S = Math.sin;
  const R = mul(mul([C(yaw), 0, -S(yaw), 0, 0, 1, 0, 0, S(yaw), 0, C(yaw), 0, 0, 0, 0, 1], [1, 0, 0, 0, 0, C(pitch), S(pitch), 0, 0, -S(pitch), C(pitch), 0, 0, 0, 0, 1]), [C(roll), S(roll), 0, 0, -S(roll), C(roll), 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
  const V = new Float32Array(16);
  for (let i = 0; i < 3; i++) { for (let k = 0; k < 3; k++) V[k * 4 + i] = R[i * 4 + k]; V[12 + i] = -(R[i * 4] * x + R[i * 4 + 1] * y + R[i * 4 + 2] * z); }
  V[15] = 1; return V;
}
