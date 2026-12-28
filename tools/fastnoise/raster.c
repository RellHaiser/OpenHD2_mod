/* close.py's picture tool: which triangle is in front at every pixel, and where on it. */
typedef long long i64;
int _fltused = 0;
int DllMainCRTStartup(void *a, unsigned b, void *c) { return 1; }
static double mn(double a, double b) { return a < b ? a : b; }
static double mx(double a, double b) { return a > b ? a : b; }
/* persp: 1 = D is a real depth and the result is corrected for it */
__declspec(dllexport) void raster(const double *X, const double *Y, const double *D, const i64 *F, i64 nt, int w, int h, int persp, double nearest, double *zb, int *id, float *l) {
    for (i64 t = 0; t < nt; t++) {
        const i64 *f = F + 3 * t; double x0 = X[f[0]], x1 = X[f[1]], x2 = X[f[2]], y0 = Y[f[0]], y1 = Y[f[1]], y2 = Y[f[2]], d0 = D[f[0]], d1 = D[f[1]], d2 = D[f[2]];
        if (persp && (d0 < nearest || d1 < nearest || d2 < nearest)) continue;                     /* the game drops a triangle that starts behind the eye */
        double q = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2); if (q < 1e-9 && q > -1e-9) continue;
        double ax = mn(x0, mn(x1, x2)), bx = mx(x0, mx(x1, x2)), ay = mn(y0, mn(y1, y2)), by = mx(y0, mx(y1, y2));
        if (bx < 0 || ax > w || by < 0 || ay > h) continue;
        int i0 = (int)mx(ax, 0), i1 = (int)mn(bx + 2, w), j0 = (int)mx(ay, 0), j1 = (int)mn(by + 2, h);
        for (int j = j0; j < j1; j++) for (int i = i0; i < i1; i++) {
            double a = ((y1 - y2) * (i - x2) + (x2 - x1) * (j - y2)) / q, b = ((y2 - y0) * (i - x2) + (x0 - x2) * (j - y2)) / q, c = 1 - a - b;
            if (a < 0 || b < 0 || c < 0) continue;
            double z; if (persp) { double iz = a / d0 + b / d1 + c / d2; z = 1 / iz; a = a / d0 * z; b = b / d1 * z; c = c / d2 * z; } else z = a * d0 + b * d1 + c * d2;
            i64 k = (i64)j * w + i; if (z < zb[k]) { zb[k] = z; id[k] = (int)t; l[3 * k] = (float)a; l[3 * k + 1] = (float)b; l[3 * k + 2] = (float)c; }
        }
    }
}
