const { chromium } = require('playwright');
const [,, file, out] = process.argv;
(async () => {
  const b = await chromium.launch(); const errs = [];
  for (const [name, w, h] of [["desk", 1280, 900], ["phone", 390, 800]]) {
    const pg = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
    pg.on('pageerror', e => errs.push(name + ': ' + e.message));
    pg.on('console', m => m.type() === 'error' && errs.push(name + ': ' + m.text()));
    await pg.goto('file://' + file);
    const over = await pg.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    console.log(name, 'sideways overflow', over, '|', await pg.textContent('#count'));
    await pg.evaluate(() => document.querySelector('#jobs').scrollIntoView());
    await pg.screenshot({ path: `${out}/${name}-jobs.png` });
    if (name === 'desk') {
      console.log('groups(new):', await pg.$$eval('.grp', e => e.map(x => x.textContent)));
      for (const v of ['co', 'title', 'pay']) {
        await pg.selectOption('#sort', v);
        console.log(v, '| groups', (await pg.$$('.grp')).length, '| first 3:', await pg.$$eval('.job', e => e.slice(0, 3).map(x => x.querySelector('h3 a').textContent + ' @ ' + x.querySelector('.co b').textContent)));
      }
      await pg.selectOption('#sort', 'co');
      await pg.screenshot({ path: `${out}/desk-jobs-co.png` });
      await pg.selectOption('#sort', 'new');
      for (const v of ['new', '7', '60+']) {
        if (await pg.$(`#f-age option[value="${v}"]`)) { await pg.selectOption('#f-age', v); console.log('posted', v, '->', await pg.textContent('#count')); }
      }
      await pg.click('#reset');
      console.log('reset ->', await pg.textContent('#count'));
      console.log('company filter first 4:', await pg.$$eval('#f-co option', e => e.slice(0, 5).map(x => x.textContent)));
      console.log('cos az:', await pg.$$eval('.corow .n', e => e.slice(0, 4).map(x => x.firstChild.textContent)));
      await pg.selectOption('#co-sort', 'roles');
      console.log('cos roles:', await pg.$$eval('.corow .n', e => e.slice(0, 3).map(x => x.firstChild.textContent)));
      await pg.fill('#co-q', 'thera');
      console.log('cos find thera:', (await pg.$$('.corow')).length, await pg.textContent('#comore'));
      await pg.fill('#co-q', '');
      await pg.selectOption('#co-sort', 'az');
      await pg.evaluate(() => document.querySelector('#companies').scrollIntoView());
      await pg.screenshot({ path: `${out}/desk-cos.png` });
    }
    await pg.close();
  }
  console.log('errors:', errs.length ? errs : 'none');
  await b.close();
})();
