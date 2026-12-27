// Prints the boxes: lays out the six sides of each game in boxes/games.json and saves them as pictures.
// It also writes the list of games in index.html, which is what search engines and browsers without WebGL see.
//   npm install --no-save playwright && node art/boxes.mjs            all of them
//   node art/boxes.mjs deep-well                                      just one
import { readFileSync, writeFileSync, existsSync } from "node:fs";
import { createServer } from "node:http";
import { createRequire } from "node:module";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const site = join(dirname(fileURLToPath(import.meta.url)), "..");
const { chromium } = createRequire(import.meta.url)("playwright");
const games = JSON.parse(readFileSync(join(site, "boxes/games.json"), "utf8"));
const only = process.argv.slice(2);

for (const g of games) for (const f of ["cover.jpg", ...g.box.shots.map((_, i) => `shot-${i + 1}.jpg`)])
  if (!existsSync(join(site, "boxes", g.slug, f))) throw new Error(`boxes/${g.slug}/${f} is missing`);

const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const page = await browser.newPage({ viewport: { width: 1300, height: 1600 } });
for (const [i, g] of games.entries()) {
  if (only.length && !only.includes(g.slug)) continue;
  await page.goto(pathToFileURL(join(site, "art/box.html")).href);
  const wrong = await page.evaluate(async ([g, n]) => {
    await Promise.all([...document.fonts].map((f) => f.load()));
    fill(g, n);
    await Promise.all([...document.images].map((im) => im.decode()));
    // Nothing may run into the line of small print at the bottom of the back.
    const low = document.querySelector(".lower").getBoundingClientRect().bottom, legal = document.querySelector(".legal").getBoundingClientRect().top;
    return low > legal - 8 ? `the back is ${Math.ceil(low - legal + 8)} pixels too long; shorten the pitch or the features` : "";
  }, [g, i + 1]);
  if (wrong) throw new Error(`${g.slug}: ${wrong}`);
  for (const side of ["front", "back", "left", "right", "top", "bottom"]) {
    const png = await page.locator(`.${side}`).screenshot();
    // Chromium turns the picture into WebP, so nothing else has to be installed.
    // The shelf first shows a half-size copy, and gets the full one when somebody reaches for the box.
    for (const [part, name, quality] of [[1, side, .86], ...(side === "back" || side === "bottom" ? [] : [[2, `${side}-small`, .8]])]) {
      const webp = await page.evaluate(async ([b64, part, quality]) => {
        const im = await createImageBitmap(await (await fetch(`data:image/png;base64,${b64}`)).blob());
        const c = new OffscreenCanvas(im.width / part, im.height / part), g = c.getContext("2d"); g.imageSmoothingQuality = "high"; g.drawImage(im, 0, 0, c.width, c.height);
        const bytes = new Uint8Array(await (await c.convertToBlob({ type: "image/webp", quality })).arrayBuffer());
        let s = ""; for (const x of bytes) s += String.fromCharCode(x); return btoa(s);
      }, [png.toString("base64"), part, quality]);
      writeFileSync(join(site, "boxes", g.slug, `${name}.webp`), Buffer.from(webp, "base64"));
    }
  }
  console.log("printed", g.slug);
}
const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;");
const list = games.map((g) => `    <article class="game" id="${g.slug}">
      <img class="flat" src="boxes/${g.slug}/front-small.webp" width="600" height="750" loading="lazy" alt="">
      <h3>${esc(g.title)}</h3>
      <p>${esc(g.about)}</p>
      <a class="play" href="${esc(g.url)}">Play ${esc(g.title)}</a>
      <small>${esc(g.note)}</small>
    </article>`).join("\n");
const path = join(site, "index.html"), html = readFileSync(path, "utf8");
const open = "<!-- games: written by art/boxes.mjs -->", close = "<!-- /games -->", [from, to] = [html.indexOf(open), html.indexOf(close)];
if (from < 0 || to < from) throw new Error("index.html has lost the two comments that hold the list of games");
const next = `${html.slice(0, from)}${open}\n${list}\n    ${html.slice(to)}`;
if (next !== html) { writeFileSync(path, next); console.log("updated the list in index.html"); }

// A picture of the finished shelf, wide and tall. The page shows it while the real one loads.
const kinds = { js: "text/javascript", css: "text/css", html: "text/html", json: "application/json", webp: "image/webp", svg: "image/svg+xml" };
const server = createServer((q, a) => {
  const file = join(site, decodeURIComponent(new URL(q.url, "http://x").pathname).replace(/\/$/, "/index.html"));
  if (!file.startsWith(site) || !existsSync(file)) { a.writeHead(404); return a.end(); }
  a.writeHead(200, { "content-type": kinds[file.split(".").pop()] ?? "application/octet-stream" }); a.end(readFileSync(file));
}).listen(0, "127.0.0.1");
await new Promise((ok) => server.once("listening", ok));
const fit = {};
for (const [name, viewport, width, aspect, more] of [["wide", { width: 1280, height: 800 }, 1600, 1.55, 1.24], ["tall", { width: 390, height: 844 }, 960, .72, 1.14]]) {
  await page.setViewportSize(viewport);
  await page.goto(`http://127.0.0.1:${server.address().port}/`);
  await page.waitForSelector(".stage.ready", { timeout: 120000 });
  const made = await page.evaluate((a) => window.shelf.still(...a), [width, aspect, more]);
  writeFileSync(join(site, `img/shelf-${name}.webp`), Buffer.from(made.url.split(",")[1], "base64"));
  fit[name] = `${made.fit.toFixed(3)}; --${name}-over: ${made.over.toFixed(3)}`;
}
server.close(); await browser.close();
const page2 = readFileSync(path, "utf8"), fits = page2.replace(/--wide: .*?; --tall: .*?(?=")/, `--wide: ${fit.wide}; --tall: ${fit.tall}`);
if (fits !== page2) writeFileSync(path, fits);
console.log("took the picture of the shelf");
