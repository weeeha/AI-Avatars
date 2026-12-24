const assert = require('node:assert/strict');

module.exports = async function checkPack(page, origin) {
  await page.goto(origin + '/');
  await page.getByRole('link', {name: 'Creepy AI Faces Pack'}).click();
  const pack = page.url();
  assert.equal(pack, origin + '/creepy.html');
  const entries = page.locator('main a');
  assert.equal(await entries.count(), 5);
  assert.equal(await page.locator('nav img').evaluateAll(images =>
    images.filter(image => image.naturalWidth > 0).length), 4);

  for (const [index, expected] of ['third-eye', 'open-skeleton', 'fragment', 'oracle', 'both'].entries()) {
    await entries.nth(index).click();
    if (expected === 'open-skeleton') {
      await page.selectOption('#activity', 'thinking');
      await page.waitForFunction(() => document.querySelector('#live-face').src.endsWith('/thinking.mp4'));
    } else if (expected === 'oracle') {
      await page.waitForSelector('#oracle-canvas[data-ready="true"]');
    } else {
      await page.waitForSelector('.fragment-stage canvas:visible[data-ready="true"]');
      const visible = await page.locator('.fragment-stage figure:visible').evaluateAll(items => items.map(el => el.id));
      assert.deepEqual(visible, expected === 'both' ? ['fragment', 'third-eye'] : [expected]);
      await page.selectOption('#fragment-mode', 'thinking');
      await page.waitForSelector('.fragment-stage canvas:visible[data-state="thinking"]');
    }
    await page.locator('.page-nav a').click();
    assert.equal(page.url(), pack);
  }
};
