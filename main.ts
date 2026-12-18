// THE DUNE POST — entrypoint. Guards hunt your footprints, not you;
// wind gusts erase the trail while SARA hunts the belief ghost.
import { DuneEngine } from "./game/src/dune-engine.js";
const canvas: HTMLCanvasElement = document.getElementById("game") as HTMLCanvasElement;
const ctx: CanvasRenderingContext2D = canvas.getContext("2d")!;
const engine = new DuneEngine(163);
addEventListener("keydown", (e: KeyboardEvent) => engine.key(e.key, true));
addEventListener("keyup", (e: KeyboardEvent) => engine.key(e.key, false));
let last = performance.now();
function frame(now: number): void {
  engine.step(Math.min(0.05, (now - last) / 1000));
  last = now;
  engine.draw(ctx);
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
