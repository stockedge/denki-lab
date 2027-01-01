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
    answers=[[36,2.5],[10,-10],[10,10],[12,6],[3,27],[2,6],[12,6],[.07,4.93],[4000,2000],[9,36],[2,3.16],[6,1.5],[2,0],[15,4],[2,0],[8,8],[5,1600],[50,100],[12,36],[1.3,0],[-1.5,5],[251.2,4],[100,50],[8,120],[40,38],[200,50],[15,13],[25,180],[99.8,17.52],[57,52]]
    p.click('nav button:text("発展編")')
    with p.expect_download() as dl:
        p.get_by_text('発展編の全原稿').click()
    assert open(dl.value.path(),encoding='utf-8-sig').read().count('────')==29
    p.evaluate("""answers=>{
      if(deep.length!==answers.length)throw Error('size')
      answers.forEach((key,i)=>{
        depth(i)
        $('deepForm').requestSubmit()
        if(marks[i]!==0)throw Error('empty')
        $('ans0').value=key[0]
        $('deepForm').requestSubmit()
        if(marks[i]!==1)throw Error(i)
        $('ans1').value=key[1]
        $('deepForm').requestSubmit()
        if(marks[i]!==2||document.documentElement.scrollWidth>360)throw Error('width or result '+i)
      })
      for(const i of [14,15]){
        depth(i)
        const ins=[...document.querySelectorAll('input[type=range]')]
        for(let n=0;n<2**ins.length;n++){
          ins.forEach((el,j)=>el.value=(n>>j)&1)
          ins[0].dispatchEvent(new Event('input',{bubbles:true}))
          if($('reading').textContent.startsWith('点灯')!==(n.toString(2).split('1').length%2===1))throw Error('switch')
        }
      }
      for(const [i,text] of [[0,'10 V'],[10,'3.161 V'],[13,'4 A'],[29,'57 分']]){
        depth(i)
        if(!$('reading').textContent.includes(text))throw Error('lab '+i)
        for(const el of document.querySelectorAll('input[type=range]')){
          for(const bound of ['min','max']){
            el.value=el[bound]
            el.dispatchEvent(new Event('input',{bubbles:true}))
            if(/NaN|Infinity/.test($('experiment').innerHTML))throw Error('range')
          }
        }
      }
    }""",answers)
    p.reload()
    p.evaluate('depthMenu()')
    assert '30 / 30' in p.inner_text('main')
    assert not errors,errors
    print('PASS depth')
