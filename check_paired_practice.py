import os
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.getenv('CHROME_BIN'))
    p=b.new_page(viewport={'width':360,'height':790},offline=True)
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto(Path(__file__).with_name('index.html').resolve().as_uri())
    p.set_default_timeout(2500)
    p.evaluate("""()=>{
    for(let i=0;i<33;i++){
      for(let expected of [2,0,1]){
        pair(i)
        if(!$('grade').disabled)throw Error('empty')
        $('hint').click();$('hint').click()
        const c=pairs[i]
        if(c.length!==12)throw Error(i)
        document.querySelectorAll('#tasks section').forEach((box,k)=>{
          let idx=1+k*4+(expected>k?1:2)
          Array.from(box.querySelectorAll('button')).find(b=>b.textContent===c[idx]).click()
        })
        $('grade').click()
        if(! $('feedback').textContent.startsWith(expected+' / 2') || !$('feedback').textContent.includes(c[11]))throw Error(i)
        if(document.documentElement.scrollWidth>360)throw Error('width '+i)
      }
    }
    }""")
    p.reload()
    p.evaluate('pairMenu()')
    assert p.inner_text('main').count('1/2')==33
    assert not errors,errors
    print('PASS')
    assert p.evaluate("stories.length===33 && stories.every(a=>a.length===4 && a.every(Boolean))")
    with p.expect_download() as dl:
        p.click('nav button:last-child')
    assert open(dl.value.path(),encoding='utf-8-sig').read().count('────')==32
    p.evaluate("learn(0)")
    assert not p.locator('details p').first.is_visible()
    p.locator('summary').first.click()
    assert p.locator('details p').first.is_visible()
    keys=[[2,5,9],[3,7,15],[6,12,24],[3,9,15],[16,100,256],[.25,1,1.75],[1,3,5],[98,94,92],'電圧計','漏電保護','ベンダ','切れる','端子間の照合',[-4,1,6],[10,30,60],[24,50,200],[3,7,12],[300,900,1350],[1384,4152,6920],[2,6,25],[176.4,529.2,882],[1,3,8],[20,44,100],[1764,1746,1710],[1,3,6],'インバータ',[15,6,-6],'設置者','第二種電気工事士',[25,60,80],[1.1,1.35,1.6],[1.12,1.25,1.4],[72,48,24]]
    assert p.evaluate('D.length')==len(keys)
    for i,k in enumerate(keys):
        for v in k if isinstance(k,list) else [k]:
            p.evaluate(f'learn({i})')
            if isinstance(v,str): p.get_by_role('button',name=v,exact=True).click()
            else:
                p.fill('#num',str(v))
                p.press('#num','Enter')
            assert '正解' in p.inner_text('#result'),(i,v)
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),i
    p.reload()
    assert p.evaluate('Object.keys(S).length')==33
    p.evaluate('lab()')
    assert '総電流　1 A' in p.inner_text('#obs')
    p.select_option('#kind',index=1)
    assert '総電流　4 A' in p.inner_text('#obs')
    p.evaluate('mix()')
    for _ in range(10):
        assert not p.locator('.story').count()
        p.click('#skip')
        assert '例え話・具体例' in p.inner_text('#result')
        p.click('#result .go')
    assert '0 / 10' in p.inner_text('main')
    assert p.evaluate("ids.filter(i=>S[i].level===0).length")==10
    assert not errors,errors
    print('PASS')
