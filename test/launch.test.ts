import { test } from "node:test";
import assert from "node:assert/strict";
import { saveToken } from "../src/cli/launch.ts";

test("saveToken replaces only the token line", () => {
  assert.equal(saveToken("# c\nTELEGRAM_BOT_TOKEN=\nKALKAN_AI=off\n", "1:a$&b"), "# c\nTELEGRAM_BOT_TOKEN=1:a$&b\nKALKAN_AI=off\n");
  assert.equal(saveToken("A=1\n", "1:x"), "TELEGRAM_BOT_TOKEN=1:x\nA=1\n");
});
