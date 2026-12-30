# Subtle grade taken from "Person Grade/IMG_6474.jpg" as a reference, kept neutral:
#  - gentle S-curve (the ref's deeper shadows), no crushed blacks
#  - shadows: take out the blue cast (ref shadows are warm-neutral 23,19,21 vs ours 23,28,36)
#  - mids: a touch of warmth for skin (ref skin is warm peach); highs stay near-neutral so the white wall stays white
#  - purples/blues (the monitor) calmed ~40%, everything else -4% saturation
# Writes grade.cube (33^3), applied to the plates by tools/grade-plates.sh
import colorsys, math
N = 33
def curve(x):  # gentle S around 0.5
    return min(1, max(0, x + 0.22 * x * (1 - x) * (2 * x - 1)))
def grade(r, g, b):
    r, g, b = curve(r), curve(g), curve(b)
    L = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = max(0, 1 - L / 0.32) ** 1.5           # shadow weight
    mid = math.exp(-((L - 0.5) / 0.2) ** 2)    # midtone weight
    hi = max(0, (L - 0.72) / 0.28)             # highlight weight
    r += 0.010 * sh + 0.014 * mid + 0.002 * hi
    g += 0.002 * sh + 0.004 * mid
    b += -0.018 * sh - 0.014 * mid - 0.004 * hi
    h, l, s = colorsys.rgb_to_hls(min(1, max(0, r)), min(1, max(0, g)), min(1, max(0, b)))
    hd = h * 360
    calm = 0.42 * max(0, 1 - abs(hd - 265) / 60)   # blue-violet-magenta band (monitor)
    s *= (1 - calm) * 0.96
    return colorsys.hls_to_rgb(h, l, s)
with open('grade.cube', 'w') as f:
    f.write('TITLE "10k-fx subtle warm neutral"\nLUT_3D_SIZE %d\n' % N)
    for bi in range(N):
        for gi in range(N):
            for ri in range(N):
                r, g, b = grade(ri / (N - 1), gi / (N - 1), bi / (N - 1))
                f.write('%.6f %.6f %.6f\n' % (min(1, max(0, r)), min(1, max(0, g)), min(1, max(0, b))))
print('grade.cube written')
