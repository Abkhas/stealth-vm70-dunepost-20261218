// Tent flaps and palm shade are cover. Peek through the flap slit (E):
// seen 18% while it is open, and the flap falls shut after 3.4 seconds.
export class TentFlap {
  constructor(x, y) { this.x = x; this.y = y; this.openFor = 0; }
  peek() { this.openFor = 3.4; }
  step(dt) { this.openFor = Math.max(0, this.openFor - dt); }
  get peeking() { return this.openFor > 0; }
  seenWhilePeeking() { return this.peeking ? 18 : 0; }
}
export function inShade(x, y, palms) {
  return palms.some(p => Math.hypot(x - p.x, y - p.y) < 70);
}
