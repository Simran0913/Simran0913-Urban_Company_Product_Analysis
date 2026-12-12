"""Chromium DOM/interaction test using actual FastAPI responses via in-process fetch bridge.
Not a substitute for deployed HTTP/CORS verification. Run from repo root.
"""
import sys,os,re,json,base64
from pathlib import Path
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'backend'))
from fastapi.testclient import TestClient
from main import app
from playwright.sync_api import sync_playwright
client=TestClient(app)
front=root/'frontend'; results=[]
def bridge(source,req):
    from urllib.parse import urlsplit
    u=urlsplit(req['url']); path=u.path+('?' + u.query if u.query else '')
    r=client.request(req['method'],path,content=req.get('body') or None,headers=req.get('headers') or {})
    return {'status':r.status_code,'body':r.text,'headers':dict(r.headers)}
with sync_playwright() as p:
    exe=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium')
    b=p.chromium.launch(executable_path=exe if Path(exe).exists() else None,args=['--no-sandbox'],headless=True)
    for route in ['','dashboard','opportunities','raw-data','how-it-works','trust','playground']:
        page=b.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.expose_binding('test_fetch',bridge)
        html=(front/route/'index.html').read_text();html=html.replace('/assets/urban-company-logo.png','data:image/png;base64,'+base64.b64encode((front/'assets/urban-company-logo.png').read_bytes()).decode());html=html.replace('/assets/favicon.png','data:image/png;base64,'+base64.b64encode((front/'assets/favicon.png').read_bytes()).decode());html=html.replace('<link rel="stylesheet" href="/styles.css">','<style>'+ (front/'styles.css').read_text()+'</style>')
        html=html.replace('<script src="/config.js"></script>', '<script>window.DISCOVERY_API="http://localhost:8000";window.fetch=async(u,o={})=>{const r=await window.test_fetch({url:u,method:o.method||"GET",body:o.body,headers:o.headers});return new Response(r.body,{status:r.status,headers:r.headers});};</script>')
        html=html.replace('<script src="/app.js"></script>','<script>'+ (front/'app.js').read_text()+'</script>')
        page.set_viewport_size({'width':1440,'height':900});page.set_content(html);page.wait_for_function("document.querySelector('#connection').textContent.includes('Backend connected')",timeout=10000);assert page.locator('#nav a').count()==7;assert page.locator('.uc-wordmark').evaluate('(e)=>e.complete && e.naturalWidth>0');assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth+1');page.screenshot(path=str(root/'verification'/((route or 'assistant')+'-initial.png'))); assert page.locator('#content h1').count()==1; assert page.locator('#content .error').count()==0
        if route=='':
            assert page.locator('#send').is_disabled()
            page.locator('#question').fill('What are the highest priority MVP solutions?');page.locator('#send').click();page.wait_for_function("document.querySelector('.message.assistant')?.textContent.includes('Supporting evidence')");assert 'Exploratory' in page.locator('.message.assistant').inner_text();page.locator('#question').fill('Why do customers choose familiar local providers?');page.locator('#send').click();page.wait_for_function("Array.from(document.querySelectorAll('.message.assistant')).some(x=>x.textContent.includes('Provider alternatives and workarounds') && x.textContent.includes('Supporting evidence'))");page.screenshot(path=str(root/'verification/assistant-response.png'));page.locator('#clear').click();assert page.locator('#welcome').count()==1;assert page.locator('#send').is_disabled()
        if route=='dashboard':
            assert '1,20,000' in page.locator('#content').inner_text();assert '53,611' in page.locator('#content').inner_text();assert page.locator('#data-breakdown').count()==1;page.locator('#top').click();assert page.locator('.cluster-row').count()==5;page.locator('#all').click();page.locator('.cluster-row summary').first.click();page.wait_for_function("document.querySelector('.cluster-quotes').textContent.includes('Original evidence quotes')");page.screenshot(path=str(root/'verification/dashboard.png'))
        if route=='opportunities':
            page.locator('.scoring-card summary').click();assert not page.locator('.scoring-card details').evaluate('(e)=>e.open');page.locator('.scoring-card summary').click()
            for i in range(4):page.locator(f'[data-tab="{i}"]').click();assert page.locator('#tab-body').inner_text().strip()
            assert page.get_by_text('Candidate MVP ranking').count()==1
        if route=='raw-data':
            page.wait_for_function("document.querySelector('#results').textContent.includes('matching reviews')");page.wait_for_function("document.querySelector('#uc-results').textContent.includes('1,20,000 matching UC reviews')");page.locator('#uc-rating').select_option('1');page.wait_for_function("document.querySelector('#uc-results').textContent.includes('46,444 matching UC reviews')");page.locator('[data-severity="3"]').click();assert page.locator('#severity').input_value()=='3';page.wait_for_function("document.querySelector('#results tbody .sev3') !== null");page.locator('.evidence-meta summary').first.click();assert page.locator('.evidence-meta').first.evaluate('(e)=>e.open');page.locator('[data-severity=""]').click();page.locator('#business-signal').select_option('local_alternative');page.wait_for_function("document.querySelector('#results').textContent.includes('matching reviews')")
        if route=='how-it-works':assert page.locator('.stage').count()==5
        if route=='trust':
            page.locator('#audit-btn').click();page.wait_for_function("document.querySelector('#audit-rows').textContent.includes('No labeled audit records')");assert page.locator('.human-label').count()==20;page.locator('.human-label').first.select_option('true');page.wait_for_function("document.querySelector('#human-preview').textContent.includes('1/20 independently labeled')");assert page.locator('#human-download').is_enabled()
        if route=='playground':
            page.locator('#example').click();page.locator('#analyze').click();page.wait_for_function("document.querySelector('#test-result').textContent.includes('Detected intent')");assert 'H3' in page.locator('#test-result').inner_text();page.screenshot(path=str(root/'verification/playground.png'))
        assert 'Uber customer reviews' not in page.locator('#content').inner_text();assert not errors,errors;assert page.locator('#content .error').count()==0
        results.append((route or '/', 'PASS'));print(results[-1],flush=True);page.close()
    b.close()
print('All seven pages passed Chromium DOM smoke checks with actual API responses.')
