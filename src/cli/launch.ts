/**
 * Friendly start for START.bat: asks for the bot token on the first run, checks it
 * with Telegram, saves it to .env, then runs the bot and explains errors in Russian.
 */
import { copyFileSync, existsSync, readFileSync, writeFileSync } from "node:fs";
import { createInterface } from "node:readline/promises";

const API = process.env.KALKAN_TG_API ?? "https://api.telegram.org";
const say = (s = "") => console.log(s);

type Check = { ok: true; username: string } | { ok: false; why: "token" | "network" };

export async function checkToken(token: string): Promise<Check> {
  try {
    const res = await fetch(`${API}/bot${token}/getMe`, { signal: AbortSignal.timeout(15_000) });
    const body = (await res.json()) as { ok: boolean; result?: { username: string } };
    if (body.ok && body.result) return { ok: true, username: body.result.username };
    return { ok: false, why: "token" };
  } catch {
    return { ok: false, why: "network" };
  }
}

export function saveToken(envText: string, token: string): string {
  const line = `TELEGRAM_BOT_TOKEN=${token}`;
  return /^TELEGRAM_BOT_TOKEN=.*$/m.test(envText) ? envText.replace(/^TELEGRAM_BOT_TOKEN=.*$/m, () => line) : `${line}\n${envText}`;
}

async function main() {
  const [major = 0, minor = 0] = process.versions.node.split(".").map(Number);
  if (major < 22 || (major === 22 && minor < 13)) {
    say(`Нужен Node.js 22.13 или новее, а у вас ${process.versions.node}. Скачайте новый на https://nodejs.org`);
    process.exit(1);
  }

  if (!existsSync(".env")) copyFileSync(".env.example", ".env");
  let token = /^TELEGRAM_BOT_TOKEN=(.*)$/m.exec(readFileSync(".env", "utf8"))?.[1]?.trim() ?? "";

  for (;;) {
    if (!token) {
      say("Нужен токен бота. В Telegram откройте @BotFather, отправьте /mybots,");
      say("выберите бота, затем API Token. Скопируйте токен и вставьте сюда (правая кнопка мыши).");
      const rl = createInterface({ input: process.stdin, output: process.stdout });
      token = (await rl.question("\nТокен: ")).trim();
      rl.close();
      if (!token) continue;
    }
    const res = await checkToken(token);
    if (res.ok) {
      writeFileSync(".env", saveToken(readFileSync(".env", "utf8"), token));
      say(`\nКалкан запускается: https://t.me/${res.username}`);
      say("Не закрывайте это окно: пока оно открыто, бот отвечает. Остановить: Ctrl+C.\n");
      break;
    }
    if (res.why === "network") {
      say("Нет связи с Telegram. Проверьте интернет. Пробую снова через 10 секунд...");
      await new Promise((r) => setTimeout(r, 10_000));
      continue;
    }
    say("\nTelegram не принял этот токен. Возможно, он скопирован не полностью или уже отозван.\n");
    token = "";
  }

  process.env.TELEGRAM_BOT_TOKEN = token;
  try {
    await import("../index.ts");
  } catch (err) {
    const msg = err instanceof Error ? err.message : String(err);
    if (/409/.test(msg)) say("\nБот уже запущен в другом окне или на другом компьютере. Закройте его там и запустите снова.");
    else say(`\nБот остановился: ${msg.replaceAll(token, "<токен>")}\nЗапустите START.bat ещё раз.`);
    process.exit(1);
  }
}

if (process.argv[1]?.endsWith("launch.ts")) await main();
