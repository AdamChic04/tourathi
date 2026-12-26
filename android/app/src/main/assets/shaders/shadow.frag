#version 300 es
precision mediump float;
in float vEvidence;
uniform float uMinEvidence;
void main() { if (vEvidence < max(uMinEvidence, 0.2)) discard; }
