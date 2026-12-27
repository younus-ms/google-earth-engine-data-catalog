"""Real Chrome, offline navigation and DOM interaction test. Requires google-chrome, requests and websocket-client."""
from pathlib import Path
from tempfile import TemporaryDirectory
import base64,json,subprocess,time,requests,websocket
HERE=Path(__file__).resolve().parent
DISPLAY=HERE/'screenshots'; DISPLAY.mkdir(exist_ok=True)

class Browser:
 def __init__(self, directory):
  self.events=[];self.counter=0
  ledger=Path(directory)/'DevToolsActivePort'
  for _ in range(160):
   if ledger.exists():break
   time.sleep(.05)
  port=int(ledger.read_text().splitlines()[0]); self.ws=websocket.create_connection(requests.get(f'http://127.0.0.1:{port}/json',timeout=2).json()[0]['webSocketDebuggerUrl'],timeout=30,suppress_origin=True)
 def call(self,method,params=None):
  self.counter+=1; self.ws.send(json.dumps(dict(id=self.counter,method=method,params=params or {})))
  while True:
   a=json.loads(self.ws.recv())
   if a.get('id')==self.counter:
    assert 'error' not in a,a
    return a.get('result')
   self.events.append(a)
 def js(self,expression):
  a=self.call('Runtime.evaluate',dict(expression=expression,returnByValue=True,awaitPromise=True));assert 'exceptionDetails' not in a,a
  return a['result'].get('value')
 def check(self,expression):assert self.js(expression),expression
 def click(self,selector):self.check(f'(()=>{{const e=document.querySelector({json.dumps(selector)}); if(!e||e.disabled)return false;e.click();return true;}})()')
 def field(self,id,value,ev='change'):
  self.check(f'(()=>{{const e=document.getElementById({json.dumps(id)});if(!e)return false;e.value={json.dumps(str(value))};e.dispatchEvent(new Event({json.dumps(ev)},{{bubbles:true}}));return true;}})()')
 def options(self,id):return self.js(f'[...document.querySelectorAll("#{id} option")].map(e=>e.value)')
 def size(self,w,h,mobile=False):self.call('Emulation.setDeviceMetricsOverride',dict(width=w,height=h,deviceScaleFactor=1,mobile=mobile))
 def shot(self,name):
  self.js('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))'); self.call('Page.bringToFront');q=self.call('Page.captureScreenshot',dict(format='png',fromSurface=True));(DISPLAY/(name+'.png')).write_bytes(base64.b64decode(q['data']))
 def ready(self):
  for _ in range(100):
   if self.js('!!document.querySelector("#nav-overview")'):return
   time.sleep(.05)
  raise RuntimeError('App did not launch')

def test(b,lang):
 out={}; ctrl_count=0
 b.check(f'document.documentElement.lang==="{lang}" && document.documentElement.dir==="'+('rtl' if lang=='ar' else 'ltr')+'"')
 def nav(id):b.click('#nav-'+id);b.check(f'document.getElementById("nav-{id}").getAttribute("aria-current")==="page"')
 def exhaustive(id):
  nonlocal ctrl_count
  for value in b.options(id):b.field(id,value);ctrl_count+=1
 def explains():
  b.check('(()=>{const h=[...document.querySelectorAll(".help")].filter(x=>x.getClientRects().length);for(const e of h){const s=e.querySelector("summary");s.click();if(!e.open||e.querySelectorAll("p").length!==4)return false;s.click();}return !!h.length;})()')
 nav('overview'); explains(); b.shot('01-overview-'+lang)
 out['overview']=b.js('[...document.querySelectorAll(".stat>strong")].map(x=>x.textContent)')
 b.click('#explore'); b.check('document.getElementById("scope").value==="eg"'); nav('comparison');explains()
 out['comparison']=b.js('[...document.querySelectorAll(".tabular tbody tr")].map(r=>[...r.cells].slice(1).map(c=>c.textContent))')
 b.shot('03-comparison-'+lang)
 b.check('(()=>{for(const d of document.querySelectorAll("details.dataset[data-record]")){d.querySelector("summary").click();let terms=d.querySelector(".termsbox");terms.querySelector("summary").click();if(!d.open||!terms.open||!terms.textContent.trim())return false;d.querySelector(".help summary").click();d.querySelector("summary").click();}return true;})()')
 exhaustive('scope');exhaustive('status');b.field('status','all');b.field('scope','all');b.field('search','ANFC_0_083DEG_STATIC','input');b.click('#record-result .dataset summary');b.check('!!document.querySelector("#record-result .gap")');b.field('search','xyz-no-such-dataset-search-398','input');b.check('!!document.querySelector("#record-result .note")');b.field('search','','input');b.click('#next');b.click('#prev');b.field('scope','eg');ctrl_count+=5
 nav('series'); explains();exhaustive('topic');exhaustive('metric');exhaustive('window');b.field('topic','all');b.field('window','recent');
 for name in ['starts','overlap']:
  b.field('metric',name);b.click('#series-table-toggle'); b.check('document.getElementById("series-table-toggle").parentElement.open');out[name]=b.js('[...document.querySelectorAll(".years tbody tr")].map(r=>[...r.cells].map(c=>c.textContent))')
  b.click('#series-table-toggle');ctrl_count+=2
 b.field('metric','starts');b.js('window.scrollTo(0,110)');b.shot('02-series-'+lang)
 nav('simulation'); explains();exhaustive('sTopic'); b.field('sTopic','all');b.field('mode','time');b.field('mins','0','input');b.check('!!document.querySelector("#sim-result .gap")');b.field('mins','12','input');b.field('hours','8','input');
 out['time_projection']=b.js('[...document.querySelectorAll("#sim-result .measure bdi")].map(e=>e.textContent)');b.shot('04-simulation-'+lang); b.field('mode','replace');explains();b.field('rep','25','input');b.field('goal','90','input');out['readiness_projection']=b.js('[...document.querySelectorAll("#sim-result .measure bdi")].map(e=>e.textContent)'); b.field('goal','101','input');b.check('!!document.querySelector("#sim-result .gap")');b.field('goal','90','input');b.field('mode','time');ctrl_count+=9
 nav('analyses');explains();exhaustive('group');b.field('group','all');
 raw=b.js('''(()=>{let out={},seen=[];for(const a of document.querySelectorAll('details.analysis')){let s=a.querySelector('summary');s.click();if(!a.open)throw new Error('Analysis did not open');let ex=a.querySelector('details.help');ex.querySelector('summary').click();if(!ex.open)throw new Error('Analysis explanation did not open');let f=a.querySelector('.metric');if(!a.querySelector('code').textContent||a.querySelectorAll('dd').length!==4)throw new Error('Missing formula or field');seen.push(Number(a.dataset.id));out[f.dataset.metric]=f.textContent;ex.querySelector('summary').click();s.click();}return {out,seen}})()''');
 assert raw['seen']==list(range(1,153));out['analyses']=raw['out'];b.click('details.analysis summary');b.shot('05-analyses-'+lang)
 nav('sources');explains(); b.check('!!document.querySelector(".links a") && document.querySelector(".source-notes, .note")!==null');b.shot('06-sources-'+lang)
 assert all(b.js(f'document.documentElement.scrollWidth<=innerWidth') for _ in [0]); return out,ctrl_count

def main():
 with TemporaryDirectory(prefix='ee-chrome-',ignore_cleanup_errors=True) as tmp:
  with open(HERE/'chrome-process.log','w') as logs:
   p=subprocess.Popen(['google-chrome','--headless=new','--no-sandbox','--remote-debugging-port=0','--disable-background-networking','--no-first-run','--disable-sync','--disable-default-apps','--user-data-dir='+tmp,'about:blank'],stdout=logs,stderr=logs)
   try:
    b=Browser(tmp)
    for service in ['Page','Runtime','Log','Network']:b.call(service+'.enable')
    b.call('Network.emulateNetworkConditions',dict(offline=True,latency=0,downloadThroughput=0,uploadThroughput=0))
    b.size(1360,1024);b.call('Page.navigate',{'url':(HERE/'Earth-Engine-Atlas.html').as_uri()});b.ready();out={};controls={}
    for lang in ('ar','en'):
     if b.js('document.documentElement.lang')!=lang:b.click('#lang')
     out[lang],controls[lang]=test(b,lang)
    b.field('preset','en');b.check('document.documentElement.lang==="en" && localStorage.getItem("ee-default-v1")==="en"');b.call('Page.reload');time.sleep(.25);b.ready();b.check('document.documentElement.lang==="en"');
    b.click('#nav-sources');b.field('preset','ar');b.check('document.documentElement.lang==="ar" && localStorage.getItem("ee-default-v1")==="ar"');b.call('Page.reload');time.sleep(.25);b.ready();b.check('document.documentElement.lang==="ar"');
    mobile=[]
    for width in (320,390):
     b.size(width,844,True)
     for lang in ('ar','en'):
      if b.js('document.documentElement.lang')!=lang:b.click('#lang')
      for v in ('overview','series','comparison','simulation','analyses','sources'):
       b.click('#nav-'+v); bw=b.js('({actual:document.documentElement.scrollWidth,expected:innerWidth})');assert bw['actual']==bw['expected']==width,(v,lang,width,bw);mobile.append([width,lang,v])
       if width==390 and ((lang=='ar' and v in ('overview','comparison')) or (lang=='en' and v=='simulation')):b.shot('mobile-'+v+'-'+lang)
    b.call('Runtime.getIsolateId'); errs=[e for e in b.events if e['method']=='Runtime.exceptionThrown' or (e['method']=='Log.entryAdded' and e['params']['entry']['level']=='error') or (e['method']=='Runtime.consoleAPICalled' and e['params']['type']=='error')]; net=[e['params']['request']['url'] for e in b.events if e['method']=='Network.requestWillBeSent' and e['params']['request']['url'].startswith(('https:','http:','ws:','wss:'))];assert not errs,errs;assert not net,net
    (HERE/'browser-output.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));
    stat=dict(browser=b.call('Browser.getVersion')['product'], analyses_per_language=152,navigation_languages=['ar','en'], control_state_exercises=controls,mobile_view_checks=len(mobile), javascript_errors=len(errs),remote_network_requests=len(net),screenshots=len(list(DISPLAY.glob('*.png'))));(HERE/'browser-test-results.json').write_text(json.dumps(stat,indent=2)); print(json.dumps(stat,indent=2));
   finally:
    p.terminate()
    try:p.wait(timeout=4)
    except subprocess.TimeoutExpired:p.kill();p.wait()
if __name__=='__main__':main()
