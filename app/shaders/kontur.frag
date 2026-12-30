// Tuschekontur: Sprünge in Tiefe und Oberflächenrichtung werden zu Federstrichen.
uniform sampler2D input_color;
uniform highp sampler2D tiefe;

uniform KonturInfo {
  vec2 schritt;   // Strichbreite in Bildkoordinaten
  float staerke;
  float fern;     // ab hier werden Striche blasser
}
info;

in vec2 v_uv;
out vec4 frag_color;

vec3 Richtung(vec2 e) {
  e = e * 2.0 - 1.0;
  vec3 n = vec3(e, 1.0 - abs(e.x) - abs(e.y));
  if (n.z < 0.0) n.xy = (1.0 - abs(n.yx)) * vec2(n.x >= 0.0 ? 1.0 : -1.0, n.y >= 0.0 ? 1.0 : -1.0);
  return -normalize(n);
}

void main() {
  vec4 bild = texture(input_color, v_uv);
  highp vec4 m = textureLod(tiefe, v_uv, 0.0);
  vec2 x = vec2(info.schritt.x, 0.0), y = vec2(0.0, info.schritt.y);
  highp vec4 l = textureLod(tiefe, v_uv - x, 0.0), r = textureLod(tiefe, v_uv + x, 0.0), o = textureLod(tiefe, v_uv - y, 0.0), u = textureLod(tiefe, v_uv + y, 0.0);
  // Der Kehrwert der Tiefe ist auf Ebenen linear, dadurch bleiben schräge Flächen frei von Strichen
  highp float kante = (abs(1.0 / l.r + 1.0 / r.r - 2.0 / m.r) + abs(1.0 / o.r + 1.0 / u.r - 2.0 / m.r)) * m.r;
  vec3 n = Richtung(m.gb);
  float knick = 4.0 - dot(n, Richtung(l.gb)) - dot(n, Richtung(r.gb)) - dot(n, Richtung(o.gb)) - dot(n, Richtung(u.gb));
  float strich = max(smoothstep(0.010, 0.035, kante), 0.6 * smoothstep(1.0, 2.2, knick));
  strich *= info.staerke * mix(1.0, 0.30, smoothstep(info.fern * 0.3, info.fern, m.r));
  frag_color = vec4(mix(bild.rgb, vec3(0.105, 0.065, 0.10) * bild.a, clamp(strich, 0.0, 1.0)), bild.a);
}
