from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe',headless=True)
 a=b.new_page(viewport=dict(width=390,height=844))
 errors=[];a.on('pageerror',lambda e:errors.append(str(e)))
 a.set_default_timeout(2000);a.goto((Path(__file__).resolve().parent/'assets/index.html').as_uri())
 def click(n):a.get_by_text(n,exact=True).click()
 assert a.locator('.home button').count()==0
 assert a.locator('.panel').count()==0
 assert a.locator('footer button').inner_text()=='Start'
 click('Start');click('Cancel');click('Start');click('Set start time')
 a.locator('input').fill('2025-01-01T20:20');a.locator('form button').click()
 assert 'ended' in a.locator('.panel').inner_text()
 a.on('dialog',lambda d:d.accept());click('End fast');click('Start');click('Start now');a.reload()
 assert a.locator('.edit').count()
 a.get_by_label('More information').click()
 assert a.locator('.list button').count()==21
 for i in range(21):
  a.locator('.list button').nth(i).click()
  assert a.locator('article p').count()>=4
  assert not a.locator('article a,article button,article details').count()
  a.evaluate('back()');a.locator('.guide').wait_for()
 a.evaluate('back()');a.locator('.home').wait_for()
 def at(local):
  a.clock.set_fixed_time(a.evaluate("v=>new Date(v).toISOString()",local))
 def scheduled():
  assert a.locator('#time').inner_text()=='00:00:00'
  assert not a.locator('#hand,.panel,.here').count()
  assert a.locator('footer button').inner_text()=='Cancel start'
 at('2030-12-31T12:48:00')
 click('End fast');click('Start');click('Set start time')
 a.locator('input').fill('2030-12-31T13:00');a.locator('form button').click()
 scheduled();a.reload();scheduled()
 a.locator('.edit').click()
 assert a.locator('input').input_value()=='2030-12-31T13:00'
 click('Save');scheduled()
 at('2030-12-31T12:59:59.999');a.evaluate('tick()');scheduled()
 at('2030-12-31T13:00:00');a.locator('#hand').wait_for()
 assert a.locator('.summary').count() and a.locator('#time').inner_text()=='00:00:00'
 a.evaluate('cancelScheduled(start)')
 assert a.locator('.summary').count()
 a.locator('.edit').click();a.locator('input').fill('2031-01-01T00:05');click('Save')
 scheduled();assert 'Tomorrow' in a.locator('.edit').inner_text()
 a.get_by_label('More information').click()
 assert not a.locator('.here').count()
 at('2031-01-01T00:05:00');a.locator('.here').wait_for()
 a.evaluate('back()');a.locator('.summary').wait_for()
 at('2031-01-01T00:01:00');a.reload();scheduled()
 at('2031-01-01T03:08:02');a.reload()
 assert a.locator('#time').inner_text()=='03:03:02'
 a.evaluate('begin(Date.now()+60000)');click('Cancel start');a.reload()
 assert a.locator('footer button').inner_text()=='Start'
 for w,h in [(390,844),(360,740),(320,568),(844,390),(412,915)]:
  a.set_viewport_size(dict(width=w,height=h))
  a.evaluate('begin(Date.now()+12*60000)');scheduled()
  assert a.evaluate("()=>{let m=$('main');return m.scrollWidth<=m.clientWidth && m.scrollHeight<=m.clientHeight}")
  print(w,a.evaluate("""()=>{
   let over=0,wide=0;
   phases.forEach(([x,y,label,title],i)=>{
    begin(Date.now()-x*H-1);
    if(stage()!==i||document.querySelector('.summary b').innerText!==title)throw Error(title);
    let main=document.querySelector('main');over=Math.max(over,main.scrollHeight-main.clientHeight);wide=Math.max(wide,main.scrollWidth-main.clientWidth)
    start=Date.now()-y*H;tick();
    if(stage()!==(i===20?-1:i+1))throw Error('transition')
   });return {over,wide}
  }"""))
  a.evaluate('begin(Date.now()-15.38*H)')
  a.wait_for_timeout(300);a.screenshot(path='test'+str(w)+'.png')
 assert not errors,errors
 b.close()
