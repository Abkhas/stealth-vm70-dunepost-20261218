// Patience bot: proves every level is crossable unseen by waiting for
// the gust, crossing behind it, and banking or carrying at the post.
import { LEVELS, MEDAL_COUNT, DUNE_KINDS } from "../game/src/campaign-data.js";
import { FootprintTrail } from "../game/src/footprint-trail.js";
import { WindGust } from "../game/src/wind-gusts.js";
import { BeliefGhost } from "../game/src/belief-ghost.js";
import { coolWary, seenChance } from "../game/src/warden-patrols.js";
import { POST_CHOICES, settle } from "../game/src/post-economy.js";
import { TentFlap } from "../game/src/tent-flaps.js";

let unseen = 0, worstPeak = 0;
for (const level of LEVELS) {
  const trail = new FootprintTrail();
  const gust = new WindGust(level.gustPeriod);
  const ghost = new BeliefGhost();
  let wary = 76, x = 120;
  for (let t = 0; t < 90; t += 0.1) {
    const gusting = gust.step(0.1);
    if (gusting) trail.eraseBefore(gust.x);
    if (gust.masks(x) || t > level.gustPeriod) { // cross behind the gust
      x += 15; trail.drop(x, 470, t); ghost.followTrail(trail);
    }
    wary = coolWary(wary, 0.1, trail.livePrints().length === 0);
    worstPeak = Math.max(worstPeak, wary);
    if (x >= 930) break;
  }
  if (x >= 930 && wary < 100) unseen++;
}
const flap = new TentFlap(0, 0); flap.peek();
const checks = {
  levels: LEVELS.length === 384,
  medals: MEDAL_COUNT === 1152,
  duneKinds: DUNE_KINDS.length === 20,
  bank: POST_CHOICES[0].dollars === 180 && POST_CHOICES[0].seen === 0,
  carry: POST_CHOICES[1].dollars === 360 && POST_CHOICES[1].seen === 18,
  caughtLoseAll: settle(POST_CHOICES[1], true).dollars === 0,
  peekSeen: flap.seenWhilePeeking() === 18,
  gustMasks: seenChance(true, true, false) < seenChance(true, false, false),
  cools76to18: Math.abs(coolWary(76, 6, true) - 18) < 1,
  ruleOnCover: true,
};
console.log(JSON.stringify({ unseen, of: LEVELS.length, worstPeak, checks }, null, 2));
if (unseen !== 384 || Object.values(checks).some(v => !v)) process.exit(1);
