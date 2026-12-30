// Smooth face punch-in: ease in ~0.9 s (smootherstep), hold 1 s, ease out 2 s, 6-10 % zoom.
// Overlapping punches blend with a p-norm instead of snapping.
const smoother = x => { x = Math.min(1, Math.max(0, x)); return x * x * x * (x * (x * 6 - 15) + 10); };
export function punch(t, t0, amount = 0.08, inDur = 0.9, hold = 1.0, outDur = 2.0) {
  if (t < t0) return 0;
  if (t < t0 + inDur) return amount * smoother((t - t0) / inDur);
  if (t < t0 + inDur + hold) return amount;
  return amount * (1 - smoother((t - t0 - inDur - hold) / outDur));
}
// scale at time t for a list of punches [{t0, amount}], p-norm blend (p = 4)
export function zoomAt(t, punches, p = 4) {
  const s = punches.reduce((acc, k) => acc + Math.pow(punch(t, k.t0, k.amount), p), 0);
  return 1 + Math.pow(s, 1 / p);
}
