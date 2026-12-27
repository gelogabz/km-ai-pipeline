// Render bettergov.ph guide pages to text for the snapshot.
//
// The site is a client-rendered React app, so a plain fetch returns an empty
// shell. Adapted from bootdev-projs/ai-bot/tools/render_guides.cjs.
const { chromium } = require("playwright");
const fs = require("fs");
const path = require("path");

const root = path.resolve(__dirname, "..");
const listPath = process.argv[2] || path.join(root, "data", "guides.txt");
const outPath = process.argv[3] || path.join(root, "data", "snapshots", "guides.json");

const urls = fs
  .readFileSync(listPath, "utf8")
  .split("\n")
  .map((line) => line.trim())
  .filter(Boolean);

const clean = (text) =>
  text
    .replace(/[ \t]+\n/g, "\n")
    .replace(/\n{3,}/g, "\n\n")
    .replace(/□/g, "-")
    .trim();

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 900 } });
  const docs = [];
  for (const url of urls) {
    try {
      await page.goto(url, { waitUntil: "networkidle", timeout: 45000 });
      await page.waitForTimeout(1500);
      const title = await page.title();
      const heading = await page.evaluate(() => document.querySelector("h1")?.innerText || "");
      const main = await page.evaluate(() => {
        const node = document.querySelector("main") || document.querySelector("article") || document.body;
        return node.innerText;
      });
      const slug = url.replace(/\/$/, "").split("/").pop();
      docs.push({ url, slug, title: heading || title, text: clean(main) });
      console.log(`ok  ${url}  (${main.length} chars)`);
    } catch (error) {
      console.log(`skip ${url}: ${error.message}`);
    }
  }
  fs.mkdirSync(path.dirname(outPath), { recursive: true });
  const temp = `${outPath}.tmp`;
  fs.writeFileSync(temp, JSON.stringify(docs, null, 1));
  fs.renameSync(temp, outPath);
  console.log(`\nwrote ${docs.length} guides to ${outPath}`);
  await browser.close();
})();
