# Apple Log (iPhone 15/16 Pro, Rec.2020 primaries) -> Rec.709 display, with a filmic tone curve.
#   python3 make-lut.py            -> techlog709.cube (neutral technical transform; the creative look is per clip, in ffmpeg)
# Apple Log curve from Apple's "Apple Log Profile" white paper.
import math
R0, Rt, c, beta, gamma, delta = -0.05641088, 0.01, 47.28711236, 0.00964052, 0.08550479, 0.69336945
Pt = c * (Rt - R0) ** 2
def log2lin(P):
    if P >= Pt: return 2 ** ((P - delta) / gamma) - beta
    return math.sqrt(max(P, 0) / c) + R0 if P > 0 else R0
M = [[1.6605, -0.5876, -0.0728], [-0.1246, 1.1329, -0.0083], [-0.0182, -0.1006, 1.1187]]  # 2020 -> 709 linear
EXPO = 1.0
def tone(x):  # Hable-ish filmic shoulder, white point so mid grey 0.18 -> ~0.40 display
    A, B, C, D, E, F = 0.22, 0.30, 0.10, 0.20, 0.01, 0.30
    f = lambda v: ((v * (A * v + C * B) + D * E) / (v * (A * v + B) + D * F)) - E / F
    W = 8.0
    return max(0.0, f(max(x, 0) * 2.2)) / f(W)
def oetf(L):  # sRGB/709-ish display encode (gamma 2.4 display referred -> encode with 1/2.4 plus toe)
    L = min(max(L, 0), 1)
    return 12.92 * L if L <= 0.0031308 else 1.055 * L ** (1 / 2.4) - 0.055
N = 65
with open('techlog709.cube', 'w') as f:
    f.write('TITLE "Apple Log to Rec709 filmic"\nLUT_3D_SIZE %d\n' % N)
    for bi in range(N):
        for gi in range(N):
            for ri in range(N):
                rgb = [log2lin(v / (N - 1)) * EXPO for v in (ri, gi, bi)]
                lin = [sum(M[k][j] * rgb[j] for j in range(3)) for k in range(3)]
                # tone-map on luminance-preserving max-norm to avoid hue shifts in bright saturated areas
                Y = 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
                Yt = tone(Y) if Y > 0 else 0
                s = Yt / Y if Y > 1e-6 else 0
                out = [oetf(min(max(v * s, 0), 1.0)) for v in lin]
                f.write('%.6f %.6f %.6f\n' % tuple(out))
print('techlog709.cube written')
