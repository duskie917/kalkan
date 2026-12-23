/** Accuracy on messages the rules were not written for: npm run eval:holdout [-- --show] */
import type { Verdict } from "../analysis/types.ts";
import { Engine } from "../analysis/engine.ts";
import { DEV } from "../../test/fixtures/dev.ts";
import { HARD } from "../../test/fixtures/hard.ts";
import { HOLDOUT, type Item } from "../../test/fixtures/holdout.ts";

export async function score(items: Item[], engine = new Engine()) {
  const rows: (Item & Verdict)[] = [];
  // Eight at a time, so the AI mode does not hit rate limits.
  for (let n = 0; n < items.length; n += 8) {
    rows.push(...(await Promise.all(items.slice(n, n + 8).map(async (i) => ({ ...i, ...(await engine.check({ text: i.text })) })))));
  }
  const part = (label: Item["label"], lang?: Item["lang"]) => rows.filter((r) => r.label === label && (!lang || r.lang === lang));
  const flagged = (rs: typeof rows) => rs.filter((r) => r.level !== "no_signs").length;
  return { rows, part, flagged };
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const all: Record<string, [string, Item[]]> = { dev: ["Рабочий набор", DEV], holdout: ["Контрольный", HOLDOUT], hard: ["Трудный", HARD] };
  const only = Object.keys(all).filter((k) => process.argv.includes(`--${k}`));
  const sets = (only.length ? only : ["holdout", "hard"]).map((k) => all[k]!);
  // --ai: same messages with the AI second opinion on (needs ANTHROPIC_API_KEY, costs money).
  let engine = new Engine();
  let analyzer: InstanceType<typeof import("../analysis/ai.ts").ClaudeAnalyzer> | undefined;
  if (process.argv.includes("--ai")) {
    const { ClaudeAnalyzer } = await import("../analysis/ai.ts");
    analyzer = new ClaudeAnalyzer(process.env.KALKAN_MODEL);
    engine = new Engine({ ai: analyzer, log: (m, e) => console.error(m, e instanceof Error ? e.message : e) });
  }
  for (const [name, items] of sets) {
    const { rows, part, flagged } = await score(items, engine);
    for (const lang of ["ru", "ky"] as const) {
      const fr = part("fraud", lang), le = part("legit", lang);
      if (fr.length + le.length) console.log(`${name}, ${lang}: поймано ${flagged(fr)}/${fr.length}, ложных тревог ${flagged(le)}/${le.length}`);
    }
    const failed = rows.filter((r) => r.aiError).length;
    if (failed) console.log(`${name}: ИИ не ответил на ${failed} из ${rows.length}`);
    if (process.argv.includes("--show"))
      for (const r of rows) if ((r.label === "fraud") === (r.level === "no_signs")) console.log("  ✗", r.label, r.lang, r.score, r.text);
  }
  if (analyzer) console.log("Токены:", JSON.stringify(analyzer.usage));
}
