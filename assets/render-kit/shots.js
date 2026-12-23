// Renders single moments for quick checks: node shots.js 0.5 1.25 3.0  -> shots/t_0.500.jpg ...
// Env: CHROME=/path/to/chrome
const puppeteer = require('puppeteer-core');
const path = require('path'), fs = require('fs'), os = require('os');
const guess = { darwin: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  win32: 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe', linux: '/usr/bin/google-chrome' }[os.platform()];
(async () => {
  const browser = await puppeteer.launch({ executablePath: process.env.CHROME || guess, headless: 'new', args: ['--allow-file-access-from-files'] });
  const page = await browser.newPage();
  await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
  page.on('pageerror', e => console.log('PAGE ERROR', e.message));
  await page.goto('file://' + path.join(__dirname, 'index.html'), { waitUntil: 'networkidle0' });
  await page.evaluate(() => window.ready);
  fs.mkdirSync(path.join(__dirname, 'shots'), { recursive: true });
  for (const s of process.argv.slice(2)) {
    await page.evaluate(t => window.render(t), +s);
    await page.screenshot({ path: path.join(__dirname, 'shots', `t_${(+s).toFixed(3).padStart(7, '0')}.jpg`), type: 'jpeg', quality: 90 });
  }
  await browser.close();
})();
