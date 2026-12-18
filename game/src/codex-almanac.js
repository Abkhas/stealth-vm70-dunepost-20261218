// The dune almanac: what the nights taught, kept as a readable codex.
export const CODEX = [
  "Guards hunt footprints, not you.",
  "Wind erases prints — cross behind the gust.",
  "A pebble drags the ghost where it lands.",
  "Shade cools wary; a dead trail cools it faster.",
  "Bank 6 safe, or carry 12 and risk it all.",
];
export function almanacLine(level) {
  return `${level.oasis} · ${level.night} · par 0:${String(level.par).padStart(2, "0")}`;
}
