/** Browser build of the engine for the site: rules only, no network and no AI. */
import { DONE_LABEL, mergeContext, parseContextNote } from "../analysis/context.ts";
import { Engine } from "../analysis/engine.ts";
import { formatPhone } from "../analysis/phones.ts";
import { schemeName } from "../analysis/schemes.ts";

const engine = new Engine();

Object.assign(globalThis, {
  Kalkan: {
    check: (input: Parameters<Engine["check"]>[0]) => engine.check(input),
    schemeName,
    formatPhone,
    mergeContext,
    parseContextNote,
    DONE_LABEL,
  },
});
