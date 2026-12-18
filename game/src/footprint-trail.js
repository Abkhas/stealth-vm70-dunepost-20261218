// Footprints are the evidence. Wardens follow the trail, not the courier;
// a wind gust erases prints behind you and the trail dies where it stops.
export class FootprintTrail {
  constructor() { this.prints = []; }
  drop(x, y, t) { this.prints.push({ x, y, t, erased: false }); }
  eraseBefore(x) { for (const p of this.prints) if (p.x < x) p.erased = true; }
  livePrints() { return this.prints.filter(p => !p.erased); }
  trailEnd() { const live = this.livePrints(); return live.length ? live[live.length - 1] : null; }
  clear() { this.prints = []; }
}
export function printAge(print, now) { return Math.max(0, now - print.t); }
