// Zeichnet Szenen aus Abstandsfunktionen als Tusche-und-Aquarell-Bild und wandelt Farbflächen in Vektorpfade um.
// Wird von modell.py übersetzt und geladen. Alle Strukturen bestehen aus 4-Byte-Feldern, siehe die dtypes dort.
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <omp.h>

typedef struct { float x, y, z; } V;
static inline V v(float x, float y, float z) { return (V){x, y, z}; }
static inline V add(V a, V b) { return v(a.x + b.x, a.y + b.y, a.z + b.z); }
static inline V sub(V a, V b) { return v(a.x - b.x, a.y - b.y, a.z - b.z); }
static inline V mul(V a, float s) { return v(a.x * s, a.y * s, a.z * s); }
static inline V mulv(V a, V b) { return v(a.x * b.x, a.y * b.y, a.z * b.z); }
static inline float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline float len(V a) { return sqrtf(dot(a, a)); }
static inline V norm(V a) { float l = len(a); return l > 1e-12f ? mul(a, 1 / l) : v(0, 1, 0); }
static inline V kreuz(V a, V b) { return v(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
static inline V mischv(V a, V b, float t) { return add(mul(a, 1 - t), mul(b, t)); }
static inline float misch(float a, float b, float t) { return a + (b - a) * t; }
static inline float klemm(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
static inline float stufe(float a, float b, float x) { x = klemm((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }
static inline float mini(float a, float b) { return a < b ? a : b; }
static inline float maxi(float a, float b) { return a > b ? a : b; }
static inline float hyp(float a, float b) { return sqrtf(a * a + b * b); }

typedef struct {
  int typ, op, mat, polya, polyn, dtyp, gruppe, frei;
  float k, skal, inv[12], p[12], d[4], bs[4];
} Prim;
typedef struct { int a, n, art, frei; float bs[4]; } Gruppe;              // art: Bits, siehe unten
typedef struct { float c1[3], c2[3], c3[3]; int muster; float s, par, glanz, leucht, tusche, schraff; } Mat;
typedef struct {
  int B, H, hintergrund, nlicht, seed, spiegel;
  float ort[3], ziel[3], fov, ortho, schub[2];
  float sonne[3], sonnenfarbe[3], schattenfarbe[3];
  float nebelfarbe[3], nebel, nebelstart;
  float oben[3], mitte[3], unten[3], wolken, wolkenfarbe[3];
  float gestirn[4], gestirnfarbe[3], sterne;
  float licht[6][7];
  float tuschefarbe[3], strich, schraffur, fern, hoehe;
} Blick;

enum { KEIN_SCHATTEN = 1, WASSER = 2, FAENGER = 4, OHNE_TUSCHE = 8, SCHAUM_AUS = 16 };

static Prim *P; static int nP;
static Gruppe *G; static int nG;
static Mat *M;
static float *Q;
static Blick S;

// ---------------------------------------------------------------- Rauschen
static inline float zuf(int x, int y, int z) {
  unsigned h = (unsigned)x * 374761393u + (unsigned)y * 668265263u + (unsigned)z * 2147483647u + 1274126177u;
  h = (h ^ (h >> 13)) * 1274126177u; h ^= h >> 16;
  return (h & 0xffffff) / 16777216.0f;
}
static float rausch(float x, float y, float z) {
  float fx = floorf(x), fy = floorf(y), fz = floorf(z); int X = fx, Y = fy, Z = fz;
  x -= fx; y -= fy; z -= fz;
  x = x * x * (3 - 2 * x); y = y * y * (3 - 2 * y); z = z * z * (3 - 2 * z);
#define E(a, b, c) zuf(X + a, Y + b, Z + c)
  return misch(misch(misch(E(0,0,0), E(1,0,0), x), misch(E(0,1,0), E(1,1,0), x), y),
               misch(misch(E(0,0,1), E(1,0,1), x), misch(E(0,1,1), E(1,1,1), x), y), z);
#undef E
}
static float fbm(float x, float y, float z, int n) {
  float s = 0, a = .5f, sum = 0;
  for (int i = 0; i < n; i++) { s += a * rausch(x, y, z); sum += a; a *= .5f; x = x * 2.03f + 7.1f; y = y * 2.01f + 3.3f; z = z * 2.02f + 5.7f; }
  return s / sum;
}

// ---------------------------------------------------------------- Formen
static float poly2(const float *q, int n, float x, float y) {
  float d = 1e9f; int innen = 0;
  for (int i = 0, j = n - 1; i < n; j = i++) {
    float ex = q[2*j] - q[2*i], ey = q[2*j+1] - q[2*i+1], wx = x - q[2*i], wy = y - q[2*i+1];
    float t = klemm((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-12f), 0, 1);
    float bx = wx - ex * t, by = wy - ey * t; d = mini(d, bx * bx + by * by);
    if ((q[2*i+1] > y) != (q[2*j+1] > y) && x < ex * (y - q[2*i+1]) / (ey) + q[2*i]) innen ^= 1;
  }
  d = sqrtf(d); return innen ? -d : d;
}
static float bezier(V pos, V A, V B, V C, float *tt) {
  V a = sub(B, A), b = add(sub(A, mul(B, 2)), C), c = mul(a, 2), d = sub(A, pos);
  float kk = 1 / dot(b, b), kx = kk * dot(a, b), ky = kk * (2 * dot(a, a) + dot(d, b)) / 3, kz = kk * dot(d, a);
  float p = ky - kx * kx, q = kx * (2 * kx * kx - 3 * ky) + kz, h = q * q + 4 * p * p * p;
#define PKT(t) add(d, mul(add(c, mul(b, t)), t))
  if (h >= 0) {
    h = sqrtf(h); float x = (h - q) / 2, y = (-h - q) / 2;
    float t = klemm(cbrtf(x) + cbrtf(y) - kx, 0, 1); *tt = t; return len(PKT(t));
  }
  float z = sqrtf(-p), w = acosf(klemm(q / (p * z * 2), -1, 1)) / 3, m = cosf(w), n = sinf(w) * 1.7320508f;
  float t1 = klemm((m + m) * z - kx, 0, 1), t2 = klemm((-n - m) * z - kx, 0, 1);
  float d1 = len(PKT(t1)), d2 = len(PKT(t2));
  if (d1 < d2) { *tt = t1; return d1; } *tt = t2; return d2;
}
static float wellen(float x, float z, float a, float f, float ph) {
  float h = sinf(x * f * .9f + z * f * .5f + ph + 1.7f * rausch(x * f * .3f, 0, z * f * .3f)) * .5f;
  h += sinf(-x * f * .7f + z * f * 1.3f - ph * 1.3f + 2.3f * rausch(x * f * .4f + 9, 1, z * f * .4f)) * .35f;
  h += (rausch(x * f * 1.1f + ph, 2, z * f * 1.4f) - .5f) * .8f;
  return a * h;
}

// lokale Koordinaten q; tp liefert einen Laufparameter für Muster (Bezier-t oder Winkel)
static float form(const Prim *r, V q, float *tp) {
  const float *p = r->p; float d = 1e9f; *tp = 0;
  switch (r->typ) {
    case 0: { V a = v(q.x / p[0], q.y / p[1], q.z / p[2]), b = v(a.x / p[0], a.y / p[1], a.z / p[2]); float k0 = len(a), k1 = len(b);
      d = k1 > 1e-9f ? k0 * (k0 - 1) / k1 : -mini(p[0], mini(p[1], p[2])); break; }
    case 1: { float x = fabsf(q.x) - p[0] + p[3], y = fabsf(q.y) - p[1] + p[3], z = fabsf(q.z) - p[2] + p[3];
      d = len(v(maxi(x, 0), maxi(y, 0), maxi(z, 0))) + mini(maxi(x, maxi(y, z)), 0) - p[3]; break; }
    case 2: { float h = p[2], b = (p[0] - p[1]) / h, a = sqrtf(maxi(1 - b * b, 1e-6f)), x = hyp(q.x, q.z), k = -b * x + a * q.y;
      d = k < 0 ? hyp(x, q.y) - p[0] : k > a * h ? hyp(x, q.y - h) - p[1] : a * x + b * q.y - p[0]; *tp = q.y / h; break; }
    case 3: { float w = atan2f(q.z, q.x);
      if (fabsf(w) > p[2]) { float g = w > 0 ? p[2] : -p[2]; d = len(sub(q, v(p[0] * cosf(g), 0, p[0] * sinf(g)))) - p[1]; }
      else d = hyp(hyp(q.x, q.z) - p[0], q.y) - p[1]; *tp = w; break; }
    case 4: { float r1 = p[0] - p[3], r2 = p[1] - p[3], h = p[2] - p[3], x = hyp(q.x, q.z), y = q.y, kx = r2 - r1, ky = 2 * h;
      float ax = x - mini(x, y < 0 ? r1 : r2), ay = fabsf(y) - h, t = klemm(((r2 - x) * kx + (h - y) * ky) / (kx * kx + ky * ky), 0, 1);
      float bx = x - r2 + kx * t, by = y - h + ky * t, s = (bx < 0 && ay < 0) ? -1 : 1;
      d = s * sqrtf(mini(ax * ax + ay * ay, bx * bx + by * by)) - p[3]; *tp = atan2f(q.z, q.x); break; }
    case 5: d = poly2(Q + 2 * r->polya, r->polyn, hyp(q.x, q.z), q.y) - p[0]; *tp = atan2f(q.z, q.x); break;
    case 6: { float a = poly2(Q + 2 * r->polya, r->polyn, q.x, q.y), z = q.z;
      if (p[2] != 0) z -= p[2] * stufe(0, 1, klemm(-a / p[3], 0, 1));
      float b = fabsf(z) - p[0]; d = mini(maxi(a, b), 0) + hyp(maxi(a, 0), maxi(b, 0)) - p[1]; if (p[2] != 0) d *= .7f; break; }
    case 7: { float t; if (p[11] != 1) { V s = v(q.x, q.y, q.z * p[11]); d = bezier(s, v(p[0],p[1],p[2]), v(p[3],p[4],p[5]), v(p[6],p[7],p[8]), &t); }
      else d = bezier(q, v(p[0],p[1],p[2]), v(p[3],p[4],p[5]), v(p[6],p[7],p[8]), &t);
      d -= misch(p[9], p[10], t); if (p[11] > 1) d /= p[11]; *tp = t; break; }
    case 8: { V A = v(p[0],p[1],p[2]), B = v(p[3],p[4],p[5]), C = v(p[6],p[7],p[8]); float t; float e = bezier(q, A, B, C, &t);
      V T = norm(add(mul(sub(B, A), 1 - t), mul(sub(C, B), t))), N = fabsf(T.y) > .97f ? v(0, 0, 1) : v(0, 1, 0), W = norm(kreuz(T, N)), U = kreuz(W, T);
      V o = sub(q, add(add(mul(A, (1-t)*(1-t)), mul(B, 2*t*(1-t))), mul(C, t*t)));
      float br = p[9] * powf(sinf(3.14159f * klemm(.06f + .94f * powf(t, p[11] > 0 ? .75f : .6f), 0, 1)), .7f);
      float w = dot(o, W), u = dot(o, U), l = dot(o, T);
      if (p[11] > 0) { float z = t * p[11] + fabsf(w) / p[9] * .9f; z -= floorf(z); br *= .55f + .45f * stufe(0, .55f, z) * (1 - stufe(.8f, 1, z)); }
      u += fabsf(w) * .35f;
      d = len(v(maxi(fabsf(w) - br, 0), maxi(fabsf(u) - p[10], 0), l)) * .6f; if (e < d) d = e; d -= .002f; *tp = t; break; }
    case 9: { V a = v(q.x / p[0], q.y / p[1], q.z / p[2]); float m = -9; int s = p[4];
      for (int i = 0; i < (int)p[3]; i++) {
        float z = zuf(i, s, 1) * 2 - 1, w = zuf(i, s, 2) * 6.2832f, u = sqrtf(1 - z * z);
        float e = a.x * u * cosf(w) + a.y * z + a.z * u * sinf(w) - (.72f + .28f * zuf(i, s, 3));
        float h = maxi(.07f - fabsf(e - m), 0) / .07f; m = maxi(e, m) + h * h * .0175f; }
      d = m * mini(p[0], mini(p[1], p[2])); break; }
    case 10: { float L = p[0], u = klemm(q.x / L, -1, 1), au = fabsf(u), yd = p[3] * u * u * (u > 0 ? 1.25f : 1), yk = -p[2] * (1 - au * au * au * .9f);
      float w = p[1] * (1 - powf(au, p[4])), t = klemm((q.y - yk) / (yd - yk + 1e-3f), 0, 1), hw = w * powf(t, .42f);
      float a = fabsf(q.z) - hw, b = q.y - yd, c = maxi(yk - q.y, fabsf(q.x) - L);
      d = maxi(maxi(a, b), c); d *= d > 0 ? .62f : .5f; *tp = q.y - yd; break; }
    case 11: { float h = 0;
      if (p[2] == 1) h = wellen(q.x, q.z, p[0], p[1], p[3]);
      else if (p[2] == 2) { float w = q.z * p[1] + q.x * p[1] * .3f + 2.5f * rausch(q.x * p[1] * .3f, 3, q.z * p[1] * .3f); h = p[0] * (1 - fabsf(sinf(w))); }
      else if (p[0] > 0) h = p[0] * (fbm(q.x * p[1], p[3], q.z * p[1], 4) * 2 - 1);
      d = (q.y - h) * (p[0] > 0 ? .75f : 1); break; }
    case 12: { float w = p[3], x = fabsf(q.x) - p[0], z = fabsf(q.z) - p[2], y = q.y, top = p[1];
      float c = (fabsf(q.x) > fabsf(q.z) * p[0] / p[2] ? q.z : q.x) / w; c -= floorf(c); if (c > .5f && p[4] > 0) top -= p[4];
      if (p[4] > 0 && x < -w * .5f && z < -w * .5f) top = p[1] - p[4];
      float a = maxi(x, z), b = maxi(y - top, -p[1] - y); d = mini(maxi(a, b), 0) + hyp(maxi(a, 0), maxi(b, 0)); d *= .8f; break; }
    case 13: { float n = p[3], w = atan2f(q.z, q.x), se = 6.2832f / n; w = fabsf(w - se * roundf(w / se)); float x = hyp(q.x, q.z) * cosf(w), h = q.y > 0 ? p[1] : p[2];
      float l = hyp(h, p[0]); d = (x * h + fabsf(q.y) * p[0] - h * p[0]) / l; if (p[4] > 0) d = maxi(d, q.y - p[4]); break; }   // Edelstein: Doppelpyramide, oben gekappt
  }
  float am = r->d[0];
  if (r->dtyp && d < am * 3 + .5f) {
    float f = r->d[1], ph = r->d[2], e = r->d[3];
    switch (r->dtyp) {
      case 1: { float w = atan2f(q.z, q.x); d += am * sinf(w * f + ph + e * sinf(q.y * 3 + w * 2)) * stufe(.02f, .2f, hyp(q.x, q.z)); break; }
      case 2: d += am * (fbm(q.x * f + ph, q.y * f, q.z * f, 4) * 2 - 1); break;
      case 3: { float w = atan2f(q.z, q.x), t = q.y * f + e * sinf(w + ph) + .5f * rausch(q.x * f * .7f, q.y * f * .7f, q.z * f * .7f); t -= floorf(t); d -= am * powf(sinf(3.14159f * t), .6f) - am * .5f; break; }
      case 4: d += am * (fbm(q.x * f + ph, q.y * f * e, q.z * f, 3) * 2 - 1); break;
      case 5: d += am * sinf(*tp * f + ph); break;
      case 6: d += am * sinf(q.y * f + ph) ; break;
      case 7: { float t = q.y * f + (q.x + q.z) * f * .15f + ph + 1.2f * fbm(q.x * f * .4f, q.y * f * .3f, q.z * f * .4f, 2); t -= floorf(t); d += am * (t < .8f ? t / .8f : (1 - t) / .2f); d += am * .7f * (fbm(q.x * f * 2, q.y * f * 1.3f, q.z * f * 2, 3) - .5f); break; }
      case 8: d += am * (1 - 2 * fabsf(fbm(q.x * f + ph, q.y * f, q.z * f, 3) * 2 - 1)); break;
    }
    d *= .72f;
  }
  return d;
}
static inline V lokal(const Prim *r, V p) {
  const float *m = r->inv;
  return v(m[0] * p.x + m[1] * p.y + m[2] * p.z + m[3], m[4] * p.x + m[5] * p.y + m[6] * p.z + m[7], m[8] * p.x + m[9] * p.y + m[10] * p.z + m[11]);
}

typedef struct { int g, a, n; } Aktiv;
typedef struct { Aktiv g[1024]; int ng; int p[16384]; int np; } Liste;

static float gruppe(const int *idx, int a, int n, V p, float best, int *pi) {
  float d = 1e9f; int w = -1;
  for (int i = 0; i < n; i++) {
    int j = idx ? idx[a + i] : a + i; const Prim *r = P + j;
    V c = v(p.x - r->bs[0], p.y - r->bs[1], p.z - r->bs[2]); float lb = r->bs[3] > 1e6f ? -1e9f : len(c) - r->bs[3];
    if (r->op == 0 || r->op == 1) { if (lb > d + r->k) continue; if (lb > best + r->k + .3f) { if (lb < d) d = lb; continue; } }
    else if (r->op == 2 && lb > r->k) continue;
    float t, e = form(r, lokal(r, p), &t) * r->skal;
    if (r->op == 0) { if (e < d) { d = e; w = j; } }
    else if (r->op == 1) { float k = r->k; if (e < d) w = j; float h = maxi(k - fabsf(d - e), 0) / k; d = mini(d, e) - h * h * k * .25f; }
    else if (r->op == 2) { float k = r->k + 1e-5f; if (-e > d) w = j; float h = maxi(k - fabsf(-e - d), 0) / k; d = maxi(d, -e) + h * h * k * .25f; }
    else { if (e > d) { d = e; } }
  }
  if (pi) *pi = w; return d;
}
static float szene(const Liste *L, V p, int *gi, int *pi) {
  float d = 1e9f; int g0 = -1, p0 = -1;
  for (int i = 0; i < L->ng; i++) {
    const Aktiv *a = L->g + i; const Gruppe *g = G + a->g;
    float lb = -1e9f; if (g->bs[3] < 1e6f) { V c = v(p.x - g->bs[0], p.y - g->bs[1], p.z - g->bs[2]); lb = len(c) - g->bs[3]; if (lb > d) continue; }
    int q; float e = maxi(gruppe(L->p, a->a, a->n, p, d, &q), lb);          // sonst springt der Abstand flacher Formen an der Hüllkugel
    if (e < d) { d = e; g0 = a->g; p0 = q; }
  }
  if (gi) { *gi = g0; *pi = p0; } return d;
}
// Liste aller Formen, die ein Strahlenkegel (Öffnung w, Grundradius r0) trifft
static void sammle(Liste *L, V o, V d, float w, float r0, int aus) {
  L->ng = L->np = 0;
  for (int i = 0; i < nG && L->ng < 1024; i++) {
    Gruppe *g = G + i; if (g->art & aus) continue;
    if (g->bs[3] < 1e6f) { V c = sub(v(g->bs[0], g->bs[1], g->bs[2]), o); float t = maxi(dot(c, d), 0); if (len(sub(c, mul(d, t))) > g->bs[3] + r0 + w * t) continue; }
    Aktiv a = {i, L->np, 0};
    for (int j = g->a; j < g->a + g->n && L->np < 16384; j++) {
      Prim *r = P + j;
      if (r->bs[3] < 1e6f && r->op < 3) { V c = sub(v(r->bs[0], r->bs[1], r->bs[2]), o); float t = maxi(dot(c, d), 0); if (len(sub(c, mul(d, t))) > r->bs[3] + r->k + r0 + w * t) continue; }
      L->p[L->np++] = j; a.n++;
    }
    if (a.n) L->g[L->ng++] = a;
  }
}
static void umkreis(Liste *L, V o, float R, int aus) {
  L->ng = L->np = 0;
  for (int i = 0; i < nG && L->ng < 1024; i++) {
    Gruppe *g = G + i; if (g->art & aus) continue;
    if (g->bs[3] < 1e6f && len(sub(v(g->bs[0], g->bs[1], g->bs[2]), o)) > g->bs[3] + R) continue;
    Aktiv a = {i, L->np, 0};
    for (int j = g->a; j < g->a + g->n && L->np < 16384; j++) {
      Prim *r = P + j; if (r->bs[3] < 1e6f && r->op < 3 && len(sub(v(r->bs[0], r->bs[1], r->bs[2]), o)) > r->bs[3] + r->k + R) continue;
      L->p[L->np++] = j; a.n++;
    }
    if (a.n) L->g[L->ng++] = a;
  }
}
static float marsch(const Liste *L, V o, V d, float t, float tmax, float pix, int *gi, int *pi) {
  for (int i = 0; i < 220 && t < tmax; i++) {
    float e = szene(L, add(o, mul(d, t)), gi, pi);
    if (e < pix * maxi(t, .2f) * .5f + 1e-4f) return t;
    t += e * .92f;
  }
  return -1;
}
static float schatten(Liste *L, V o, V d, float tmax) {
  sammle(L, o, d, .02f, .02f, KEIN_SCHATTEN | WASSER | FAENGER); if (!L->ng) return 1;
  float t = .015f, r = 1;
  for (int i = 0; i < 70 && t < tmax; i++) { float e = szene(L, add(o, mul(d, t)), 0, 0); r = mini(r, 14 * e / t); if (r < .01f) return 0; t += klemm(e, .012f, 1.5f); }
  return klemm(r, 0, 1);
}

// ---------------------------------------------------------------- Muster: liefert Farbe, Tuscheanteil in *ink
static float linie(float x, float b) { x = fabsf(x - floorf(x + .5f)); return 1 - stufe(b * .6f, b * 1.4f, x); }
static V muster(const Mat *m, const Prim *r, V q, V n, float tp, V welt, float *ink) {
  V a = v(m->c1[0], m->c1[1], m->c1[2]), b = v(m->c2[0], m->c2[1], m->c2[2]), c = v(m->c3[0], m->c3[1], m->c3[2]); float s = m->s, par = m->par, f = 0; *ink = 0;
  float w = atan2f(q.z, q.x);
  float fu, fv; V an = v(fabsf(n.x), fabsf(n.y), fabsf(n.z));                         // Wandkoordinaten je Seite
  if (an.y > an.x && an.y > an.z) { fu = q.x; fv = q.z; } else if (an.x > an.z) { fu = q.z; fv = q.y; } else { fu = q.x; fv = q.y; }
  switch (m->muster) {
    case 1: f = stufe(.42f, .5f, fabsf(q.y * s + par - floorf(q.y * s + par) - .5f)); f = (q.y * s + par - floorf(q.y * s + par)) < .5f; break;
    case 2: { float t = w / 6.2832f * s + par; t -= floorf(t); f = t < .5f; break; }
    case 3: { int k = (int)floorf(fu * s) + (int)floorf(fv * s); f = k & 1; break; }
    case 4: { float y = fv * s, z = floorf(y), x = fu * s * .5f + .5f * ((int)z & 1); float da = zuf((int)floorf(x), (int)z, 3);
      a = mul(a, .93f + .12f * da); *ink = .55f * maxi(linie(y, .05f), linie(x, .03f)) * stufe(.35f, .55f, rausch(fu * s * .6f, fv * s * .6f, 4)); break; }
    case 5: { float y = (r->typ == 10 ? tp : r->typ == 1 || r->typ == 12 ? (par > 0 ? fu : fv) : q.y) * s, z = floorf(y); a = mul(a, .88f + .2f * zuf((int)z, 3, 1));
      float g = fbm(q.x * s * .5f, y * 3, q.z * s * .5f, 3); a = mul(a, .93f + .14f * g); *ink = .75f * linie(y, .05f); if (zuf((int)z, (int)floorf(q.x * s * .3f), 7) > .5f) *ink = maxi(*ink, .5f * linie(q.x * s * .3f, .012f)); break; }
    case 6: { float x = fu * s, y = fv * s; if (r->typ == 5 || r->typ == 0 || r->typ == 4) { x = w / 6.2832f * floorf(s); y = q.y * par; } int k = (int)floorf(y) & 1; x += k * .5f; x -= floorf(x) + .5f; y -= floorf(y) + .5f; f = hyp(x, y) < .27f; break; }
    case 7: { float g = fbm(q.x * s, q.y * s, q.z * s, 2), h = fbm(q.x * s + 17, q.y * s, q.z * s + 5, 2); f = fabsf(g - .5f) < .035f + .02f * h && h > .42f; f = maxi(f, fabsf(h - .5f) < .02f && g > .5f); break; }
    case 8: { if (an.y > .7f) break; float x = fu * s, y = fv * s * (par > 0 ? par : .8f); int X = floorf(x), Y = floorf(y); float gx = x - X - .5f, gy = y - Y - .5f;
      float da = zuf(X, Y, r->mat + r->polya); if (da > .8f) break; float br = .15f + .06f * zuf(X, 5, Y), h = gy < .08f ? fabsf(gx) - br : hyp(gx, gy - .08f) - br;
      if (gy > -.28f && h < 0) { f = 1; b = gx < -br + .07f ? mul(b, 1.5f) : b; } if (gy > -.36f && gy < -.28f && fabsf(gx) < br + .05f) a = mul(a, 1.13f); if (h > 0 && h < .045f && gy > -.28f) *ink = .7f; break; }
    case 9: { float x = fu * s, y = fv * s; int Y = floorf(y); x += .5f * (Y & 1); int X = floorf(x); x -= X + .5f; y -= Y + .5f; float g = atan2f(y, x) + zuf(X, Y, 1) * 6, e = cosf(g * 5) * .5f + .5f; f = hyp(x, y) < .14f + .2f * e * e; break; }
    case 10: { float t = w / 6.2832f * s + q.y * par; t -= floorf(t); f = t < .5f; *ink = .5f * linie(t * 2, .06f); break; }
    case 11: { float z = w / 6.2832f * s; z = fabsf(z - floorf(z) - .5f); float t = q.y * par + z * .9f; t -= floorf(t); f = t < .4f; break; }
    case 12: { float g = fbm(q.x * s * .3f, q.y * s, q.z * s * .3f, 3); a = mul(a, .85f + .3f * g); *ink = .4f * (fabsf(g * 6 - floorf(g * 6) - .5f) < .05f); break; }
    case 14: { float g = fbm(welt.x * s, 0, welt.z * s, 3); a = mischv(a, b, stufe(.45f, .62f, g)); float t = welt.z * s * 2.2f + 2 * rausch(welt.x * s * .7f, 1, welt.z * s * .7f);
      if (linie(t, .025f) > .5f && rausch(welt.x * s * .8f, 5, welt.z * s * 2) > .66f) *ink = .5f; if (zuf((int)floorf(welt.x * s * 6), (int)floorf(welt.z * s * 6), 9) > .985f) *ink = .35f; break; }
    case 15: { float g = fbm(welt.x * s, welt.y * s, welt.z * s, 3); a = mischv(a, b, stufe(.4f, .6f, g)); float h = rausch(welt.x * s * 9, welt.y * s * 2, welt.z * s * 3); if (h > .78f) *ink = .55f * stufe(.4f, .6f, g); break; }
    case 16: { float x = (w / 6.2832f * s + q.y * par), y = (w / 6.2832f * s - q.y * par); if (r->typ == 1 || r->typ == 6 || r->typ == 12) { x = (fu + fv) * s; y = (fu - fv) * s; } f = maxi(linie(x, .07f), linie(y, .07f)); break; }
    case 17: { float g = fbm(q.x * s, q.y * s * .22f, q.z * s, 3); a = mischv(a, b, stufe(.42f, .6f, g)); *ink = .5f * stufe(.7f, .74f, rausch(q.x * s * 2.2f, q.y * s * .35f, q.z * s * 2.2f)); break; }
    case 18: { float g = fbm(q.x * s, q.y * s * 2.2f, q.z * s, 4); a = mischv(a, b, stufe(.4f, .62f, g)); *ink = .5f * (fabsf(g * 7 - floorf(g * 7) - .5f) < .05f && rausch(q.x * s, q.y * s, q.z * s + 8) > .52f); break; }
    case 19: { float g = fbm(q.x * s, q.y * s, q.z * s, 3); f = stufe(.5f, .54f, g); break; }                      // Flecken
    case 20: { float t = tp * s; t -= floorf(t); f = t < .5f; *ink = .4f * linie(t * 2, .07f); break; }             // Ringe entlang des Laufparameters
    case 21: { float x = (r->typ == 7 ? tp * s : q.x * s), y = (r->typ == 7 ? atan2f(q.y, q.z) * 1.6f : q.y * s); float t = x + y, u = x - y; *ink = .55f * maxi(linie(t, .06f), linie(u, .06f)); f = stufe(.35f, .5f, rausch(floorf(t), floorf(u), 3)) * .6f; break; } // Schuppen
    case 22: { float y = fabsf(q.y) * s; f = y < .5f; if (y > .5f && y < .62f) f = 0; else if (y > .62f && y < .74f) f = 1; break; }
    case 23: { float x = fu * s, y = fv * s; x -= floorf(x) + .5f; y -= floorf(y) + .5f; float h = hyp(x, y), k = maxi(fabsf(x), fabsf(y)); f = h < .32f && h > .2f; if (h < .1f) f = 1; if (k > .43f) f = 1; break; } // Kacheln
    case 24: { float x = q.x * s, y = q.z * s; float k = maxi(fabsf(q.x) / r->p[0], fabsf(q.z) / r->p[2]); if (k > .9f) { a = c; } else if (k > .84f) f = 1; else { float t = fabsf(x - floorf(x) - .5f) + fabsf(y - floorf(y) - .5f); f = t < .3f; if (t < .13f) { f = 0; a = c; } } break; } // Teppich
  }
  if (r->typ == 6 && r->p[7] > 0) {                                        // Wappen auf Segeln und Schilden
    float x = (q.x - r->p[4]) / r->p[6], y = (q.y - r->p[5]) / r->p[6], R = hyp(x, y), g = atan2f(y, x); int e = 0;
    switch ((int)r->p[7]) {
      case 1: { float u = g + 1.5708f + 3.14159f; u = fabsf(u - 1.25664f * roundf(u / 1.25664f)); e = R * cosf(u) + R * sinf(u) * 2.2f < .98f && R < 1; e = R < .42f / cosf(.62832f - u) * .9f || R < 1 - u * 1.25f; break; }
      case 2: e = R < 1 && hyp(x - .42f, y - .1f) > .82f; break;
      case 3: { float ax = fabsf(x), ay = fabsf(y); e = R < 1 && R > .1f && ((ax < .13f + ay * .42f && ay > .1f) || (ay < .13f + ax * .42f && ax > .1f)) && fabsf(ax - ay) > .12f; break; }
      case 4: { float u = g * 4 / 3.14159f; u -= floorf(u); e = (R < 1 && R > .8f) || (R < .7f && u < .5f) || R < .2f; break; }
      case 5: { float ax = fabsf(x); e = (hyp(x, (y - .25f) * 1.05f) < .62f || (ax < .36f && y < -.1f && y > -.52f)) && hyp(ax - .25f, y - .18f) > .17f && !(ax < .07f && y < -.02f && y > -.14f) && !(y < -.32f && fabsf(ax - .12f) < .03f);
        float k1 = fabsf(y + .72f - x * .32f), k2 = fabsf(y + .72f + x * .32f); if ((k1 < .07f || k2 < .07f) && ax < .85f) e = 1; if (ax > .74f && ax < .95f && (hyp(ax - .84f, y + .47f) < .11f || hyp(ax - .84f, y + .97f) < .11f)) e = 1; break; }
      case 6: { float u = g * 4 / 3.14159f + sinf(R * 5) * .7f; u = fabsf(u - roundf(u)); e = R < .42f || (R < 1 && u < .33f * (1.12f - R)); break; }
      case 7: e = fabsf(x) * 1.3f + fabsf(y) < 1 && !(fabsf(fabsf(x) * 1.3f + fabsf(y) - .7f) < .07f); break;
    }
    if (e) { a = c; f = 0; }
  }
  return mischv(a, b, klemm(f, 0, 1));
}

// ---------------------------------------------------------------- Himmel
static V himmel(float u, float w, int px, int py) {                     // u 0..1 links-rechts, w 0..1 unten-oben
  V a = v(S.unten[0], S.unten[1], S.unten[2]), b = v(S.mitte[0], S.mitte[1], S.mitte[2]), c = v(S.oben[0], S.oben[1], S.oben[2]);
  float asp = (float)S.B / S.H, n = fbm(u * 5 * asp, w * 7, S.seed, 4) - .5f, t = w + n * .09f;
  V f = t < .5f ? mischv(a, b, stufe(0, .5f, t)) : mischv(b, c, stufe(.5f, 1, t));
  if (S.sterne > 0) { float g = S.H / 90.f; int X = px / g, Y = py / g; float z = zuf(X, Y, S.seed + 5);
    if (z < S.sterne * .06f) { float dx = px / g - X - .5f, dy = py / g - Y - .5f, k = .1f + .16f * zuf(X, Y, 2); if (fabsf(dx) + fabsf(dy) < k) f = mischv(f, v(1, .97f, .85f), .85f * stufe(.2f, .6f, w)); } }
  if (S.gestirn[2] > 0) { float dx = (u - S.gestirn[0]) * asp, dy = w - S.gestirn[1], r = hyp(dx, dy), R = S.gestirn[2]; V g = v(S.gestirnfarbe[0], S.gestirnfarbe[1], S.gestirnfarbe[2]);
    float h = klemm(1 - r / (R * 6), 0, 1); h = floorf(h * h * 7 + n * .6f) / 7; f = mischv(f, g, klemm(h, 0, 1) * .55f);
    float in = r < R; if (S.gestirn[3] > 0 && hyp(dx - R * .45f, dy - R * .2f) < R * .88f) in = 0; if (in) f = mischv(f, g, 1); }
  if (S.wolken > 0) {                                                    // gemalte Haufenwolken in zwei Lagen
    for (int l = 0; l < 2; l++) {
      float sk = l ? 3.1f : 1.9f, x = u * asp * sk + l * 7.7f + S.seed * 1.3f, y = w * sk * 2.1f;
      float d = fbm(x, y, S.seed + l, 5), schw = .5f + .16f * (1 - S.wolken) + (l ? .03f : .05f) - .1f * stufe(.35f, .8f, w);
      if (d > schw) { float d2 = fbm(x - .09f, y + .16f, S.seed + l, 5), hell = stufe(-.012f, .012f, d - d2); V k = v(S.wolkenfarbe[0], S.wolkenfarbe[1], S.wolkenfarbe[2]);
        V dk = mischv(mulv(k, v(.8f, .8f, .9f)), f, .35f); f = mischv(f, mischv(dk, k, hell), (l ? .75f : .95f) * stufe(schw, schw + .012f, d)); } } }
  return f;
}

// ---------------------------------------------------------------- Bild
typedef struct { float t; int g, p, m; V n; float li; } Pixel;

void lade(Prim *p, int np, Gruppe *g, int ng, Mat *m, float *q, Blick *s) { P = p; nP = np; G = g; nG = ng; M = m; Q = q; S = *s; }

static V beleuchte(Liste *L, V x, V n, V d, int gi, int pi, int px, int py, float *alpha, float *lichtwert, int *mi, int tiefe) {
  const Prim *r = P + pi; const Mat *m = M + r->mat; const Gruppe *g = G + gi; *mi = r->mat;
  V so = v(S.sonne[0], S.sonne[1], S.sonne[2]), sf = v(S.sonnenfarbe[0], S.sonnenfarbe[1], S.sonnenfarbe[2]), df = v(S.schattenfarbe[0], S.schattenfarbe[1], S.schattenfarbe[2]);
  float e = S.hoehe / S.H, na = fbm(px * e * .055f, py * e * .055f, S.seed + 3, 3) - .5f, nb = fbm(px * e * .016f, py * e * .016f, S.seed + 9, 3) - .5f;
  float nl = dot(n, so), sh = nl > -.05f ? schatten(L, add(x, mul(n, .02f)), so, 40) : 0;
  umkreis(L, x, .7f, WASSER | FAENGER);
  float ao = 0, ge = 0; if (L->ng) for (int i = 1; i <= 4; i++) { float h = .05f * i * i * .6f + .02f, k = szene(L, add(x, mul(n, h)), 0, 0); float w = 1.f / i; ao += w * klemm(1 - k / h, 0, 1); ge += w; }
  ao = ge > 0 ? 1 - .8f * ao / ge : 1;
  *alpha = 1; *lichtwert = maxi(nl, 0) * sh * ao;
  if (g->art & FAENGER) { *alpha = sh < .5f || ao < .72f ? .34f : 0; return v(.09f, .1f, .24f); }
  float tp; V q = lokal(r, x); form(r, q, &tp); float ink = 0;
  V ln = norm(v(r->inv[0] * n.x + r->inv[1] * n.y + r->inv[2] * n.z, r->inv[4] * n.x + r->inv[5] * n.y + r->inv[6] * n.z, r->inv[8] * n.x + r->inv[9] * n.y + r->inv[10] * n.z));
  V b;
  if (g->art & WASSER) {
    b = v(m->c1[0], m->c1[1], m->c1[2]); V b2 = v(m->c2[0], m->c2[1], m->c2[2]); int trans = S.hintergrund == 0; float s = m->s;
    float w1 = fbm(x.x * s * .55f, S.seed, x.z * s * 1.7f, 4), w2 = fbm(x.x * s * 1.1f + 40, S.seed, x.z * s * 3.6f, 3);
    b = mischv(b, b2, stufe(.47f, .53f, w1) * .75f); b = mul(b, 1 + .16f * (w2 > .6f) - .1f * (w2 < .38f));
    float dst = 9; if (!(g->art & SCHAUM_AUS)) { umkreis(L, x, 1.6f / s, WASSER | FAENGER); if (L->ng) dst = szene(L, x, 0, 0) * s; }
    float nn = rausch(x.x * s * 3.1f, 2, x.z * s * 3.1f), rand = dst + (nn - .5f) * .16f;
    V schaum = v(m->c3[0], m->c3[1], m->c3[2]); int sch = rand < .11f || (rand > .27f && rand < .335f && nn > .3f) || (rand > .52f && rand < .56f && nn > .52f);
    if (trans) { *lichtwert = 1; if (sch) { *alpha = .9f; return schaum; } if (sh < .5f && dst < 3) { *alpha = .34f; return v(.03f, .14f, .27f); } if (rand < .62f) { *alpha = .5f; return b2; } *alpha = 0; return b; }
    if (S.spiegel && tiefe == 0) { V rd = sub(d, mul(n, 2 * dot(d, n))); rd.y = fabsf(rd.y); rd = norm(rd); Liste *K = malloc(sizeof(Liste)); sammle(K, x, rd, .004f, .02f, WASSER | FAENGER); int g2, p2; float t = K->ng ? marsch(K, x, rd, .05f, 30, .004f, &g2, &p2) : -1;
      if (t > 0 && p2 >= 0) { V y = add(x, mul(rd, t)); const Mat *mm = M + P[p2].mat; float ii, a2; V qq = lokal(P + p2, y); form(P + p2, qq, &a2); V rc = muster(mm, P + p2, qq, v(0, 0, 1), a2, y, &ii); b = mischv(b, mulv(rc, v(.7f, .85f, .95f)), .38f); } free(K); }
    float kamm = linie(w2 * 5, .035f) * (w1 > .5f); b = mischv(b, schaum, .55f * kamm);
    if (sch) b = schaum; ink = 0;
  } else b = muster(m, r, q, ln, tp, x, &ink);
  if (m->leucht > 0) { *lichtwert = 1; b = mul(b, 1 + m->leucht * .2f); if (m->leucht >= 1) return b; }
  float t = nl * sh + na * .22f, hell = .5f * stufe(.1f, .17f, t) + .38f * stufe(.48f, .56f, t) + .12f * stufe(.84f, .9f, t);
  V k = mulv(b, mischv(df, sf, hell));
  float a2 = stufe(.35f, .5f, ao + na * .2f) * .6f + stufe(.62f, .75f, ao + na * .2f) * .4f; k = mulv(k, mischv(v(.62f, .55f, .7f), v(1, 1, 1), a2));
  k = add(k, mul(mulv(b, v(S.oben[0], S.oben[1], S.oben[2])), .13f * (.5f + .5f * n.y)));
  float rand = powf(1 - klemm(-dot(n, d), 0, 1), 3); if (nl > .2f && sh > .5f) k = add(k, mul(mulv(b, sf), .22f * (rand > .35f)));
  if (m->glanz > 0) { V h = norm(sub(so, d)); float sp = powf(maxi(dot(n, h), 0), 8 + 60 * m->glanz) * (sh * .8f + .2f); k = mischv(k, v(1, .99f, .95f), klemm(m->glanz * 1.2f, 0, .92f) * stufe(.45f, .55f, sp + na * .1f)); }
  for (int i = 0; i < S.nlicht; i++) { const float *l = S.licht[i]; V to = sub(v(l[0], l[1], l[2]), x); float dd = len(to); if (dd > l[6]) continue; V ld = mul(to, 1 / dd);
    float w = maxi(dot(n, ld) * .85f + .15f, 0) * (1 - dd / l[6]); if (w <= .01f) continue; w *= .25f + .75f * schatten(L, add(x, mul(n, .02f)), ld, dd - .1f);
    w = w + na * .12f; w = .22f * stufe(.03f, .06f, w) + .28f * stufe(.16f, .2f, w) + .5f * stufe(.4f, .46f, w); k = add(k, mul(mulv(b, v(l[3], l[4], l[5])), w)); *lichtwert = maxi(*lichtwert, w); }
  k = mul(k, 1 + nb * .17f + na * .05f);
  if (S.schraffur > 0 && m->schraff > 0 && hell < .3f) { float u = (px + py * .85f) * e * .42f + na * 1.1f; float br = .05f + .11f * (1 - ao) + .05f * (nl < -.2f); ink = maxi(ink, S.schraffur * m->schraff * linie(u, br)); }
  if (ink > 0) k = mischv(k, mischv(v(S.tuschefarbe[0], S.tuschefarbe[1], S.tuschefarbe[2]), mulv(k, v(.35f, .3f, .4f)), .35f), ink * m->tusche);
  return k;
}

// aus: B*H*4 Bytes. Rückgabe: 0
int zeichne(unsigned char *aus) {
  int B = S.B, H = S.H; Pixel *px = calloc((size_t)B * H, sizeof(Pixel)); V *farbe = malloc((size_t)B * H * sizeof(V)); float *al = malloc((size_t)B * H * 4);
  V o = v(S.ort[0], S.ort[1], S.ort[2]), z = norm(sub(v(S.ziel[0], S.ziel[1], S.ziel[2]), o)), re = norm(kreuz(z, v(0, 1, 0))), ob = kreuz(re, z);
  float tf = tanf(S.fov * .5f), pix = S.ortho > 0 ? 0 : 2 * tf / H; int T = 16;
#pragma omp parallel
  {
    Liste *L = malloc(sizeof(Liste)), *K = malloc(sizeof(Liste));
#pragma omp for schedule(dynamic, 2) collapse(2)
    for (int ty = 0; ty < (H + T - 1) / T; ty++) for (int tx = 0; tx < (B + T - 1) / T; tx++) {
#define STRAHL(X, Y) float sx = ((X) / B * 2 - 1) * B / H + S.schub[0], sy = 1 - (Y) / H * 2 + S.schub[1]; V ro = o, rd; \
      if (S.ortho > 0) { ro = add(o, add(mul(re, sx * S.ortho), mul(ob, sy * S.ortho))); rd = z; } else rd = norm(add(z, add(mul(re, sx * tf), mul(ob, sy * tf))));
      { STRAHL((tx + .5f) * T, (ty + .5f) * T) float w = S.ortho > 0 ? 0 : T * .75f * pix, r0 = S.ortho > 0 ? T * .75f * 2 * S.ortho / H : 0; sammle(L, ro, rd, w, r0 + .002f, 0); }
      for (int y = ty * T; y < H && y < ty * T + T; y++) for (int x = tx * T; x < B && x < tx * T + T; x++) {
        int i = y * B + x; STRAHL(x + .5f, y + .5f) Pixel *a = px + i; int g = -1, p = -1; float pw = S.ortho > 0 ? 0 : pix;
        float t = L->ng ? marsch(L, ro, rd, .05f, 400, S.ortho > 0 ? 1e-4f : pw, &g, &p) : -1;
        a->g = -1; a->m = -1; a->t = 1e6f; a->li = 1; a->n = v(0, 0, 0); al[i] = S.hintergrund ? 1 : 0;
        if (t < 0 || p < 0) { farbe[i] = S.hintergrund ? himmel((x + .5f) / B, 1 - (y + .5f) / H, x, y) : v(0, 0, 0); continue; }
        V q = add(ro, mul(rd, t)); float h = maxi(.0012f, (S.ortho > 0 ? S.ortho / H : pix * t) * 1.1f);
        Liste *N = L; float e1 = szene(N, v(q.x + h, q.y - h, q.z - h), 0, 0), e2 = szene(N, v(q.x - h, q.y - h, q.z + h), 0, 0), e3 = szene(N, v(q.x - h, q.y + h, q.z - h), 0, 0), e4 = szene(N, v(q.x + h, q.y + h, q.z + h), 0, 0);
        V n = norm(v(e1 - e2 - e3 + e4, -e1 - e2 + e3 + e4, -e1 + e2 - e3 + e4)); if (dot(n, rd) > 0) n = norm(sub(n, mul(rd, dot(n, rd) * 1.05f)));
        V c = beleuchte(K, q, n, rd, g, p, x, y, al + i, &a->li, &a->m, 0);
        if (S.nebel > 0) { float f = 1 - expf(-maxi(t - S.nebelstart, 0) * S.nebel); f = klemm(f + (fbm(x * .01f, y * .012f, 3, 3) - .5f) * .1f * (f > .02f), 0, 1); c = mischv(c, v(S.nebelfarbe[0], S.nebelfarbe[1], S.nebelfarbe[2]), f); }
        a->t = t; a->g = al[i] == 0 ? -1 : g; a->p = p; a->n = n; if (al[i] < .95f && al[i] > 0) a->g = -2; farbe[i] = c;
      }
    }
    free(L); free(K);
  }
  // Tuschekontur aus Objekt-, Material-, Tiefen- und Kantensprüngen
  float e = S.H / S.hoehe;
#pragma omp parallel for schedule(dynamic, 8)
  for (int y = 0; y < H; y++) for (int x = 0; x < B; x++) {
    int i = y * B + x; Pixel *a = px + i; float n = fbm(x / e * .07f, y / e * .07f, S.seed + 21, 2);
    float R = S.strich * e * (.5f + .85f * n) * (a->t < 1e5f && S.ortho <= 0 ? klemm(1.25f - a->t / maxi(S.fern, 1), .55f, 1) : 1), stark = 0, nah = a->t; V tc = v(S.tuschefarbe[0], S.tuschefarbe[1], S.tuschefarbe[2]);
    for (int k = 0; k < 24; k++) {
      float w = k * .7853982f, rr = R * (k < 8 ? .33f : k < 16 ? .66f : 1); int X = x + lrintf(cosf(w) * rr), Y = y + lrintf(sinf(w) * rr); if (X < 0 || Y < 0 || X >= B || Y >= H) continue;
      Pixel *b = px + Y * B + X; if (a->g < 0 && b->g < 0) continue; int f = k / 8; float s = 0;
      Pixel *vo = b->t < a->t ? b : a; float dick = vo->li < .25f ? 1.25f : .8f; const Mat *mv = vo->m >= 0 ? M + vo->m : 0; if (!mv || (vo->g >= 0 && (G[vo->g].art & (OHNE_TUSCHE | WASSER)))) continue;
      if (a->g != b->g) s = (f + 1) / 3.f <= dick ? 1 : 0;
      else { float dt = fabsf(a->t - b->t), gr = maxi(.03f, .025f * a->t * (S.ortho > 0 ? .05f : 1)); if (dt > gr * 2.2f && f < 2) s = .95f; else if (a->m != b->m && f < 1) s = .85f; else if (a->p != b->p && f < 1 && dot(a->n, b->n) < .72f) s = .7f; else if (dot(a->n, b->n) < .25f && f < 1) s = .6f; }
      if ((f + 1) / 3.f > mv->tusche * 1.15f) s *= .2f; if (s > stark) { stark = s; } if (b->t < nah) nah = b->t;
    }
    V c = farbe[i]; float af = al[i];
    if (stark > .3f) { if (S.nebel > 0 && nah < 1e5f) { float f = 1 - expf(-maxi(nah - S.nebelstart, 0) * S.nebel); tc = mischv(tc, v(S.nebelfarbe[0], S.nebelfarbe[1], S.nebelfarbe[2]), klemm(f * 1.05f, 0, 1)); }
      V ziel = mischv(tc, mulv(c, v(.3f, .24f, .32f)), a->g >= 0 ? .22f : 0); c = mischv(c, ziel, klemm(stark * 1.1f, 0, 1)); if (af < .95f) { c = tc; af = 1; } }
    aus[4*i] = klemm(powf(maxi(c.x, 0), 1), 0, 1) * 255; aus[4*i+1] = klemm(c.y, 0, 1) * 255; aus[4*i+2] = klemm(c.z, 0, 1) * 255; aus[4*i+3] = af * 255;
  }
  free(px); free(farbe); free(al); return 0;
}

// ---------------------------------------------------------------- Farbtafel (k-Means, deterministisch)
// px: n*4 Byte; tafel: k*4 float; zuord: n Bytes (255 = durchsichtig)
void farbtafel(const unsigned char *px, int n, float *tafel, int k, int runden) {
  int m = 0, st = n / 60000 + 1; float *w = malloc(60010 * 16); 
  for (int i = 0; i < n && m < 60000; i += st) if (px[4*i+3] > 8) { for (int c = 0; c < 3; c++) w[4*m+c] = px[4*i+c]; w[4*m+3] = px[4*i+3] * 1.5f; m++; }
  if (!m) { memset(tafel, 0, k * 16); free(w); return; }
  float *dd = malloc(m * 4); for (int i = 0; i < m; i++) dd[i] = 1e9f; int s = 0;                      // Startwerte: jeweils der entfernteste häufige Ton
  for (int j = 0; j < k; j++) { memcpy(tafel + 4*j, w + 4*s, 16); double sum = 0; for (int i = 0; i < m; i++) { float e = 0; for (int c = 0; c < 4; c++) { float q = w[4*i+c] - tafel[4*j+c]; e += q * q; } if (e < dd[i]) dd[i] = e; sum += dd[i]; }
    double z = zuf(j, 77, m) * sum; for (s = 0; s < m - 1 && (z -= dd[s]) > 0; s++); }
  double *su = malloc(k * 40);
  for (int r = 0; r < runden; r++) { memset(su, 0, k * 40);
    for (int i = 0; i < m; i++) { int b = 0; float bd = 1e18f; for (int j = 0; j < k; j++) { float e = 0; for (int c = 0; c < 4; c++) { float q = w[4*i+c] - tafel[4*j+c]; e += q * q; } if (e < bd) { bd = e; b = j; } } for (int c = 0; c < 4; c++) su[5*b+c] += w[4*i+c]; su[5*b+4]++; }
    for (int j = 0; j < k; j++) if (su[5*j+4] > 0) for (int c = 0; c < 4; c++) tafel[4*j+c] = su[5*j+c] / su[5*j+4]; }
  free(su); free(dd); free(w);
}
// Überabtastung ss: je Zielpixel gewinnt der häufigste Farbton, so entstehen keine Mischfarben an Kanten
void zuordnen(const unsigned char *px, int B, int H, int ss, const float *tafel, int k, short *aus) {
#pragma omp parallel for
  for (int y = 0; y < H; y++) for (int x = 0; x < B; x++) { int z[256] = {0}, leer = 0, be = -1, bz = 0;
    for (int a = 0; a < ss; a++) for (int b = 0; b < ss; b++) { const unsigned char *q = px + 4 * (size_t)((y * ss + a) * B * ss + x * ss + b); if (q[3] <= 8) { leer++; continue; }
      int m = 0; float bd = 1e18f; for (int j = 0; j < k; j++) { float e = 0; for (int c = 0; c < 4; c++) { float u = (c == 3 ? q[3] * 1.5f : q[c]) - tafel[4*j+c]; e += u * u; } if (e < bd) { bd = e; m = j; } } if (++z[m] > bz) { bz = z[m]; be = m; } }
    aus[y * B + x] = leer * 2 > ss * ss ? -1 : be; }
}

// ---------------------------------------------------------------- Vektorisierung
// Entfernt Flecken unter `klein` Pixeln, indem sie dem häufigsten Nachbarn zufallen
void entflecken(short *f, int B, int H, int klein) {
  int n = B * H; int *st = malloc(n * 4), *mk = malloc(n * 4);
  for (int g = 3; ; g = g * 3) { if (g > klein) g = klein; memset(mk, 0, n * 4); int nr = 0;
    for (int i = 0; i < n; i++) { if (mk[i]) continue; short c = f[i]; int a = 0, e = 0; st[e++] = i; mk[i] = ++nr; int nb[300] = {0};
      while (a < e) { int j = st[a++], x = j % B, y = j / B; int q[4] = {x > 0 ? j - 1 : -1, x < B - 1 ? j + 1 : -1, y > 0 ? j - B : -1, y < H - 1 ? j + B : -1};
        for (int k = 0; k < 4; k++) if (q[k] >= 0) { if (f[q[k]] == c) { if (!mk[q[k]]) { mk[q[k]] = nr; st[e++] = q[k]; } } else if (e < g + 9) nb[f[q[k]] + 1]++; } }
      if (e < g) { int b = -1, bz = 0; for (int k = 0; k < 300; k++) if (nb[k] > bz) { bz = nb[k]; b = k; } if (b >= 0) for (int k = 0; k < e; k++) f[st[k]] = b - 1; } }
    if (g >= klein) break; }
  free(st); free(mk);
}

typedef struct { float x, y; } F2;
static void dp(const F2 *p, int a, int b, float tol, char *keep) {
  if (b - a < 2) return; float dx = p[b].x - p[a].x, dy = p[b].y - p[a].y, l = hyp(dx, dy), m = -1; int w = -1;
  for (int i = a + 1; i < b; i++) { float d = l > 1e-6f ? fabsf((p[i].x - p[a].x) * dy - (p[i].y - p[a].y) * dx) / l : hyp(p[i].x - p[a].x, p[i].y - p[a].y); if (d > m) { m = d; w = i; } }
  if (m > tol) { keep[w] = 1; dp(p, a, w, tol, keep); dp(p, w, b, tol, keep); }
}
// Liefert je Farbe eine Zeile "nr d-Attribut". Gemeinsame Grenzen werden einmal geglättet und von beiden Flächen benutzt: keine Lücken.
char *pfade(const short *f, int B, int H, int nf, int glatt, float tol, float mass) {
  int W = B + 1, N = W * (H + 1); static const int DX[4] = {1, 0, -1, 0}, DY[4] = {0, 1, 0, -1};
#define FA(x, y) ((x) < 0 || (y) < 0 || (x) >= B || (y) >= H ? -9 : f[(y) * B + (x)])
#define LINKS(x, y, d) ((d) == 0 ? FA(x, (y) - 1) : (d) == 1 ? FA(x, y) : (d) == 2 ? FA((x) - 1, y) : FA((x) - 1, (y) - 1))
#define RECHTS(x, y, d) LINKS((x) + DX[d], (y) + DY[d], ((d) + 2) & 3)
  // Laufrichtung d von Gitterpunkt (x,y); links in Bildkoordinaten liegt die Fläche
  int *bo = malloc((size_t)N * 16); memset(bo, -1, (size_t)N * 16); char *kn = calloc(N, 1), *war = calloc((size_t)N * 4, 1);
  for (int y = 0; y <= H; y++) for (int x = 0; x <= B; x++) { int g = 0; for (int d = 0; d < 4; d++) { int X = x + DX[d], Y = y + DY[d]; if (X < 0 || Y < 0 || X > B || Y > H) continue; if (LINKS(x, y, d) != RECHTS(x, y, d)) g++; } kn[y * W + x] = g > 2 || ((x == 0 || x == B) && (y == 0 || y == H)); }
  int cap = 1 << 16, np = 0, na = 0, acap = 4096; F2 *pt = malloc(cap * sizeof(F2)); int *as = malloc(acap * 4), *ae = malloc(acap * 4);
  F2 *t = malloc((size_t)N * 2 * sizeof(F2)), *t2 = malloc((size_t)N * 2 * sizeof(F2)); char *kp = malloc((size_t)N * 2);
  for (int lauf = 0; lauf < 2; lauf++) for (int y = 0; y <= H; y++) for (int x = 0; x <= B; x++) { if (!lauf && !kn[y * W + x]) continue;
    for (int d = 0; d < 4; d++) { int X = x + DX[d], Y = y + DY[d]; if (X < 0 || Y < 0 || X > B || Y > H || war[4 * (y * W + x) + d] || LINKS(x, y, d) == RECHTS(x, y, d)) continue;
      int m = 0, cx = x, cy = y, cd = d; t[m++] = (F2){x, y}; int zu = 0;
      for (;;) { war[4 * (cy * W + cx) + cd] = 1; cx += DX[cd]; cy += DY[cd]; war[4 * (cy * W + cx) + ((cd + 2) & 3)] = 1; t[m++] = (F2){cx, cy}; int k = cy * W + cx; if (kn[k]) break; if (cx == x && cy == y) { zu = 1; break; }
        int nd = -1; for (int q = 0; q < 4; q++) if (q != ((cd + 2) & 3)) { int X2 = cx + DX[q], Y2 = cy + DY[q]; if (X2 < 0 || Y2 < 0 || X2 > B || Y2 > H) continue; if (LINKS(cx, cy, q) != RECHTS(cx, cy, q)) { nd = q; break; } } if (nd < 0) break; cd = nd; }
      int ex = cx, ey = cy, ed = (cd + 2) & 3; 
      for (int r = 0; r < glatt; r++) { t2[0] = t[0]; t2[m-1] = t[m-1]; for (int i = 1; i < m - 1; i++) { int fest = (t[i].x == 0 || t[i].x == B) && (t[i].y >= 0); int fy = t[i].y == 0 || t[i].y == H; t2[i].x = fest ? t[i].x : .25f * t[i-1].x + .5f * t[i].x + .25f * t[i+1].x; t2[i].y = fy ? t[i].y : .25f * t[i-1].y + .5f * t[i].y + .25f * t[i+1].y; }
        if (zu && m > 4) { t2[0].x = t2[m-1].x = .25f * t[m-2].x + .5f * t[0].x + .25f * t[1].x; t2[0].y = t2[m-1].y = .25f * t[m-2].y + .5f * t[0].y + .25f * t[1].y; if (t[0].x == 0 || t[0].x == B) t2[0].x = t2[m-1].x = t[0].x; if (t[0].y == 0 || t[0].y == H) t2[0].y = t2[m-1].y = t[0].y; }
        memcpy(t, t2, m * sizeof(F2)); }
      memset(kp, 0, m); kp[0] = kp[m-1] = 1; if (zu) { int h = m / 2; kp[h] = 1; dp(t, 0, h, tol, kp); dp(t, h, m - 1, tol, kp); } else dp(t, 0, m - 1, tol, kp);
      if (na >= acap) { acap *= 2; as = realloc(as, acap * 4); ae = realloc(ae, acap * 4); } if (np + m > cap) { while (np + m > cap) cap *= 2; pt = realloc(pt, cap * sizeof(F2)); }
      as[na] = np; for (int i = 0; i < m; i++) if (kp[i]) pt[np++] = t[i]; ae[na] = np;
      bo[4 * (y * W + x) + d] = na * 2; bo[4 * (ey * W + ex) + ed] = na * 2 + 1; na++; } }
  size_t oc = 1 << 20, on = 0; char *o = malloc(oc); char *be = calloc((size_t)na * 2 + 2, 1);
  // Endpunkte der Bögen in Gitterkoordinaten für das Weiterlaufen
  int *ax = malloc(((size_t)na * 2 + 2) * 8);
  for (int k = 0; k < N; k++) for (int d = 0; d < 4; d++) { int b = bo[4*k+d]; if (b >= 0) { ax[2*b] = k; ax[2*b+1] = d; } }
#define AUS(...) { if (oc - on < 200) { oc *= 2; o = realloc(o, oc); } on += sprintf(o + on, __VA_ARGS__); }
  // Bögen nach linker Farbe ordnen
  int *kopf = malloc((nf + 1) * 4), *nx = malloc(((size_t)na * 2 + 2) * 4); for (int i = 0; i <= nf; i++) kopf[i] = -1;
  for (int b = na * 2 - 1; b >= 0; b--) { int k = ax[2*b], x = k % W, y = k / W, c = LINKS(x, y, ax[2*b+1]); if (c >= 0 && c < nf) { nx[b] = kopf[c]; kopf[c] = b; } }
  for (int c = 0; c < nf; c++) { if (kopf[c] < 0) continue; AUS("%d ", c);
    for (int s = kopf[c]; s >= 0; s = nx[s]) { if (be[s]) continue; int b = s, erst = 1, neu = 1; int lx = 0, ly = 0; 
      for (int wache = 0; wache < 1000000; wache++) { be[b] = 1; int a = b >> 1, n = ae[a] - as[a];
        for (int i = 0; i < n; i++) { F2 p = pt[b & 1 ? ae[a] - 1 - i : as[a] + i]; int X = lrintf(p.x * mass), Y = lrintf(p.y * mass); if (erst) { AUS("M%d %d", X, Y); erst = 0; } else if (X != lx || Y != ly) { if (neu) AUS("l"); AUS("%s%d%s%d", neu || X - lx < 0 ? "" : " ", X - lx, Y - ly < 0 ? "" : " ", Y - ly); neu = 0; } lx = X; ly = Y; }
        int e = b ^ 1, k = ax[2*e], ed = ax[2*e+1], an = (ed + 2) & 3, x = k % W, y = k / W, nb = -1; static const int RE[3] = {3, 0, 1};
        for (int q = 0; q < 3; q++) { int d = (an + RE[q]) & 3; int z = bo[4*k+d]; if (z >= 0 && LINKS(x, y, d) == c) { nb = z; break; } }
        if (nb < 0 || nb == s || be[nb]) break; b = nb; }
      AUS("z"); }
    AUS("\n"); }
  o[on] = 0; free(bo); free(kn); free(war); free(pt); free(as); free(ae); free(t); free(t2); free(kp); free(be); free(ax); free(kopf); free(nx); return o;
}
void loesche(char *p) { free(p); }
