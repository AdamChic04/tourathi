#version 300 es
layout(location = 0) in vec3 aPosition;
layout(location = 1) in vec3 aNormal;
layout(location = 2) in vec4 aColor;
layout(location = 3) in vec2 aUv;
layout(location = 4) in vec2 aSurface;    // light from other surfaces; material number and kind of masonry
layout(location = 5) in float aToday;     // share of the sky that is seen today, among the standing stones only
uniform mat4 uModelView;
uniform mat4 uProjection;
uniform mat4 uModel;
uniform mat4 uShadowMatrix;     // monument frame to shadow map
out vec3 vNormal;               // world space
out vec3 vEye;                  // world-aligned direction from the surface to the phone
out vec3 vLocal;                // metres in the monument frame
out vec3 vShadow;
out vec4 vColor;
out vec2 vUv;
out float vBounce;
out float vToday;
out vec3 vPlain;
flat out int vSurface;
out float vDistance;
void main() {
  vec4 eye = uModelView * vec4(aPosition, 1.0);
  gl_Position = uProjection * eye;
  vNormal = mat3(uModel) * aNormal;
  // Undo the view rotation: uModelView = view * uModel, and both are rigid.
  vEye = mat3(uModel) * (transpose(mat3(uModelView)) * -eye.xyz);
  vLocal = aPosition;
  vShadow = (uShadowMatrix * vec4(aPosition + aNormal * 0.05, 1.0)).xyz * 0.5 + 0.5;
  vColor = aColor;
  vUv = aUv;
  vPlain = aNormal;
  vBounce = aSurface.x * aSurface.x;
  vToday = aToday;
  vSurface = int(aSurface.y * 255.0 + 0.5);
  vDistance = -eye.z;
}
