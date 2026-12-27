from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlsplit
from datetime import datetime,timezone
import json,time,re
RAW=Path('raw'); RAW.mkdir(exist_ok=True)
ROOT='https://storage.googleapis.com/earthengine-stac/catalog/catalog.json'
RULES={s:f'https://raw.githubusercontent.com/google/earthengine-catalog/main/{s}_datasets.jsonnet' for s in ('non_commercial','share_alike')}
RULES['repository-license']='https://raw.githubusercontent.com/google/earthengine-catalog/main/LICENSE'
RULES['repository-readme']='https://raw.githubusercontent.com/google/earthengine-catalog/main/README.md'

def grab(pair):
 key,url=pair
 if not (re.fullmatch(r'[\w/.\-]+',key) and '..' not in key): raise ValueError(key)
 p=RAW/key; p.parent.mkdir(exist_ok=True,parents=True)
 for i in range(3):
  try:
   with urlopen(url,timeout=15) as z: b=z.read(); headers={k:z.headers.get(k) for k in ('ETag','Last-Modified','x-goog-generation')}
   obj=json.loads(b) if key.endswith('.json') else None
   p.write_bytes(b); return dict(file=key,url=url,**headers),obj
  except Exception as e:
   time.sleep(0.2*(i+1)); err=str(e)
 return dict(file=key,url=url,error=err),None

def children(obj):
 for l in obj['links']:
  if l['rel']!='child': continue
  u=urlsplit(l['href']); assert u.scheme=='https' and u.netloc=='storage.googleapis.com' and u.path.startswith('/earthengine-stac/catalog/') and not u.query
  yield u.path.removeprefix('/earthengine-stac/catalog/'),l['href']

def run():
 m,root=grab(('root.json',ROOT)); assert root
 info=[m]; queue=list(children(root)); seen={k for k,u in queue}
 with ThreadPoolExecutor(max_workers=24) as pool:
  while queue:
   print('requesting',len(queue),flush=True); allitems=list(pool.map(grab,queue)); queue=[]
   for m,o in allitems:
    info.append(m)
    if o and o['type']=='Catalog':
     for pair in children(o):
      if pair[0] not in seen: seen.add(pair[0]); queue.append(pair)
  info.extend(m for m,o in pool.map(grab,[(s,x) for s,x in RULES.items()]))
 out={'retrieved':datetime.now(timezone.utc).isoformat(),'root':ROOT,'files':info,'stac':root['stac_version']}
 Path('manifest.json').write_text(json.dumps(out,indent=2))
 print('files',len(info),'errors',[r for r in info if 'error' in r],flush=True)
if __name__=='__main__':run()
