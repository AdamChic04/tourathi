#version 300 es
precision highp float;
precision highp sampler3D;
precision highp sampler2DShadow;
precision mediump sampler2DArray;
in vec3 vNormal;
in vec3 vEye;
in vec3 vLocal;
in vec3 vShadow;
in vec4 vColor;                 // sRGB colour, and the evidence level in alpha
in vec2 vUv;                    // photo texture position, or (share of the sky that is seen, roughness)
in vec3 vPlain;                 // the surface's own direction in the monument frame
in float vToday;                // share of the sky that is seen without the rebuilt parts
in float vBounce;               // light from other surfaces, compared with open ground in daylight
flat in int vSurface;           // material number, plus 16 times the kind of masonry
in float vDistance;
uniform sampler2D uTexture;
uniform sampler2D uDepth;       // ARCore depth: millimetres, low byte in R, high byte in G
uniform sampler3D uGrain;       // repeating noise, for stone and plaster
uniform sampler2DShadow uShadow;
uniform sampler2DArray uColors;     // how each material differs from its own mean colour
uniform sampler2DArray uSurfaces;   // its slopes and roughness
uniform vec4 uMasonry[7];
uniform float uTextured;
uniform float uMinEvidence;     // hides parts with weaker evidence than this
uniform float uPass;            // 0 building, 1 depth only, 2 shadow on the real ground, 3 ground depth only
uniform float uOpacity;
uniform float uSplit;           // before/after line in pixels; the past is drawn left of it
uniform float uReveal;          // height in metres up to which the building has been raised
uniform vec4 uFocus;            // part the visitor tapped: lowest and highest level, side limits
uniform vec3 uFocusDepth;       // its limits towards the visitor; -1 or 1 when it is only on the left or right
uniform vec4 uFocusPlace;       // where those limits are measured from, and cosine and sine of their turn
uniform vec3 uSun;              // direction to the sun, world space
uniform vec3 uSunLight;         // linear light from the sun
uniform vec3 uSky[9];           // spherical harmonics, already multiplied by their constants
uniform vec3 uLight;            // tint for photo-textured models
uniform float uShadows;
uniform mat3 uTurn;             // the building's turn in the world
uniform vec2 uViewport;
uniform float uUseDepth;
uniform vec2 uDepthOrigin;
uniform vec2 uDepthX;
uniform vec2 uDepthY;
out vec4 color;

float metresAt(ivec2 cell, ivec2 size) {
  vec2 rg = texelFetch(uDepth, clamp(cell, ivec2(0), size - 1), 0).rg;
  return (rg.r * 255.0 + rg.g * 65280.0) * 0.001;
}

float behind(float metres) {
  if (metres < 0.2) return 0.0;
  float trusted = 1.0 - smoothstep(6.0, 8.0, metres);
  return trusted * smoothstep(0.02, 0.10, (vDistance - metres) / vDistance);
}

// Phone depth is dependable only near the visitor, so it hides the monument behind people a few
// metres away and is ignored farther out, where its error would cut holes in the building.
// The verdict is blended between neighbouring depth pixels, never the depths themselves.
float visibility() {
  vec2 p = gl_FragCoord.xy / uViewport;
  ivec2 size = textureSize(uDepth, 0);
  vec2 at = (uDepthOrigin + p.x * uDepthX + p.y * uDepthY) * vec2(size) - 0.5;
  ivec2 c = ivec2(floor(at));
  vec2 f = fract(at);
  float top = mix(behind(metresAt(c, size)), behind(metresAt(c + ivec2(1, 0), size)), f.x);
  float low = mix(behind(metresAt(c + ivec2(0, 1), size)), behind(metresAt(c + ivec2(1, 1), size)), f.x);
  return 1.0 - mix(top, low, f.y);
}

float sunlit(float facing) {
  if (uShadows < 0.5 || any(lessThan(vShadow, vec3(0.0))) || any(greaterThan(vShadow, vec3(1.0)))) return 1.0;
  float bias = mix(0.0012, 0.0004, clamp(facing, 0.0, 1.0));
  vec2 t = 1.1 / vec2(textureSize(uShadow, 0));
  float s = texture(uShadow, vec3(vShadow.xy, vShadow.z - bias)) * 2.0;
  s += texture(uShadow, vec3(vShadow.xy + vec2(-t.x, -t.y), vShadow.z - bias));
  s += texture(uShadow, vec3(vShadow.xy + vec2(t.x, -t.y), vShadow.z - bias));
  s += texture(uShadow, vec3(vShadow.xy + vec2(-t.x, t.y), vShadow.z - bias));
  s += texture(uShadow, vec3(vShadow.xy + vec2(t.x, t.y), vShadow.z - bias));
  return s / 6.0;
}

vec3 sky(vec3 n) {
  return max(uSky[0] + uSky[1] * n.y + uSky[2] * n.z + uSky[3] * n.x + uSky[4] * (n.y * n.x)
    + uSky[5] * (n.y * n.z) + uSky[6] * (3.0 * n.z * n.z - 1.0) + uSky[7] * (n.z * n.x)
    + uSky[8] * (n.x * n.x - n.y * n.y), 0.0);
}

// Plain filtering has creases between the noise cells, which show up as blocks close by.
// The grid is turned out of line with the walls, or its cells look like small square tiles.
const mat3 TURN = mat3(0.36, 0.48, -0.80, -0.80, 0.60, 0.00, 0.48, 0.64, 0.60);
float noise(vec3 p) {
  vec3 cell = TURN * p * 32.0 - 0.5, f = fract(cell);
  return texture(uGrain, (floor(cell) + f * f * (3.0 - 2.0 * f) + 0.5) / 32.0).r - 0.5;
}

// Metres covered by one repeat of each surface, in the order of tools/ar/materials/make_textures.py.
const float SIZE[10] = float[10](1.5, 2.0, 1.5, 2.2, 2.4, 1.1, 1.6, 0.72, 2.1, 3.0);

vec3 hash(vec2 p) {
  vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
  q += dot(q, q.yxz + 33.33);
  return fract((q.xxy + q.yzz) * q.zyx);
}

/** Colour of the surface. Also bends the normal and changes the roughness. */
vec3 surface(inout vec3 n, inout float roughness) {
  vec3 base = pow(vColor.rgb, vec3(2.2));
  int layer = min(vSurface & 15, 9), kind = vSurface >> 4;
  vec3 g = normalize(vPlain), w = abs(g), dx = dFdx(vLocal), dy = dFdy(vLocal);
  // The two directions on the wall. A wall takes one picture; rounded parts blend two.
  bool level = w.y > max(w.x, w.z), side = w.x > w.z;
  vec3 U = level || !side ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 0.0, -1.0), V = level ? vec3(0.0, 0.0, -1.0) : vec3(0.0, 1.0, 0.0);
  vec2 p = vec2(dot(vLocal, U), dot(vLocal, V)), px = vec2(dot(dx, U), dot(dx, V)), py = vec2(dot(dy, U), dot(dy, V));
  float pixel = max(length(dx), length(dy));

  vec2 shift = vec2(0.0);
  float joint = 0.0, tone = 0.0;
  if (kind > 0) {                 // rows of stone blocks
    vec4 m = uMasonry[kind - 1];  // height of a row, mean length of a block, level of the first joint, strength of the joints
    float rough = smoothstep(0.4, 1.0, m.w);                             // 0 finely cut stone, 1 rough field stone
    // Rows of rough stone differ in height: each joint between two rows is moved a little.
    float high = (p.y - m.z) / m.x, row = floor(high), move = 0.40 * rough, salt = float(kind) * 3.0 + 1.0;
    high -= row;
    float foot = move * (hash(vec2(row, salt)).x - 0.5), top = move * (hash(vec2(row + 1.0, salt)).x - 0.5);
    if (high < foot) { row -= 1.0; high += 1.0; top = foot; foot = move * (hash(vec2(row, salt)).x - 0.5); }
    else if (high > 1.0 + top) { row += 1.0; high -= 1.0; foot = top; top = move * (hash(vec2(row + 1.0, salt)).x - 0.5); }
    float up = (high - foot) * m.x, tall = (1.0 + top - foot) * m.x;
    vec3 r = hash(vec2(row, float(kind) * 7.0 + (side ? 3.0 : 0.0)));
    float along = p.x / m.y + 0.5 * mod(row, 2.0) + 0.3 * r.x, block = floor(along), at = along - block;
    // Neighbouring blocks share a joint that is moved a little, so the lengths differ.
    float a = 0.32 * (hash(vec2(block, row)).y - 0.5), b = 0.32 * (hash(vec2(block + 1.0, row)).y - 0.5);
    if (at < a) { block -= 1.0; b = a; a = 0.32 * (hash(vec2(block, row)).y - 0.5); at += 1.0; b += 1.0; }
    else if (at > 1.0 + b) { block += 1.0; a = b; b = 0.32 * (hash(vec2(block + 1.0, row)).y - 0.5); at -= 1.0; b += 1.0; }
    else b += 1.0;
    vec3 stone = hash(vec2(block + 17.0 * float(kind), row + 5.0));
    vec2 gap = vec2(min(at - a, b - at) * m.y, min(up, tall - up));     // metres to the nearest joints
    float wide = 0.005 + 0.003 * m.w + 0.006 * rough, soft = max(pixel * 0.75, 0.004);
    vec2 line = (1.0 - smoothstep(vec2(wide - soft), vec2(wide + soft), gap)) * min(1.0, 2.0 * wide / soft);
    joint = max(line.x, line.y) * (0.55 + 0.45 * m.w);
    // Hollow edges of rough blocks lie in shade over a few centimetres; seen from afar this is what makes the rows visible.
    vec2 hollow = 1.0 - smoothstep(vec2(0.0), vec2(0.05 + 0.03 * rough + pixel), gap);
    float shade = max(hollow.x, hollow.y) * (0.08 + 0.17 * rough) / (1.0 + 6.0 * pixel);
    // Worn edges catch the light differently.
    vec2 worn = (1.0 - smoothstep(vec2(0.0), vec2(0.035), gap)) * m.w * (1.0 - smoothstep(0.004, 0.02, pixel));
    n = normalize(n + 0.30 * (U * worn.x * (at - a < b - at ? -1.0 : 1.0) + V * worn.y * (up < 0.5 * tall ? -1.0 : 1.0)));
    tone = stone.x - 0.5;
    shift = stone.yz * 7.0;
    base *= (1.0 + tone * (0.19 + 0.41 * rough)) * (1.0 - shade);
    base *= mix(vec3(1.0), vec3(1.04, 1.0, 0.93), (stone.z - 0.5) * 1.4);
  }

  float size = SIZE[layer];
  vec2 t = p / size + shift, tx = px / size, ty = py / size;
  vec3 tint = textureGrad(uColors, vec3(t, float(layer)), tx, ty).rgb;
  vec3 relief = textureGrad(uSurfaces, vec3(t, float(layer)), tx, ty).rgb;
  float other = level ? 0.0 : min(w.x, w.z), most = level ? 1.0 : max(w.x, w.z);
  float mixing = smoothstep(0.55, 1.0, other / most) * 0.5;
  if (mixing > 0.01) {            // the picture from the other side, near the corner of a rounded part
    vec3 Q = side ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 0.0, -1.0);
    vec3 at = vec3(vec2(dot(vLocal, Q), p.y) / size + shift, float(layer));
    tint = mix(tint, textureGrad(uColors, at, vec2(dot(dx, Q), px.y) / size, vec2(dot(dy, Q), py.y) / size).rgb, mixing);
  }
  tint *= 1.992;
  bool calm = layer == 4 || layer == 9;       // plaster: no clouds that look like dirt
  if (calm) tint = mix(vec3(1.0), tint, 0.45);
  // Slow changes over several metres, so that the repeats do not show.
  float broad = noise(vLocal * vec3(0.060, 0.045, 0.060));
  base *= tint * (1.0 + (calm ? 0.06 : 0.16) * broad) * (1.0 - 0.46 * joint);
  if (layer < 3 && !level) {      // rain has washed dark, soft streaks down old stone, across the joints and more in some places than in others
    float wet = smoothstep(-0.02, 0.20, noise(vLocal.zyx * vec3(0.105, 0.014, 0.105) + 0.37)) * smoothstep(-0.12, 0.14, broad);
    base *= vec3(1.045) - wet * vec3(0.19, 0.185, 0.165);          // on average as bright as before
  }
  roughness = clamp(roughness * (0.75 + 0.5 * relief.b) + 0.2 * joint, 0.25, 1.0);
  vec2 lean = (relief.rg * 2.0 - 1.0) * 0.9;
  n = normalize(n + (U * lean.x + V * lean.y) * (1.0 - mixing));
  return base;
}

void main() {
  if (gl_FragCoord.x > uSplit) discard;
  bool ground = vColor.a < 0.2;
  float shown = uOpacity * (uUseDepth > 0.5 ? visibility() : 1.0);

  if (uPass > 1.5) {            // the reconstruction's shadow on the real steps and courtyard
    if (!ground || uTextured > 0.5) discard;
    if (uPass > 2.5) { color = vec4(0.0); return; }
    vec3 n = normalize(vNormal);
    if (n.y < 0.5) discard;     // risers and walls of the real steps shade themselves
    float facing = dot(n, uSun);
    float edge = 1.0 - smoothstep(15.0, 24.0, max(abs(vLocal.x), abs(vLocal.z)));
    float sunShare = dot(uSunLight, vec3(0.33)) * max(uSun.y, 0.0);
    sunShare /= sunShare + 3.1416 * dot(sky(vec3(0.0, 1.0, 0.0)), vec3(0.33)) + 1e-4;
    // How much linear light is left, turned into how much darker the camera picture should look.
    float left = (1.0 - (1.0 - sunlit(facing)) * step(0.02, facing) * sunShare * 0.95) * mix(1.0, vUv.x, 0.5);
    float dark = 1.0 - pow(max(left, 0.0), 1.0 / 2.2);
    color = vec4(0.03, 0.03, 0.05, clamp(dark * edge, 0.0, 0.7) * shown);
    return;
  }

  bool platform = uPass > 0.5 && vColor.a > 0.1 && ground;
  if (uTextured < 0.5 && vColor.a < uMinEvidence && !platform) discard;
  if (!ground && vLocal.y > uReveal) discard;
  if (shown < 0.01) discard;
  if (uPass > 0.5) { color = vec4(0.0); return; }     // depth only: nothing to work out
  // The parts that may be drawn are chosen by their place in the list of triangles, see 'ranges' in the model.
  vec3 lit;
  if (uTextured > 0.5) {
    lit = texture(uTexture, vUv).rgb * uLight;   // painted on a photograph, so it already has shading
  } else {
    vec3 n;
    // Without the rebuilt parts, above all the roof, the same stones stand under the open sky.
    float open = smoothstep(0.4, 0.88, uMinEvidence);
    float ao = mix(vUv.x, vToday, open), bounce = mix(vBounce, 0.03 + 0.5 * vToday * (1.0 - vToday), open), roughness = clamp(vUv.y, 0.1, 1.0);
    // The relief is found in the monument frame and turned with the building.
    vec3 local = normalize(gl_FrontFacing ? vPlain : -vPlain), bent = local;
    vec3 base = surface(bent, roughness);
    n = normalize(uTurn * bent);
    float facing = dot(n, uSun);
    float sun = facing > 0.0 ? facing * sunlit(facing) : 0.0;
    // Lambert plus a GGX highlight with the reflectance of stone (4%).
    vec3 v = normalize(vEye), h = normalize(v + uSun);
    float nh = max(dot(n, h), 0.0), nv = max(dot(n, v), 1e-3), a2 = roughness * roughness * roughness * roughness;
    float d = a2 / (3.1416 * ((nh * nh * (a2 - 1.0) + 1.0) * (nh * nh * (a2 - 1.0) + 1.0)));
    float k = (roughness + 1.0) * (roughness + 1.0) / 8.0;
    float g = 0.25 / ((nv * (1.0 - k) + k) * (max(facing, 0.0) * (1.0 - k) + k));
    float fresnel = 0.04 + 0.96 * pow(1.0 - max(dot(h, v), 0.0), 5.0);
    // Light that walls, floors and the ground send back into the shade, worked out beforehand for each corner.
    vec3 day = uSunLight * max(uSun.y, 0.15) / 3.1416 + sky(vec3(0.0, 1.0, 0.0));
    vec3 shade = sky(n) * ao + day * bounce * (1.0 + 0.22 * n.y + 0.16 * n.x + 0.10 * n.z) * vec3(1.06, 1.0, 0.90), direct = uSunLight * sun / 3.1416;
    // The eye, like a camera, gets used to a dim room. Only for the complete building: a ruin has no rooms.
    float bright = dot(shade + direct, vec3(0.33)) / dot(day, vec3(0.33));
    shade *= 1.0 + 0.75 * (1.0 - open) * (1.0 - smoothstep(0.10, 0.42, bright));
    vec3 linear = base * (direct + shade) + uSunLight * sun * d * g * fresnel;
    linear = linear / (1.0 + max(linear - 0.75, 0.0));   // roll off highlights as a camera does
    lit = pow(max(linear, 0.0), vec3(1.0 / 2.2));
  }
  if (uFocus.y > uFocus.x) {
    vec2 d = vLocal.xz - uFocusPlace.xy;
    float u = d.x * uFocusPlace.z + d.y * uFocusPlace.w, v = d.y * uFocusPlace.z - d.x * uFocusPlace.w;
    bool inside = vLocal.y >= uFocus.x && vLocal.y <= uFocus.y && abs(u) >= uFocus.z && abs(u) <= uFocus.w
      && v >= uFocusDepth.x && v <= uFocusDepth.y && u * uFocusDepth.z >= 0.;
    lit = inside ? mix(lit, vec3(1.0, 0.86, 0.55), 0.28) : lit * 0.80;
  }
  // A soft glowing edge while the building rises.
  if (uReveal < 90.0) lit = mix(lit, vec3(1.0, 0.86, 0.55), 0.7 * (1.0 - smoothstep(0.0, 0.5, uReveal - vLocal.y)));
  color = vec4(lit, shown);
}
