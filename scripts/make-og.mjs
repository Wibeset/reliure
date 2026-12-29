#!/usr/bin/env node
/* The share image (og:image) of every page but the three home pages: assets/og/<path of the page>.jpg, 1200 × 630.

- a reading order or a trope: its books in a pile, in order, from the page's own JSON-LD
- any other page: its heading, and the phone on the screen that suits it, in the page's language

Drives the installed Google Chrome, no package needed. Run after make-pages.py and before finish.py, which points
each page to its image and checks that none is missing or shared:

    node scripts/make-og.mjs                 every page
    node scripts/make-og.mjs dune fr/tropes  only the pages whose path contains one of these
*/
import { spawn } from "node:child_process";
import { createServer } from "node:http";
import { mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, extname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const CHROME = process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const TABS = 4;
const HOMES = new Set(["", "fr/", "es/"]);

const T = {
  en: { order: "Reading order", trope: "Book trope", app: "Book tracker & reading journal", compare: "Compare reading apps",
        orderSub: "The books, in order", tropeSub: "What it means, and the books to read", free: "Free. No account, no ads, no subscription." },
  fr: { order: "Ordre de lecture", trope: "Trope littéraire", app: "Suivi et journal de lecture", compare: "Comparer les apps de lecture",
        orderSub: "Les livres, dans l’ordre", tropeSub: "Sa définition, et les livres à lire", free: "Gratuit. Sans compte, sans pub, sans abonnement." },
  es: { order: "Orden de lectura", trope: "Tropo literario", app: "Registro y diario de lectura", compare: "Comparar apps de lectura",
        orderSub: "Los libros, en orden", tropeSub: "Qué significa y qué libros leer", free: "Gratis. Sin cuenta, sin anuncios, sin suscripción." },
};
// The screen on the phone, by the page's English path.
const SCREEN = {
  "alternatives/": "home", "goodreads-alternative/": "bookcase", "storygraph-alternative/": "statistics",
  "hardcover-alternative/": "series", "fable-alternative/": "tropes", "bookly-alternative/": "update",
  "basmo-alternative/": "milestones", "bookmory-alternative/": "year", "bookbuddy-alternative/": "bookcase",
  "book-tracker-alternative/": "home", "bookshelf-alternative/": "nextread", "booktok-tracker/": "spice",
  "reading-timer/": "update", "free-reading-tracker/": "home", "reading-journal-app/": "year", "goodreads-export/": "bookcase",
  "reading-tracker-without-account/": "statistics", "reading-challenge-2027/": "milestones", "whats-new/": "nextread",
  "support/": "update", "privacy/": "home",
};
const SPINES = ["#33506f", "#6b3f58", "#7a5a2c", "#2f6157", "#574a86", "#7d4337", "#3f6a80", "#5f6433"];

const esc = (s) => s.replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`);
const plain = (s) => s.replace(/<[^>]+>/g, "").replace(/&nbsp;/g, "\u00a0").replace(/&#x27;|&#39;/g, "'").replace(/&quot;/g, '"').replace(/&amp;/g, "&").trim();
const hash = (s) => [...s].reduce((h, c) => (h * 31 + c.charCodeAt(0)) >>> 0, 7);

function pages() {
  const out = [];
  const walk = (dir) => {
    for (const d of readdirSync(join(ROOT, dir), { withFileTypes: true })) {
      if (d.isDirectory() && !(dir === "" && (/^[._]/.test(d.name) || ["assets", "scripts", "node_modules"].includes(d.name)))) walk(`${dir}${d.name}/`);
      else if (d.name === "index.html" && !HOMES.has(dir)) out.push(dir);
    }
  };
  walk("");
  return out.sort();
}

function describe(here) {
  const text = readFileSync(join(ROOT, here, "index.html"), "utf8");
  const lang = /^(fr|es)\//.exec(here)?.[1] || "en";
  const en = /hreflang="en" href="https:\/\/reliure\.me\/([^"]*)"/.exec(text)?.[1] ?? here;
  const h1 = plain(/<h1[^>]*>([\s\S]*?)<\/h1>/.exec(text)[1]);
  const graph = [...text.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)]
    .flatMap((m) => { const d = JSON.parse(m[1]); return d["@graph"] || [d]; });
  const main = graph.find((n) => n.mainEntity?.["@type"] === "ItemList");
  const t = T[lang];
  const kind = en.startsWith("reading-order/") ? "order" : en.startsWith("tropes/") ? "trope" : null;
  if (kind) {
    const items = main.mainEntity.itemListElement;
    const hub = !items[0].item;
    const books = hub ? items.slice(0, 9).map((i) => ({ name: i.name })) :
      items.map((i) => ({ name: i.item.name, by: kind === "trope" ? i.item.author.name : i.item.datePublished }));
    if (hub && kind === "order") // the names of the series rather than "… reading order"
      books.forEach((b, i) => {
        const p = items[i].url.replace("https://reliure.me/", "");
        b.name = describe(p).title;
      });
    return { here, lang, eyebrow: t[kind], title: hub ? h1 : main.about.name,
             sub: hub ? t.free : kind === "order" ? main.about.author.name : t.tropeSub, sub2: !hub && kind === "order" ? t.orderSub : "",
             books, numbered: kind === "order" && !hub };
  }
  if (!SCREEN[en]) throw new Error(`No screen for ${here}: add ${en} to SCREEN in make-og.mjs`);
  return { here, lang, eyebrow: /alternative/.test(en) ? t.compare : t.app, title: h1, sub: t.free, sub2: "", screen: SCREEN[en] };
}

function render(p) {
  const h = hash(p.here.replace(/^(fr|es)\//, "").split("/").at(-2));
  let side;
  if (p.books) {
    const n = p.books.length, each = Math.min(78, Math.floor(530 / n));
    side = `<div class="pile">` + p.books.map((b, i) => {
      const seed = hash(b.name + i), color = SPINES[(h + i * 3) % SPINES.length];
      return `<div class="book" style="height:${each - 3}px;margin:0 ${seed % 26}px 3px ${(seed >> 5) % 26}px;background-color:${color};font-size:${Math.min(25, each * 0.52)}px">`
        + (p.numbered ? `<i>${i + 1}</i>` : "") + `<b>${esc(b.name)}</b>` + (b.by && each > 32 ? `<small>${esc(b.by)}</small>` : "") + `</div>`;
    }).join("") + `</div>`;
  } else side = `<div class="og-phone"><img src="/assets/screens/${p.lang}/${p.screen}-dark.webp"></div>`;
  const glow = SPINES[h % SPINES.length], glow2 = SPINES[(h + 3) % SPINES.length];
  return `<!doctype html><html lang="${p.lang}"><meta charset="utf-8"><link rel="stylesheet" href="/assets/style.min.css"><style>
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1200px;height:630px;overflow:hidden;background:#0a0a0b}
body::before,body::after{display:none!important}
.og{position:relative;width:1200px;height:630px;overflow:hidden;background:radial-gradient(520px 420px at 78% 38%,${glow}99,transparent),radial-gradient(420px 360px at 98% 92%,${glow2}77,transparent),#0a0a0b}
.words{position:absolute;left:72px;top:64px;width:536px;height:502px;display:flex;flex-direction:column}
.brand{display:flex;align-items:center;gap:14px;font:400 30px var(--serif);color:#fff}
.brand img{width:52px;height:52px}
.mid{flex:1;min-height:0;display:flex;flex-direction:column;justify-content:center;padding:26px 0}
.eyebrow{font:400 18px var(--sans);letter-spacing:.14em;text-transform:uppercase;color:#a9a9b4;margin-bottom:18px}
h1{font:400 68px/1.16 var(--serif);color:#fff;letter-spacing:0;text-wrap:balance}
.sub{font:400 23px/1.4 var(--sans);color:#c4c4cc;margin-top:24px;text-wrap:balance}
.sub span{color:#9a9aa6;display:block}
.url{font:400 21px var(--sans);color:#9a9aa6}
.pile{position:absolute;right:52px;top:0;width:500px;height:630px;display:flex;flex-direction:column;justify-content:center}
.book{display:flex;align-items:center;gap:.7em;padding:0 20px;border-radius:5px 3px 3px 5px;color:#fff;font-family:var(--serif);box-shadow:0 5px 12px #0007;background-image:linear-gradient(#ffffff2b,#fff0 22%,#0000 65%,#0005),linear-gradient(90deg,#0000 9px,#ffffff30 9px 11px,#0000 11px calc(100% - 11px),#ffffff30 calc(100% - 11px) calc(100% - 9px),#0000 calc(100% - 9px))}
.book i{font-style:normal;opacity:.75;min-width:1.1em}
.book b{font-weight:400;flex:1;min-width:0;white-space:nowrap;line-height:1.2}
.book small{font:400 .62em var(--sans);opacity:.85;white-space:nowrap}
.og-phone{position:absolute;right:92px;top:56px;width:340px;border:11px solid #17171a;border-radius:54px;overflow:hidden;box-shadow:0 0 0 2px #55555e,0 30px 80px #000a;background:#000}
.og-phone img{display:block;width:100%;height:auto}
</style><div class="og"><div class="words"><div class="brand"><img src="/assets/icon-dark.png">Reliure</div>
<div class="mid"><p class="eyebrow">${esc(p.eyebrow)}</p><h1>${esc(p.title)}</h1><p class="sub">${esc(p.sub)}${p.sub2 ? `<span>${esc(p.sub2)}</span>` : ""}</p></div>
<p class="url">reliure.me</p></div>${side}</div>`;
}

// In the page, once laid out: shrink what doesn't fit, wait for the font, and report anything missing or still cut off.
const FIT = `(async () => {
  await document.fonts.load('20px "Headland One"');
  const h1 = document.querySelector("h1"), mid = document.querySelector(".mid");
  const over = () => h1.scrollWidth > h1.clientWidth || h1.offsetHeight > 240 || mid.scrollHeight > mid.clientHeight;
  for (let s = 68; s > 34 && over(); s -= 2) h1.style.fontSize = s + "px";
  const bad = over() ? ["title"] : [];
  if ([...document.images].some((i) => !i.naturalWidth)) bad.push("image");
  for (const b of document.querySelectorAll(".book b")) {
    const wide = () => b.scrollWidth > b.clientWidth;
    for (let s = parseFloat(getComputedStyle(b).fontSize); s > 12 && wide(); s -= .5) b.style.fontSize = s + "px";
    if (parseFloat(getComputedStyle(b).fontSize) < 17 && b.parentNode.clientHeight > 44) { // a long title: on two lines
      b.style.whiteSpace = "normal";
      const tall = () => wide() || b.scrollHeight > b.parentNode.clientHeight - 6;
      for (let s = 21; s > 12; s -= .5) { b.style.fontSize = s + "px"; if (!tall()) break; }
      if (tall()) bad.push(b.textContent);
    } else if (wide()) bad.push(b.textContent);
  }
  if (!document.fonts.check('20px "Headland One"')) bad.push("font");
  return bad;
})()`;

const TYPES = { ".css": "text/css", ".woff2": "font/woff2", ".webp": "image/webp", ".png": "image/png" };

async function main() {
  const only = process.argv.slice(2);
  const jobs = pages().filter((p) => !only.length || only.some((o) => p.includes(o))).map(describe);
  const total = jobs.length, byPath = new Map(jobs.map((j) => ["/og/" + j.here, j]));
  const server = createServer((req, res) => {
    const path = decodeURIComponent(new URL(req.url, "http://x").pathname);
    try {
      const job = byPath.get(path);
      if (!job && !path.startsWith("/assets/")) throw 0;
      res.setHeader("content-type", job ? "text/html" : TYPES[extname(path)] || "application/octet-stream");
      res.end(job ? render(job) : readFileSync(join(ROOT, path)));
    } catch { res.statusCode = 404; res.end(); }
  });
  await new Promise((r) => server.listen(0, "127.0.0.1", r));
  const base = `http://127.0.0.1:${server.address().port}/og/`;
  const profile = mkdtempSync(join(tmpdir(), "reliure-og-"));
  const chrome = spawn(CHROME, ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${profile}`, "--no-first-run",
    "--disable-extensions", "--disable-renderer-backgrounding", "--disable-backgrounding-occluded-windows", "--disable-background-networking", "--disable-component-update", "--hide-scrollbars", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
  const problems = [];
  try {
    const ws = new WebSocket(await new Promise((ok, no) => {
      let log = "";
      chrome.stderr.on("data", (d) => { const m = /listening on (ws:\S+)/.exec(log += d); if (m) ok(m[1]); });
      chrome.on("error", no);
      chrome.on("exit", () => no(new Error("Chrome stopped: " + log)));
    }));
    await new Promise((r) => (ws.onopen = r));
    let id = 0;
    const waiting = new Map(), loaded = new Map();
    ws.onmessage = ({ data }) => {
      const m = JSON.parse(data);
      if (m.id) { const [ok, no] = waiting.get(m.id); waiting.delete(m.id); m.error ? no(new Error(m.error.message)) : ok(m.result); }
      else if (m.method === "Page.loadEventFired") loaded.get(m.sessionId)?.();
    };
    const send = (method, params = {}, sessionId) => new Promise((ok, no) => {
      const n = ++id, late = setTimeout(() => no(new Error(`${method}: no answer after 20 s`)), 20000);
      waiting.set(n, [(r) => { clearTimeout(late); ok(r); }, (e) => { clearTimeout(late); no(e); }]);
      ws.send(JSON.stringify({ id: n, method, params, sessionId }));
    });
    await Promise.all(Array.from({ length: TABS }, async () => {
      const { targetId } = await send("Target.createTarget", { url: "about:blank", newWindow: true }); // a tab behind another isn't painted
      const { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });
      await send("Page.enable", {}, sessionId);
      await send("Emulation.setFocusEmulationEnabled", { enabled: true }, sessionId);
      await send("Emulation.setDeviceMetricsOverride", { width: 1200, height: 630, deviceScaleFactor: 1, mobile: false }, sessionId);
      for (let job; (job = jobs.shift());) {
        const done = new Promise((r) => loaded.set(sessionId, r));
        await send("Page.navigate", { url: base + job.here }, sessionId);
        await Promise.race([done, new Promise((_, no) => setTimeout(no, 20000, new Error(`${job.here}: not loaded after 20 s`)).unref())]);
        const fit = await send("Runtime.evaluate", { expression: FIT, awaitPromise: true, returnByValue: true }, sessionId);
        if (fit.exceptionDetails) throw new Error(`${job.here}: ${fit.exceptionDetails.exception?.description}`);
        for (const b of fit.result.value) problems.push(`${job.here}: doesn't fit: ${b}`);
        const { data } = await send("Page.captureScreenshot", { format: "jpeg", quality: 86 }, sessionId);
        const file = join(ROOT, "assets/og", job.here.slice(0, -1) + ".jpg");
        mkdirSync(dirname(file), { recursive: true });
        writeFileSync(file, Buffer.from(data, "base64"));
      }
    }));
    ws.close();
  } finally {
    chrome.removeAllListeners("exit");
    const gone = new Promise((r) => chrome.once("exit", r));
    if (chrome.exitCode === null) { chrome.kill(); await gone; }
    server.close();
    rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
  }
  console.log(`${total} images in assets/og`);
  for (const p of problems) console.log("!", p);
  if (problems.length) process.exitCode = 1;
}

await main().catch((err) => { console.error(err.message); process.exit(1); });
