/** Accuracy on messages the rules were not written for: npm run eval:holdout [-- --show] */
import { Engine } from "../analysis/engine.ts";
import { DEV } from "../../test/fixtures/dev.ts";
import { HOLDOUT, type Item } from "../../test/fixtures/holdout.ts";

export async function score(items: Item[], engine = new Engine()) {
  const rows = await Promise.all(items.map(async (i) => ({ ...i, ...(await engine.check({ text: i.text })) })));
  const part = (label: Item["label"], lang?: Item["lang"]) => rows.filter((r) => r.label === label && (!lang || r.lang === lang));
  const flagged = (rs: typeof rows) => rs.filter((r) => r.level !== "no_signs").length;
  return { rows, part, flagged };
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const { rows, part, flagged } = await score(process.argv.includes("--dev") ? DEV : HOLDOUT);
  for (const lang of ["ru", "ky"] as const) {
    const fr = part("fraud", lang), le = part("legit", lang);
    console.log(`${lang}: поймано ${flagged(fr)}/${fr.length}, ложных тревог ${flagged(le)}/${le.length}`);
  }
  if (process.argv.includes("--show")) for (const r of rows) if ((r.label === "fraud") === (r.level === "no_signs")) console.log(r.label, r.lang, r.level, r.score, r.text);
}
