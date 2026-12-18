// The belief ghost is where the hero warden thinks you are: the end of
// your live footprint trail, or wherever a tossed pebble landed.
export class BeliefGhost {
  constructor() { this.x = 0; this.y = 0; this.source = "prints"; this.memory = []; }
  followTrail(trail) {
    const end = trail.trailEnd();
    if (end) { this.x = end.x; this.y = end.y; this.source = "prints"; }
    return this;
  }
  draggedTo(x, y) { this.memory.push({ x: this.x, y: this.y }); this.x = x; this.y = y; this.source = "pebble"; }
  routeChanged() { return this.memory.length > 0; }
}
