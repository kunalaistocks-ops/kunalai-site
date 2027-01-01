import { chromium } from "playwright";
import AxeBuilder from "@axe-core/playwright";
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const spec = JSON.parse(fs.readFileSync(path.join(root, "scripts/qc/pages.json"), "utf8"));
const outDir = path.join(root, "qc-output");
const shotDir = path.join(outDir, "screens");
fs.mkdirSync(shotDir, { recursive: true });

const report = [];
let failed = 0;

function mark(row, key, ok, detail = "") {
  row[key] = ok ? "pass" : "fail";
  if (!ok) {
    failed += 1;
    row.notes.push(`${key}: ${detail}`);
  }
}

const browser = await chromium.launch({ headless: true });
for (const pageSpec of spec.pages) {
  const row = { page: pageSpec.path, sections: 0, notes: [] };
  for (const width of spec.viewports) {
    const context = await browser.newContext({ viewport: { width, height: width === 390 ? 844 : 900 } });
    const page = await context.newPage();
    const consoleErrors = [];
    page.on("pageerror", (err) => consoleErrors.push(String(err)));
    page.on("console", (msg) => {
      if (msg.type() === "error") consoleErrors.push(msg.text());
    });
    const response = await page.goto(spec.base + pageSpec.path, { waitUntil: "networkidle", timeout: 45000 }).catch((err) => {
      row.notes.push(String(err));
      return null;
    });
    const statusOk = response && response.ok();
    if (width === 1280) mark(row, "load", Boolean(statusOk), response ? String(response.status()) : "no response");

    const metrics = await page.evaluate(() => {
      const sections = [...document.querySelectorAll("header, .ticker, main section, main .pagehead, main .reading, footer, main > *")];
      const overflow = document.documentElement.scrollWidth > window.innerWidth + 1;
      const images = [...document.images].filter((img) => img.offsetParent !== null || img.getClientRects().length);
      const broken = images.filter((img) => img.complete && img.naturalWidth === 0).map((img) => img.src);
      const fonts = document.fonts ? document.fonts.status : "unknown";
      const header = Boolean(document.querySelector("header.header .logo"));
      const footer = Boolean(document.querySelector("footer.footer"));
      return { sections: sections.length, overflow, broken, fonts, header, footer };
    });
    row.sections = Math.max(row.sections, metrics.sections);
    if (width === 1280) {
      mark(row, "chrome", metrics.header && metrics.footer, "header or footer missing");
      mark(row, "overflow", !metrics.overflow, "horizontal overflow");
      mark(row, "images", metrics.broken.length === 0, metrics.broken.slice(0, 3).join(", "));
      mark(row, "fonts", metrics.fonts === "loaded" || metrics.fonts === "unknown", metrics.fonts);
      mark(row, "console", consoleErrors.length === 0, consoleErrors.slice(0, 2).join(" | "));
    } else {
      if (metrics.overflow) mark(row, "overflow", false, "mobile overflow");
    }

    await page.evaluate(async () => {
      const pending = document.getAnimations().filter((anim) => anim.playState === "running" || anim.playState === "pending");
      await Promise.race([
        Promise.all(pending.map((anim) => anim.finished.catch(() => {}))),
        new Promise((resolve) => setTimeout(resolve, 1500)),
      ]);
    });
    const axe = await new AxeBuilder({ page }).analyze();
    const axeNote = axe.violations.map((v) => `${v.id} ${v.nodes[0]?.target?.join(" ") || ""}`.trim()).join(", ");
    if (width === 1280) mark(row, "axe", axe.violations.length === 0, axeNote);
    else if (axe.violations.length) mark(row, "axe", false, "mobile " + axeNote);

    const sections = page.locator("header.header, .ticker, main section, main .pagehead, footer.footer");
    const count = await sections.count();
    for (let i = 0; i < count; i += 1) {
      const file = path.join(shotDir, `${pageSpec.id}_${width}_${String(i + 1).padStart(2, "0")}.png`);
      await sections.nth(i).screenshot({ path: file }).catch(() => {});
    }
    await page.screenshot({ path: path.join(shotDir, `${pageSpec.id}_${width}_full.png`), fullPage: false });
    await context.close();
  }
  report.push(row);
  console.log(`${row.page} sections=${row.sections} ${row.notes.length ? "FAIL " + row.notes.join("; ") : "pass"}`);
}
await browser.close();

const lines = ["page,sections,load,chrome,overflow,images,fonts,console,axe,notes"];
for (const row of report) {
  lines.push([row.page, row.sections, row.load, row.chrome, row.overflow, row.images, row.fonts, row.console, row.axe, JSON.stringify(row.notes.join(" | "))].join(","));
}
fs.writeFileSync(path.join(outDir, "report.csv"), lines.join("\n") + "\n");
fs.writeFileSync(path.join(outDir, "report.json"), JSON.stringify(report, null, 2));
if (failed) {
  console.error(`QC failed: ${failed} checks`);
  process.exit(1);
}
console.log("QC page checks passed.");
