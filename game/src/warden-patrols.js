// Four named wardens. SARA hunts the footprint ghost with the one hero
// cone; the others patrol learnable lanes (OMAR turns, LINA hears steps,
// YUSUF holds the low lane). Wary cools after a near miss: recoverable.
export const WARDENS = [
  { name: "SARA", wary: 76, role: "hunts prints", turn: 2.6 },
  { name: "OMAR", wary: 34, role: "turns", turn: 1.9 },
  { name: "LINA", wary: 41, role: "hears steps", turn: 2.2 },
  { name: "YUSUF", wary: 28, role: "low lane", turn: 3.1 },
];
export function coolWary(wary, seconds, erased) {
  const rate = erased ? 9.7 : 3.0; // 76% -> 18% in 6s once the trail dies
  return Math.max(0, wary - rate * seconds);
}
export function seenChance(carrying, inGust, tiptoe) {
  let p = carrying ? 18 : 0;
  if (inGust) p = Math.round(p / 3);
  if (tiptoe) p = Math.round(p / 2);
  return p;
}
