import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { filterCommits } from "./release-commit-policy.mjs";

test("mantém commits convencionais e remove opt-outs e merges técnicos", () => {
  const accepted = [{ message: "fix: corrige" }, { message: "chore(deps): atualiza" }];
  const rejected = [
    { message: "feat: descarta [skip-cd]" },
    { message: "fix: descarta\n\n[skip-cd]" },
    { message: "Merge branch main" },
    { message: "merge origin/main" },
  ];
  assert.deepEqual(filterCommits([...accepted, ...rejected]), accepted);
});

test("dependências têm regra de release patch com Conventional Commits", () => {
  const config = JSON.parse(readFileSync(new URL("./releaserc.json", import.meta.url)));
  const [, options] = config.plugins[0];
  assert.equal(options.preset, "conventionalcommits");
  assert.deepEqual(options.releaseRules, [{ type: "chore", scope: "deps", release: "patch" }]);
});
