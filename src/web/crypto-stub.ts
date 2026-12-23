/** The site checks text only and never hashes files, so node:crypto is left out of the bundle. */
export function createHash(): never {
  throw new Error("File hashing is not available in the browser build");
}
