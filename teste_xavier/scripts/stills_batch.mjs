// uso: node stills.mjs <serveUrl> <comp> <outdir> <scale> f1 f2 ...
import { renderStill, selectComposition, openBrowser } from "@remotion/renderer";
const [serveUrl, id, out, scale, ...frames] = process.argv.slice(2);
const browser = await openBrowser("chrome", { browserExecutable: "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome", chromiumOptions: { gl: "swangle" } });
const composition = await selectComposition({ serveUrl, id, puppeteerInstance: browser, chromiumOptions: { gl: "swangle" } });
for (const f of frames) {
  const t0 = Date.now();
  await renderStill({ composition, serveUrl, frame: Number(f), output: `${out}/${f}.png`, scale: Number(scale), puppeteerInstance: browser, chromiumOptions: { gl: "swangle" }, timeoutInMilliseconds: 300000 });
  console.log(f, ((Date.now() - t0) / 1000).toFixed(1) + "s");
}
await browser.close({ silent: true });
