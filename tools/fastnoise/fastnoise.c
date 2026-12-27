/* paint.py's noise() in C, the same numbers bit for bit (no fused multiply-add, same order of sums). Built with build.sh; without the DLL paint.py uses numpy. */
#include <immintrin.h>
typedef long long i64; typedef unsigned long long u64;
int _fltused = 0;
int DllMainCRTStartup(void *a, unsigned b, void *c) { return 1; }
__declspec(dllexport) void noise3(const float *p, i64 n, float s, i64 seed, double *out) {
    for (i64 k = 0; k < n; k++) {
        double f[3]; i64 c[3];
        for (int a = 0; a < 3; a++) {
            float q = p[3 * k + a] * s, w = _mm_cvtss_f32(_mm_floor_ss(_mm_setzero_ps(), _mm_set_ss(q)));
            c[a] = (i64)w; double t = (double)q - (double)c[a]; f[a] = t * t * (3 - 2 * t);
        }
        double r = 0;
        for (int o = 0; o < 8; o++) {
            i64 x = c[0] + (o & 1), y = c[1] + (o >> 1 & 1), z = c[2] + (o >> 2);
            u64 h = (u64)x * 374761393ull + (u64)y * 668265263ull + (u64)z * 1274126177ull + (u64)(seed * 987);
            h = ((h ^ (u64)((i64)h >> 13)) * 1103515245ull) & 0xFFFFFFFFull;
            double v = (double)(i64)((h ^ (h >> 16)) & 0xFFFF) / 65535;
            double a = (o & 1) ? f[0] : 1 - f[0], b = (o >> 1 & 1) ? f[1] : 1 - f[1], d = (o >> 2) ? f[2] : 1 - f[2];
            r = r + v * (a * b * d);
        }
        out[k] = r;
    }
}
