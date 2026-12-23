/**
 * npm run ai:test — checks the key from .env, then measures accuracy and price with AI on.
 * Writes ai-report.txt (no key inside), which can be shared.
 */
import { writeFileSync } from "node:fs";
import Anthropic from "@anthropic-ai/sdk";
import { ClaudeAnalyzer } from "../analysis/ai.ts";
import { Engine } from "../analysis/engine.ts";
import { config } from "../config.ts";
import { HARD } from "../../test/fixtures/hard.ts";
import { HOLDOUT, type Item } from "../../test/fixtures/holdout.ts";
import { score } from "./holdout.ts";

/** Dollars per million tokens: input, output. Cache write 1.25x, cache read as listed. */
const PRICE: Record<string, { in: number; out: number; read: number }> = {
  "claude-haiku-5-5": { in: 0.1, out: 0.5, read: 0.01 },
  "claude-opus-5-5": { in: 4, out: 20, read: 0.2 },
};
const RUNS: { model: string; sets: [string, Item[]][] }[] = [
  { model: "claude-haiku-5-5", sets: [["Контрольный", HOLDOUT], ["Трудный", HARD]] },
  { model: "claude-opus-5-5", sets: [["Трудный", HARD]] },
];

const lines: string[] = [];
const say = (s = "") => { console.log(s); lines.push(s); };
const stop = (s: string): never => { console.error(`\n❌ ${s}`); process.exit(1); };

if (!config.aiEnabled) stop("Ключ не найден. Откройте файл .env и впишите ANTHROPIC_API_KEY=ваш_ключ (и проверьте, что KALKAN_AI не off).");

console.log("Проверяю ключ...");
try {
  await new ClaudeAnalyzer("claude-haiku-5-5").assess({ text: "Назовите код из СМС" }, "");
} catch (e) {
  if (e instanceof Anthropic.AuthenticationError) stop("Ключ не подходит. Скопируйте его целиком с platform.claude.com.");
  if (e instanceof Anthropic.PermissionDeniedError) stop("Доступ закрыт: ключ не имеет прав или сервис недоступен из вашей сети или страны.");
  if (e instanceof Anthropic.RateLimitError) stop("Слишком много запросов. Подождите минуту и запустите снова.");
  if (e instanceof Anthropic.APIConnectionError) stop("Нет связи с api.anthropic.com. Проверьте интернет.");
  stop(e instanceof Error ? e.message : String(e)); // e.g. "credit balance is too low"
}
console.log("Ключ работает. Замер идёт несколько минут...\n");

say(`Калкан: точность с ИИ, ${new Date().toISOString().slice(0, 10)}`);
for (const { model, sets } of RUNS) {
  const ai = new ClaudeAnalyzer(model);
  const engine = new Engine({ ai });
  say(`\n${model}`);
  for (const [name, items] of sets) {
    const { rows } = await score(items, engine);
    // A failed call falls back to rules; counting it as an AI answer would distort the result.
    const ok = rows.filter((r) => r.aiUsed);
    const n = (label: Item["label"]) => ok.filter((r) => r.label === label);
    const hit = (label: Item["label"]) => n(label).filter((r) => r.level !== "no_signs").length;
    say(`${name}: поймано ${hit("fraud")}/${n("fraud").length}, ложных тревог ${hit("legit")}/${n("legit").length}${ok.length < rows.length ? `, ИИ не ответил: ${rows.length - ok.length}` : ""}`);
    for (const r of ok) if ((r.label === "fraud") === (r.level === "no_signs")) say(`   ✗ ${r.label === "fraud" ? "пропуск" : "ложная тревога"}: ${r.text}`);
    const err = rows.find((r) => r.aiError)?.aiError;
    if (err) say(`   ошибка ИИ: ${err.slice(0, 200)}`);
  }
  const u = ai.usage, p = PRICE[model]!;
  const cost = (u.input * p.in + u.cacheWrite * p.in * 1.25 + u.cacheRead * p.read + u.output * p.out) / 1e6;
  if (u.calls) say(`Цена: $${cost.toFixed(3)} за ${u.calls} проверок, $${(cost / u.calls).toFixed(5)} за одну`);
}
writeFileSync("ai-report.txt", lines.join("\n") + "\n");
console.log("\n✅ Готово. Результат в файле ai-report.txt — пришлите его в чат.");
