"""Offline smoke and boundary tests. Run with Python + Playwright Chromium."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.getenv('CHROME_BIN'))
    p = b.new_page(viewport={'width':360,'height':800}, offline=True)
    p.set_default_timeout(3000)
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.goto(Path(__file__).with_name('fire.html').resolve().as_uri())
    with p.expect_download() as dl:
        p.get_by_text("全45単元").click()
    assert open(dl.value.path(),encoding="utf-8-sig").read().count("────")==44
    p.evaluate("""()=>{
        function check(v,t){if(!v)throw Error(t)}
        function width(t){check(document.documentElement.scrollWidth<=360,'overflow '+t)}
        width('home')
        check(banks.length===45&&explain.length===135,'data')
        for(let i=0;i<45;i++){
            lesson(i)
            for(let j=0;j<2;j++){
                let k=i*2+j,r=question(k)
                check(new Set(r.a).size===4,'choices '+k)
                const el=document.querySelectorAll('#quiz section')[j]
                Array.from(el.querySelectorAll('button')).find(b=>b.textContent===r.correct).click()
                check(log[k].ok && el.innerText.includes(explain[k]),'answer '+k)
            }
            width(i)
        }
        for(let i=90;i<135;i++){lesson(i-90,i);if(new Set(question(i).a).size!==4)throw Error(i);width(i)};for(let i=0;i<14;i++){skill(i);check(!document.body.innerHTML.includes("undefined"),i);$('reveal').click();width('skill'+i)}
        for(let i=0;i<6;i++){drawing(i);$('reveal').click();width('draw'+i)}
        book();width('table')
        check($('partition').innerText.includes('3 個'),'3 detectors')
        $('wall').click();check($('partition').innerText.includes('2 個'),'2 detectors')
        refs();width('ref')
        review();setup()
    }""")
    p.reload()
    assert p.evaluate('Object.keys(log).length')==90
    p.evaluate("""()=>{
        for(let v of [0,1,2])for(let ex of [false,true]){
            setup();$('exempt').checked=ex;begin(v)
            const s=session
            if(s.ids.length!==(ex?23:45)||s.tasks.length!==(ex?6:7))throw Error('count')
            if(Math.round((s.end-Date.now())/60000)!==(ex?150:195))throw Error('time')
            for(let j=0;j<s.ids.length;j++){
                const r=question(s.ids[j])
                const a=(v!==1||r.i>=15)?r.correct:r.a[1]
                Array.from(document.querySelectorAll('.option')).find(b=>b.textContent.slice(2)===a).click()
                go(1)
            }
            for(let j=0;j<s.tasks.length;j++){
                $('writing').value='<b>data</b>'
                $('writing').dispatchEvent(new Event('input'))
                go(1)
            }
            finish()
            if(document.querySelector('header').innerText.includes('基準到達')!==(v!==1))throw Error('threshold')
            if($('resp0').textContent!=='あなたの記述　<b>data</b>')throw Error('answer safety')
            document.querySelectorAll('.rubric').forEach(c=>c.click())
            if(!$('rate').textContent.includes('100％'))throw Error('score')
        }
        setup();begin(0);session.pos=50;resume()
    }""")
    rect=p.locator('canvas').bounding_box()
    p.mouse.move(rect['x']+20,rect['y']+20)
    p.mouse.down()
    p.mouse.move(rect['x']+80,rect['y']+90,steps=5)
    p.mouse.up()
    assert p.evaluate('go(-1);go(1);session.work[50].lines[0].length')>1
    p.click('#undo')
    assert p.evaluate('session.work[50].lines.length')==0
    p.evaluate('session.end=Date.now()-1;tick()')
    assert p.evaluate('session===null')
    assert not errors, errors
    print('PASS')
