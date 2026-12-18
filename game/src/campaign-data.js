// THE DUNE POST campaign: 48 oases x 8 nights = 384 levels, 1,152 medals.
export const OASES = ["Salt Palm","Amber Well","First Dune","Night Caravan","Blue Tent","Date Grove",
"Wind Gate","Quiet Pool","Sand Ledger","Moon Post","Dry Ford","Palm Shadow","Ember Camp","Star Well",
"Low Dune","Fig Shade","Caravan Rest","White Sand","Oasis Bell","Dusk Market","Twin Palms","Hidden Spring",
"Stone Circle","Night Ferry","Amber Tent","Last Well","Sand Bridge","Palm Court","Quiet Dune","Date Post",
"Wind Ledger","Moon Pool","Dry Garden","Ember Well","Star Camp","Low Oasis","Fig Court","Caravan Gate",
"White Dune","Oasis Post","Dusk Well","Twin Wells","Hidden Grove","Stone Post","Night Garden","Amber Dune",
"Last Palm","Sand Court"];
export const NIGHTS = ["First Dark","Pale Moon","Wind Rising","Deep Night","Gust Hour","Star Fall","Cold Sand","Last Dark"];
export const DUNE_KINDS = ["crest","slipface","trough","ridge","bowl","saddle","spur","hollow","terrace","fan",
"corridor","knoll","scarp","plain","swale","peak","shoulder","gully","bench","dome"];
export function levelAt(index) {
  const oasis = OASES[Math.floor(index / 8) % 48];
  const night = NIGHTS[index % 8];
  return { index, oasis, night, kinds: DUNE_KINDS.slice(0, 4 + (index % 17)),
    par: 38 + (index % 23), gustPeriod: 7.2 - (index % 8) * 0.4,
    medals: ["unseen", "no toss", "under par"] };
}
export const LEVELS = Array.from({ length: 384 }, (_, i) => levelAt(i));
export const MEDAL_COUNT = LEVELS.reduce((n, l) => n + l.medals.length, 0);
