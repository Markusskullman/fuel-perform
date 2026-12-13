"""Run from repository root with Python Playwright and Chromium."""
from playwright.sync_api import sync_playwright
import os, shutil
from pathlib import Path
with sync_playwright() as pw:
    webkit=os.getenv("ENGINE")=="webkit"
    browser=pw.webkit.launch() if webkit else pw.chromium.launch(executable_path=shutil.which("google-chrome"))
    p=browser.new_page(viewport={"width":375,"height":812},service_workers="block",is_mobile=True,has_touch=True)
    p.set_default_timeout(2500)
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.on('dialog',lambda dialog:dialog.accept())
    state=dict(version=0,data=None)
    def mock(route):
        req=route.request
        headers={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'authorization,content-type','Access-Control-Allow-Methods':'GET,PUT'}
        if req.url=='https://app.test/':
            return route.fulfill(content_type='text/html',body=Path('index.html').read_text())
        if req.method=='OPTIONS':return route.fulfill(headers=headers)
        if req.url.endswith('/garmin'):
            return route.fulfill(json=dict(Date='2026-12-13',Updated='mock',Errors={}),headers=headers)
        if req.url.endswith('/state'):
            if req.method=='PUT':
                assert req.post_data_json['version']==state['version']
                state.update(version=state['version']+1,data=req.post_data_json['data'])
            return route.fulfill(json=state,headers=headers)
        route.abort()
    p.route('**/*',mock)
    p.goto('https://app.test/')
    click=p.click
    fill=p.fill
    js=p.evaluate
    def tab(name):
        click('nav [data-tab="'+name+'"]')
        assert js('document.documentElement.scrollWidth<=innerWidth'),name
    js("""day().foods.push({name:'original',kcal:11,p:1,c:1,f:0});save()""")
    p.reload()
    tab('Food Log')
    fill('#quickText','1,5 dl havregryn och 100g banan')
    click('#previewText')
    assert '52.5 g' in p.inner_text('#textPreview')
    fill('#quickText','100 g banan')
    assert not p.query_selector('#confirmText')
    click('#previewText')
    click('#confirmText')
    assert js('totals().kcal')==100
    js("""window.LanguageModel={availability:async()=>'available',create:async()=>({prompt:async()=>'[{"name":"test","kcal":40,"c":10,"p":0,"f":0}]',destroy(){}})};render()""")
    fill('#quickText','test meal')
    click('#localAI')
    click('#confirmText')
    tab('Fuel')
    fill('#mealTime','1730')
    click('#scheduleMeal')
    assert js('totals().kcal')==140
    p.reload()
    tab('Fuel')
    click('[data-eat]')
    assert js('totals().kcal')==590 and js('day().plans.length')==0
    date=js("document.querySelector('#date').value")
    fill('#date','2025-01-01')
    assert js('totals().kcal')==0
    fill('#date',date)
    tab('Training')
    tab('Progress')
    js("garminKey='test';syncGarmin()")
    assert js('db.garmin.Updated')=='mock'
    js("cloudSync('upload')")
    assert state['data']['days'][date]['foods'][0]['name']=='original'
    js("day().foods.pop();save()")
    state['version']+=1
    js("cloudSync('auto')")
    assert js('cloudMessage').startswith('Conflict') and js('totals().kcal')==140
    js("cloudSync('download')")
    assert js('totals().kcal')==590 and js("!!localStorage.getItem(key+'-backup')")
    assert not errors,errors
    print('Mobile, storage, mocked AI, Garmin and cloud checks passed')
    browser.close()
