// Wind gusts sweep the dune on a drawn timer. Cross behind the gust:
// prints it passes over are erased, footsteps inside it are masked.
export class WindGust {
  constructor(period = 7.2) { this.period = period; this.phase = 0; this.x = -80; }
  step(dt) {
    this.phase = (this.phase + dt) % this.period;
    const sweep = Math.max(0, this.phase - (this.period - 2.6)) / 2.6;
    this.x = -80 + sweep * 1180;
    return this.active();
  }
  active() { return this.phase > this.period - 2.6; }
  secondsToGust() { return this.active() ? 0 : this.period - 2.6 - this.phase; }
  masks(x) { return this.active() && Math.abs(x - this.x) < 90; }
}
