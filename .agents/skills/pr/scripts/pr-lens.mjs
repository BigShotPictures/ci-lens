#!/usr/bin/env node
import { execFileSync } from "node:child_process";
import { copyFileSync, readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";

const CLI = "@coldtea/pr-lens-cli@0.15.1";

class Stop extends Error {}

const lens = (...args) =>
  execFileSync("npx", ["-y", CLI, ...args], { stdio: "inherit" });

function render(graphPath) {
  const graph = resolve(graphPath);
  const dir = dirname(graph);
  const out = join(dir, "out");
  lens("validate", graph);
  lens("render", graph, "--theme", "dark", "-o", out);

  const manifest = JSON.parse(readFileSync(join(out, "manifest.json"), "utf8"));
  const still = manifest.assets.find(
    (asset) => asset.lens === "architecture" && asset.theme === "dark"
  );
  if (!still) {
    throw new Stop('Add "architecture" to `lenses`.');
  }
  if (still.animated) {
    throw new Stop("Remove `animated` from every edge.");
  }
  copyFileSync(join(out, still.path), join(dir, "still-dark.svg"));
  process.stdout.write(`Wrote still-dark.svg in ${dir}\n`);
}

const [command, file] = process.argv.slice(2);
try {
  if (command !== "render" || !file) {
    throw new Stop("Usage: pr-lens.mjs render <graph.json>");
  }
  render(file);
} catch (error) {
  if (error instanceof Stop) {
    process.stderr.write(`${error.message}\n`);
  } else if (error.status === undefined) {
    throw error;
  }
  process.exit(1);
}
