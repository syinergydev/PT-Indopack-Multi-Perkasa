import re, os, sys, json, urllib.parse
from html.parser import HTMLParser
ROOT='/home/claude/indopack-site'
pages=[f for f in os.listdir(ROOT) if f.endswith('.html')]
ids={}; refs=[]
class P(HTMLParser):
    def __init__(s,f): super().__init__(); s.f=f; s.ids=set(); s.refs=[]
    def handle_starttag(s,t,a):
        a=dict(a)
        if 'id' in a: s.ids.add(a['id'])
        for k in ('href','src'):
            if k in a: s.refs.append((k,a[k]))
        if 'srcset' in a:
            for part in a['srcset'].split(','): s.refs.append(('src',part.strip().split()[0]))
        if 'data-src' in a: s.refs.append(('src',a['data-src']))
        if 'data-lightbox' in a: s.refs.append(('src',a['data-lightbox']))
bad=[]
parsed={}
for f in pages:
    p=P(f); p.feed(open(os.path.join(ROOT,f)).read()); parsed[f]=p
for f,p in parsed.items():
    for k,v in p.refs:
        if re.match(r'(https?:|mailto:|tel:|data:)',v): continue
        path,_,frag=v.partition('#'); path=path.split('?')[0]
        path=urllib.parse.unquote(path)
        tgt=path or f
        if path and not os.path.exists(os.path.join(ROOT,path)): bad.append((f,v,'missing file')); continue
        if frag and tgt.endswith('.html') and frag not in parsed[tgt].ids: bad.append((f,v,'missing anchor'))
print('pages',len(pages),'problems',len(bad))
for b in bad: print(b)
