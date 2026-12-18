// THE DUNE POST engine. One rule: guards hunt your footprints, not you.
// Wind gusts erase the trail; cross behind the gust, hide in tent shade,
// toss a pebble to drag the belief ghost, then BANK 6 or CARRY 12.
import { LEVELS } from "./campaign-data.js";
import { FootprintTrail } from "./footprint-trail.js";
import { WindGust } from "./wind-gusts.js";
import { BeliefGhost } from "./belief-ghost.js";
import { WARDENS, coolWary, seenChance } from "./warden-patrols.js";
import { POST_CHOICES, TOSS_PEBBLE_COST, settle } from "./post-economy.js";
import { TentFlap, inShade } from "./tent-flaps.js";

export class DuneEngine {
  constructor(levelIndex = 163) {
    this.level = LEVELS[levelIndex % 384];
    this.player = { x: 120, y: 470, satchel: false, letters: 0 };
    this.sara = { x: 800, y: 190, angle: 2.45, wary: 76 };
    this.trail = new FootprintTrail();
    this.gust = new WindGust(this.level.gustPeriod);
    this.ghost = new BeliefGhost();
    this.flap = new TentFlap(430, 430);
    this.palms = [{ x: 250, y: 330 }, { x: 650, y: 360 }, { x: 900, y: 430 }];
    this.keys = {}; this.time = 0; this.spent = 0; this.state = "play";
    this.message = "Lift the satchel. Guards hunt your footprints, not you.";
    this.dropTimer = 0;
  }
  key(k, down) {
    this.keys[k.toLowerCase()] = down;
    if (!down) return;
    if (k === "e" || k === "E") this.flap.peek();
    if (k === "t" || k === "T") this.tossPebble();
    const choice = POST_CHOICES.find(c => c.key === k);
    if (choice && this.player.satchel) this.post(choice);
  }
  tossPebble() {
    this.spent += TOSS_PEBBLE_COST;
    this.ghost.draggedTo(this.player.x - 260, this.player.y - 120);
    this.sara.wary = Math.min(96, this.sara.wary + 8);
    this.message = "Pebble lands — SARA hunts the ghost there. -$15";
  }
  post(choice) {
    const caught = this.sara.wary >= 100;
    const result = settle(choice, caught, this.spent);
    this.state = "done";
    this.message = `${choice.verb} ${choice.letters} letters · $${result.dollars} · grade ${result.grade}`;
  }
  step(dt) {
    if (this.state !== "play") return;
    this.time += dt;
    const tiptoe = this.keys["shift"];
    const speed = tiptoe ? 70 : 150;
    let moved = false;
    if (this.keys["a"] || this.keys["arrowleft"]) { this.player.x -= speed * dt; moved = true; }
    if (this.keys["d"] || this.keys["arrowright"]) { this.player.x += speed * dt; moved = true; }
    if (this.keys["w"] || this.keys["arrowup"]) { this.player.y -= speed * dt; moved = true; }
    if (this.keys["s"] || this.keys["arrowdown"]) { this.player.y += speed * dt; moved = true; }
    this.player.x = Math.max(30, Math.min(990, this.player.x));
    this.player.y = Math.max(150, Math.min(540, this.player.y));
    if (!this.player.satchel && Math.hypot(this.player.x - 150, this.player.y - 380) < 46) {
      this.player.satchel = true; this.player.letters = 12;
      this.message = "Satchel lifted: 12 letters. BANK 6 safe or CARRY 12 past SARA.";
    }
    this.dropTimer -= dt;
    if (moved && this.dropTimer <= 0) {
      this.trail.drop(this.player.x, this.player.y + 24, this.time);
      this.dropTimer = tiptoe ? 0.5 : 0.28;
      if (this.ghost.source === "prints") this.ghost.followTrail(this.trail);
    }
    const gusting = this.gust.step(dt);
    if (gusting) this.trail.eraseBefore(this.gust.x);
    this.flap.step(dt);
    const dx = this.ghost.x - this.sara.x, dy = this.ghost.y - this.sara.y;
    if (dx || dy) this.sara.angle = Math.atan2(dy, dx);
    const hidden = inShade(this.player.x, this.player.y, this.palms) || this.gust.masks(this.player.x);
    const seen = seenChance(this.player.letters > 6, this.gust.masks(this.player.x), tiptoe);
    if (!hidden && moved && !tiptoe) this.sara.wary = Math.min(100, this.sara.wary + dt * (4 + seen / 4));
    else this.sara.wary = coolWary(this.sara.wary, dt, this.trail.livePrints().length === 0);
    if (this.sara.wary >= 100) { this.state = "done"; this.message = "Caught — the trail led SARA to you. Lose all."; }
    if (this.player.x > 930 && this.player.satchel) this.post(POST_CHOICES[1]);
  }
  draw(ctx) {
    ctx.fillStyle = "#f2d8a7"; ctx.fillRect(0, 0, 1024, 640);
    ctx.fillStyle = "#2b2a55"; ctx.fillRect(0, 0, 1024, 54);
    ctx.fillStyle = "#fff6e0"; ctx.font = "bold 25px sans-serif";
    ctx.fillText("THE DUNE POST", 16, 36);
    ctx.font = "bold 20px sans-serif";
    ctx.fillText("Guards hunt your footprints, not you. Wind erases them.", 16, 88);
    ctx.fillStyle = "#e8c88f";
    for (const [x, y, r] of [[180, 560, 340], [700, 590, 420], [480, 300, 300]]) {
      ctx.beginPath(); ctx.ellipse(x, y, r, 70, 0, 0, 7); ctx.fill();
    }
    if (this.gust.active()) {
      ctx.fillStyle = "rgba(255,252,240,0.55)";
      ctx.fillRect(this.gust.x - 70, 110, 140, 440);
    }
    for (const p of this.trail.prints) {
      ctx.fillStyle = p.erased ? "#e3c491" : "#6b4423";
      ctx.beginPath(); ctx.ellipse(p.x, p.y, 10, 5, 0.4, 0, 7); ctx.fill();
    }
    // SARA's one hero cone, aimed at the belief ghost
    ctx.fillStyle = "rgba(220,38,38,0.45)";
    ctx.beginPath(); ctx.moveTo(this.sara.x, this.sara.y);
    ctx.arc(this.sara.x, this.sara.y, 360, this.sara.angle - 0.42, this.sara.angle + 0.42);
    ctx.closePath(); ctx.fill();
    ctx.strokeStyle = "#b91c1c"; ctx.setLineDash([6, 6]);
    ctx.beginPath(); ctx.ellipse(this.ghost.x, this.ghost.y, 28, 40, 0, 0, 7); ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = "#b91c1c"; ctx.font = "bold 30px sans-serif";
    ctx.fillText("?", this.ghost.x - 8, this.ghost.y + 10);
    for (const palm of this.palms) {
      ctx.strokeStyle = "#7a5230"; ctx.lineWidth = 9;
      ctx.beginPath(); ctx.moveTo(palm.x, palm.y + 60); ctx.lineTo(palm.x + 8, palm.y - 50); ctx.stroke();
      ctx.strokeStyle = "#2e7d4f"; ctx.lineWidth = 7;
      for (let i = 0; i < 6; i++) {
        const a = -0.4 - i * 0.45;
        ctx.beginPath(); ctx.moveTo(palm.x + 8, palm.y - 50);
        ctx.quadraticCurveTo(palm.x + 8 + Math.cos(a) * 60, palm.y - 50 + Math.sin(a) * 60,
          palm.x + 8 + Math.cos(a) * 95, palm.y - 20 + Math.sin(a) * 70); ctx.stroke();
      }
    }
    const person = (x, y, coat, label) => {
      ctx.fillStyle = coat; ctx.beginPath();
      ctx.moveTo(x - 22, y + 46); ctx.lineTo(x - 14, y - 8); ctx.lineTo(x + 14, y - 8);
      ctx.lineTo(x + 22, y + 46); ctx.closePath(); ctx.fill();
      ctx.fillStyle = "#f4c296"; ctx.beginPath(); ctx.arc(x, y - 26, 17, 0, 7); ctx.fill();
      ctx.fillStyle = "#2b2a55"; ctx.font = "bold 15px sans-serif"; ctx.fillText(label, x - 30, y - 52);
    };
    person(this.sara.x, this.sara.y, "#c0272d", `SARA ${Math.round(this.sara.wary)}%`);
    person(300, 240, "#31572c", "OMAR 34%");
    person(560, 210, "#6d4c9f", "LINA hears steps");
    person(720, 500, "#8a5a2b", "YUSUF 28%");
    person(this.player.x, this.player.y, "#0e7c86", "YOU");
    ctx.fillStyle = "#1d7a4c"; ctx.fillRect(936, 330, 72, 120);
    ctx.fillStyle = "#fff"; ctx.font = "bold 24px sans-serif"; ctx.fillText("EXIT", 944, 380);
    ctx.fillStyle = "#c0272d"; ctx.fillRect(96, 330, 64, 96);
    ctx.fillStyle = "#fff"; ctx.font = "bold 18px sans-serif"; ctx.fillText("POST", 104, 386);
    ctx.fillStyle = "#2b2a55"; ctx.fillRect(0, 566, 1024, 74);
    ctx.fillStyle = "#fff6e0"; ctx.font = "bold 19px sans-serif";
    ctx.fillText(this.message, 18, 596);
    ctx.fillStyle = "#ffc53d"; ctx.font = "bold 17px sans-serif";
    ctx.fillText("48 OASES x 8 NIGHTS = 384 LEVELS · 1,152 MEDALS · 1 BANK 6 $180 · 2 CARRY 12 $360 · 3 WAIT -$20 · T toss -$15 · E peek", 18, 624);
  }
}
export { WARDENS };
