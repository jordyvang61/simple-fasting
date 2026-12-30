"""Browser checks. Run `python prepare.py` first, then `python check.py`."""
from pathlib import Path
import re

from playwright.sync_api import sync_playwright

from prepare import load_stages

BRAVE = r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe'
PAGE = (Path(__file__).resolve().parent / 'assets/index.html').as_uri()
SIZES = [(390, 844), (360, 740), (320, 568), (844, 390), (412, 915)]
stages = load_stages()
last = len(stages) - 1


def check_text():
    """A stage can start at any time of day, so its text can't assume one or give advice."""
    banned = {
        'time of day': r'\b(morning|evening|afternoon|tonight|overnight|night|bedtime|breakfast|lunch|dinner)\b',
        'refeeding': r'when (food returns|you eat again|eating resumes)|refeed',
        'study talk': r'\b(study|studies|researchers|participants|observations?|estimates?)\b',
        'advice': r'\b(you should|try to|make sure|consult|seek medical)\b',
    }
    for stage in stages:
        text = ' '.join([stage['title'], stage['summary'], stage['feel'], *sum(stage['changes'], [])])
        for reason, pattern in banned.items():
            found = re.search(pattern, text, re.I)
            assert not found, f"{stage['title']}: {reason} ({found.group()})"
        assert len(stage['summary']) <= 115, f"{stage['title']}: summary too long for the home card"
        assert 3 <= len(stage['changes']) <= 5, stage['title']
    titles = [s['title'] for s in stages]
    headings = [c[0] for s in stages for c in s['changes']]
    assert len(set(titles)) == len(titles) and len(set(headings)) == len(headings), 'repeated heading'


def check_app(a):
    def click(name):
        a.get_by_text(name, exact=True).click()

    def at(local):
        a.clock.set_fixed_time(a.evaluate('v=>new Date(v).toISOString()', local))

    def scheduled():
        assert a.locator('#time').inner_text() == '00:00:00'
        assert not a.locator('#hand,.panel,.list .here').count()
        assert a.locator('footer button').inner_text() == 'Cancel start'

    # Idle, starting and ending
    assert a.locator('.home button').count() == 0
    assert a.locator('.panel').count() == 0
    assert a.locator('footer button').inner_text() == 'Start'
    click('Start'); click('Cancel'); click('Start'); click('Set start time')
    a.locator('input').fill('2025-01-01T20:20'); a.locator('form button').click()
    assert 'Seven days done' in a.locator('.panel .summary').inner_text()
    a.on('dialog', lambda d: d.accept())
    click('End fast'); click('Start'); click('Start now'); a.reload()
    assert a.locator('.edit').count()

    # Every stage opens from the list with its full text and nothing else to tap
    a.get_by_label('More information').click()
    assert a.locator('.list button').count() == len(stages)
    for i, stage in enumerate(stages):
        a.evaluate('i=>openStage(i)', i)
        assert a.locator('h1').inner_text() == stage['title']
        assert a.locator('.article > h3').count() == len(stage['changes'])
        assert a.locator('.feel p').inner_text() == stage['feel']
        assert not a.locator('article a,article button,article details').count()
        a.evaluate('back()'); a.locator('.guide').wait_for()
    a.evaluate('back()'); a.locator('.home').wait_for()

    # The list opens with the current stage on screen, whichever it is
    for i, stage in enumerate(stages):
        a.evaluate('h=>begin(Date.now()-h*H-1)', stage['start'])
        a.evaluate("go('about')")
        assert a.evaluate("""()=>{const r=$('.list .here').closest('.card').getBoundingClientRect(),
          m=$('main').getBoundingClientRect();return r.top>=m.top&&r.bottom<=m.bottom+1}"""), stage['title']
        a.evaluate('back()'); a.locator('.home').wait_for()

    # Scheduled starts
    at('2030-12-31T12:48:00')
    click('End fast'); click('Start'); click('Set start time')
    a.locator('input').fill('2030-12-31T13:00'); a.locator('form button').click()
    scheduled(); a.reload(); scheduled()
    a.locator('.edit').click()
    assert a.locator('input').input_value() == '2030-12-31T13:00'
    click('Save'); scheduled()
    at('2030-12-31T12:59:59.999'); a.evaluate('tick()'); scheduled()
    at('2030-12-31T13:00:00'); a.locator('#hand').wait_for()
    assert a.locator('.summary').count() and a.locator('#time').inner_text() == '00:00:00'
    a.evaluate('cancelScheduled(start)')
    assert a.locator('.summary').count()
    a.locator('.edit').click(); a.locator('input').fill('2031-01-01T00:05'); click('Save')
    scheduled(); assert 'Tomorrow' in a.locator('.edit').inner_text()
    a.get_by_label('More information').click()
    assert not a.locator('.list .here').count()
    at('2031-01-01T00:05:00'); a.locator('.list .here').wait_for()
    a.evaluate('back()'); a.locator('.summary').wait_for()
    at('2031-01-01T00:01:00'); a.reload(); scheduled()
    at('2031-01-01T03:08:02'); a.reload()
    assert a.locator('#time').inner_text() == '03:03:02'
    a.evaluate('begin(Date.now()+60000)'); click('Cancel start'); a.reload()
    assert a.locator('footer button').inner_text() == 'Start'

    # Every stage and every transition fits at each screen size
    for w, h in SIZES:
        a.set_viewport_size(dict(width=w, height=h))
        a.evaluate('begin(Date.now()+12*60000)'); scheduled()
        assert a.evaluate("()=>{let m=$('main');return m.scrollWidth<=m.clientWidth&&m.scrollHeight<=m.clientHeight}")
        over = a.evaluate("""last=>{
          let tall=0,wide=0,worst='';
          const measure=t=>{const m=$('main'),d=m.scrollHeight-m.clientHeight;
            if(d>tall){tall=d;worst=t}wide=Math.max(wide,m.scrollWidth-m.clientWidth)};
          stages.forEach((s,i)=>{
            begin(Date.now()-s.start*H-1);
            if(stage()!==i||$('.summary b').innerText!==s.title)throw Error(s.title);
            measure(s.title);
            start=Date.now()-s.end*H;tick();
            if(stage()!==(i===last?-1:i+1))throw Error('transition after '+s.title);
          });
          measure('finished');
          return {tall,wide,worst}
        }""", last)
        print(f'{w}x{h}', over)
        assert over['tall'] <= 0 and over['wide'] <= 0, over
        a.evaluate('begin(Date.now()-15.38*H)')
        a.wait_for_timeout(300); a.screenshot(path=f'test{w}.png')


check_text()
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=BRAVE, headless=True)
    page = browser.new_page(viewport=dict(width=390, height=844))
    page.set_default_timeout(2000)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(PAGE)
    check_app(page)
    assert not errors, errors
    browser.close()
print(f'{len(stages)} stages passed')
