/** Accuracy on messages the rules were not written for: npm run eval:holdout [-- --show] */
import { Engine } from "../analysis/engine.ts";
import { DEV } from "../../test/fixtures/dev.ts";
import { HARD } from "../../test/fixtures/hard.ts";
import { HOLDOUT, type Item } from "../../test/fixtures/holdout.ts";

export async function score(items: Item[], engine = new Engine()) {
  const rows = await Promise.all(items.map(async (i) => ({ ...i, ...(await engine.check({ text: i.text })) })));
  const part = (label: Item["label"], lang?: Item["lang"]) => rows.filter((r) => r.label === label && (!lang || r.lang === lang));
  const flagged = (rs: typeof rows) => rs.filter((r) => r.level !== "no_signs").length;
  return { rows, part, flagged };
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const sets: [string, Item[]][] = process.argv.includes("--dev")
    ? [["Рабочий набор", DEV]]
    : [["Контрольный", HOLDOUT], ["Трудный", HARD]];
  // --ai: same messages with the AI second opinion on (needs ANTHROPIC_API_KEY, costs money).
  let engine = new Engine();
  if (process.argv.includes("--ai")) {
    const { ClaudeAnalyzer } = await import("../analysis/ai.ts");
    engine = new Engine({ ai: new ClaudeAnalyzer(), log: (m, e) => console.error(m, e instanceof Error ? e.message : e) });
  }
  for (const [name, items] of sets) {
    const { rows, part, flagged } = await score(items, engine);
    for (const lang of ["ru", "ky"] as const) {
      const fr = part("fraud", lang), le = part("legit", lang);
      if (fr.length + le.length) console.log(`${name}, ${lang}: поймано ${flagged(fr)}/${fr.length}, ложных тревог ${flagged(le)}/${le.length}`);
    }
    if (process.argv.includes("--show"))
      for (const r of rows) if ((r.label === "fraud") === (r.level === "no_signs")) console.log("  ✗", r.label, r.lang, r.score, r.text);
  }
}
