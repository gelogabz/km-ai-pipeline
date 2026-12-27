#!/usr/bin/env node
// Read the glossary's ES-module data files and print them as JSON on stdout.
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const root = resolve(
  process.argv[2] ?? join(import.meta.dirname, "../../../marketplaceglossary-prototype-gelobaring"),
);

async function load(file, key) {
  const mod = await import(pathToFileURL(join(root, file)).href);
  return mod[key];
}

const data = {
  terms: await load("data/terms.js", "terms"),
  learningPaths: await load("data/learning-paths.js", "learningPaths"),
  globalSequence: await load("data/learning-paths.js", "GLOBAL_SEQUENCE"),
  walkthroughs: await load("data/walkthroughs.js", "walkthroughs"),
  updates: await load("data/whats-new.js", "updates"),
  lastUpdated: await load("data/whats-new.js", "lastUpdated"),
  linkSections: await load("data/links.js", "linkSections"),
};

process.stdout.write(JSON.stringify(data));
