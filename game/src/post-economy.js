// The priced post decision, standing on signs in the scene.
export const POST_CHOICES = [
  { key: "1", verb: "BANK", letters: 6, seen: 0, dollars: 180, note: "safe" },
  { key: "2", verb: "CARRY", letters: 12, seen: 18, dollars: 360, note: "caught = lose all" },
  { key: "3", verb: "WAIT", letters: 0, seen: 0, dollars: -20, note: "gust toll" },
];
export const TOSS_PEBBLE_COST = 15;
export const SHAKE_PALM_COST = 10;
export function settle(choice, caught, spent = 0) {
  if (caught && choice.verb === "CARRY") return { dollars: 0, grade: "caught — lose all" };
  const dollars = choice.dollars - spent;
  return { dollars, grade: dollars >= 340 ? "S" : dollars >= 170 ? "A" : "B" };
}
