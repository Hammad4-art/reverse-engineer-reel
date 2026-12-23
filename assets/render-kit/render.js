// Renders index.html frame by frame with headless Chrome.
// Usage: node render.js [start_s] [end_s] [step_frames] [outdir]
// Env: CHROME=/path/to/chrome  FPS=30  SUB=7 (motion-blur samples)  P=o_ (file prefix)
// Setup once: npm i puppeteer-core
const puppeteer = require('puppeteer-core');
const path = require('path'), fs = require('fs'), os = require('os');
const [s0 = '0', s1 = '6', step = '1', out = 'out'] = process.argv.slice(2);
const guess = {
  darwin: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  win32: 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  linux: '/usr/bin/google-chrome',
}[os.platform()];
(async () => {
  const browser = await puppeteer.launch({ executablePath: process.env.CHROME || guess, headless: 'new',
    args: ['--allow-file-access-from-files', '--hide-scrollbars'] });
  const page = await browser.newPage();
  await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
  page.on('console', m => console.log('page:', m.text()));
  page.on('pageerror', e => { console.log('PAGE ERROR', e.message); process.exitCode = 1; });
  await page.goto('file://' + path.join(__dirname, 'index.html') + '?sub=' + (process.env.SUB || 7), { waitUntil: 'networkidle0' });
  await page.evaluate(() => window.ready);
  fs.mkdirSync(path.join(__dirname, out), { recursive: true });
  const FPS = +(process.env.FPS || 30), a = Math.round(+s0 * FPS), b = Math.round(+s1 * FPS), P = process.env.P || 'o_';
  for (let f = a; f < b; f += +step) {
    await page.evaluate(t => window.render(t), f / FPS);
    await page.screenshot({ path: path.join(__dirname, out, `${P}${String(f).padStart(4, '0')}.jpg`), type: 'jpeg', quality: 93 });
    if (f % 30 === 0) console.log('frame', f);
  }
  await browser.close();
})();
