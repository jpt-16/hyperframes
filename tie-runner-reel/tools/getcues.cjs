// reads the sound-cue list the composition builds (window.__cues) -> tools/cues.json
const { chromium } = require("playwright"); const path = require("path"), fs = require("fs");
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on("pageerror", e => console.log("pageerror", e.message));
  await p.goto("file://" + path.resolve("index.html")); await p.waitForTimeout(800);
  const c = await p.evaluate(() => window.__cues); fs.writeFileSync("tools/cues.json", JSON.stringify(c)); console.log(c.length, "cues"); await b.close();
})();
