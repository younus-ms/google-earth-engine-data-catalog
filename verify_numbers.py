"""Independent numeric audit. Reads raw JSON with sqlite/json_each; imports no application code."""
from collections import Counter
from pathlib import Path
from ast import literal_eval
import json,sqlite3,statistics,re
HERE=Path(__file__).resolve().parent

def expected():
 raw=HERE/'raw'; m=json.loads((HERE/'manifest.json').read_text()); yr=int(m['retrieved'][:4]); result={}; q=sqlite3.connect(':memory:').execute
 q('CREATE TABLE stac(path TEXT, doc TEXT)')
 items=[]
 for path in raw.glob('*/*.json'):
  if path.name=='catalog.json': continue
  obj=json.loads(path.read_bytes()); assert obj['type']=='Collection'
  items.append((path.parent.name,path.read_text()))
 for pair in items: q('INSERT INTO stac VALUES (?,?)',pair)
 for tab,file in [('noncom','non_commercial'),('alike','share_alike')]:
  q(f'CREATE TABLE {tab}(prefix TEXT)')
  for tok in literal_eval('['+(raw/file).read_text().split('\n[',1)[1].split(']',1)[0]+']'):
   q(f'INSERT INTO {tab} VALUES (?)',(tok,))
 q('''CREATE VIEW src AS SELECT path AS branch,json_extract(doc,'$.id') AS id,
 json_extract(doc,'$."gee:status"') AS status,json_extract(doc,'$.license') AS lic,
 json_extract(doc,'$."gee:categories"') AS topics,
 json_extract(doc,'$.extent.spatial.bbox[0][0]') AS w,json_extract(doc,'$.extent.spatial.bbox[0][1]') AS s,
 json_extract(doc,'$.extent.spatial.bbox[0][2]') AS e,json_extract(doc,'$.extent.spatial.bbox[0][3]') AS n,
 json_extract(doc,'$.extent.temporal.interval[0][0]') AS starts,json_extract(doc,'$.extent.temporal.interval[0][1]') AS ends,
 json_array_length(doc,'$.summaries."eo:bands"') AS bands FROM stac''')
 q('''CREATE VIEW enriched AS SELECT *, (w=-180 AND s=-90 AND e=180 AND n=90) AS world,
 (ends < starts) AS reversed,
 (lic IN ('CC-BY-NC-4.0','CC-BY-NC-SA-4.0','proprietary_non_commercial') OR EXISTS(SELECT 1 FROM noncom WHERE id=prefix OR instr(id,prefix||'/')=1)) AS nc,
 (lic IN ('CC-BY-SA-4.0','CC-BY-NC-SA-4.0','ODbL-1.0') OR EXISTS(SELECT 1 FROM alike WHERE id=prefix OR instr(id,prefix||'/')=1)) AS sa FROM src''')
 def count(condition='1',par=()):return q('SELECT count(*) FROM enriched WHERE '+condition,par).fetchone()[0]
 N=count(); assert count('id IS NULL')==0 and q('SELECT count(DISTINCT id) FROM enriched').fetchone()[0]==N
 def ratio(a,b):return 100*a/b if b else None
 base='? BETWEEN w AND e AND ? BETWEEN s AND n'; coords={'eg':(31.24,30.04),'ly':(13.19,32.89),'sd':(32.56,15.5),'ps':(34.47,31.5),'il':(34.78,32.09)}
 def at(c):return {x[0] for x in q('SELECT id FROM enriched WHERE world=0 AND '+base,coords[c])}
 egypt=at('eg');
 for c,r in coords.items():
  here=at(c);result['geo:'+c]=ratio(len(here),count(base,r));result['readygeo:'+c]=count('world=0 AND status=\'ready\' AND '+base,r)
  if c!='eg': result['overlap:'+c]=ratio(len(egypt.intersection(here)),len(egypt.union(here)))
 dep=count("status='deprecated'");
 topics=q('SELECT DISTINCT value FROM enriched, json_each(topics)').fetchall()
 for (topic,) in topics:
  has='EXISTS(SELECT * FROM json_each(topics) WHERE value=?)'; p=(topic,); tot=count(has,p); d=count(has+" AND status='deprecated'",p); result['share:'+topic]=ratio(tot,N); result['dep:'+topic]=ratio(d,tot)-ratio(dep-d,N-tot);
  result['cairo:'+topic]=ratio(count(has+' AND world=0 AND '+base,p+coords['eg']), count(has+' AND world=0',p));
  def dec(a,b):return count(has+' AND (reversed=0 OR ends IS NULL) AND cast(substr(starts,1,4) AS integer) BETWEEN ? AND ?',p+(a,b))
  result['time:'+topic]=dec(2010,2019)-dec(2000,2009); result['nc:'+topic]=ratio(count(has+' AND nc=1',p),tot)
  values=[x[0] for x in q('SELECT bands FROM enriched WHERE '+has+' AND bands IS NOT NULL',p)];result['bands:'+topic]=statistics.median(values) if values else None
 for branch,qty in q('SELECT branch,count(*) AS c FROM enriched GROUP BY branch ORDER BY c DESC,branch ASC LIMIT 8'):
  result['pub:'+branch]=ratio(qty,N)
 for stat,qty in q('SELECT status,count(*) FROM enriched GROUP BY status'):result['status:'+stat]=ratio(qty,N)
 common={'world':'world','open':'ends IS NULL','bad':'reversed','future':f"reversed=0 AND cast(substr(ends,1,4) AS integer)>{yr}",'noBands':'bands IS NULL','shareAlike':'sa','ncAll':'nc'}
 for k,v in common.items():result['global:'+k]=ratio(count(v),N)
 top=dict(catalog=N,world=count('world'),cairo=len(egypt),ready=count("status='ready'"), ncom=count('nc'),reversed=count('reversed'),open=count('ends IS NULL'))
 compare={k:[count(base,v),len(at(k)),count('world=0 AND status=\'ready\' AND '+base,v)] for k,v in coords.items()}
 series={}
 for y in range(2000,yr+1):
  series[y]=[count("substr(starts,1,4)=? AND coalesce(reversed,0)=0",(str(y),)),count('ends IS NOT NULL AND reversed=0 AND starts<? AND ends>=?',(str(y+1)+'-01-01T00:00:00Z',str(y)+'-01-01T00:00:00Z'))]
 return result,top,compare,series

def number(s):
 m=re.match(r'^[\s\u2066\u2067\u2068\u2069]*(-?[\d,]+(?:\.\d+)?)',s)
 if m:return float(m.group(1).replace(',',''))
 if s.strip() in {'—',''}:return None
 raise ValueError(s)

def match(display):
 result,top,compare,series=expected(); got=display['analyses']
 assert set(got)==set(result),(set(got)-set(result),set(result)-set(got))
 for k,exp in result.items():
  v=number(got[k]); assert (v is None and exp is None) or (v is not None and exp is not None and abs(v-exp)<0.0050000001),(k,v,exp)
 assert [number(x) for x in display['overview']]==[top['catalog'],top['cairo'],top['world'],len(result)]
 assert [[number(x) for x in r] for r in display['comparison']]==list(compare.values())
 for i,col in enumerate(['starts','overlap']):
  assert [[number(x) for x in row] for row in display[col]]==[[y,vs[i]] for y,vs in series.items()]
 assert [number(x) for x in display['time_projection']]==[top['cairo'],round(top['cairo']*12/60,2),min(top['cairo'],8*60//12)]
 assert [number(x) for x in display['readiness_projection']]==[top['ready'],top['catalog'],round(100*(top['ready']+25)/top['catalog'],2),max(0,(top['catalog']*90+99)//100-top['ready'])]
 return len(result),top,len(series)

if __name__=='__main__':
 path=HERE/'browser-output.json'; out=json.loads(path.read_text()); reports={k:match(v) for k,v in out.items()}; print(json.dumps(reports,ensure_ascii=False,indent=2))
