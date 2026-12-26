#version 300 es
layout(location = 0) in vec3 aPosition;
layout(location = 2) in vec4 aColor;
uniform mat4 uShadowMatrix;
out float vEvidence;
void main() { gl_Position = uShadowMatrix * vec4(aPosition, 1.0); vEvidence = aColor.a; }
