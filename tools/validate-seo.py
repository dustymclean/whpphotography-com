"""Validate WHP static site SEO and internal links, using the standard library."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import json,re,xml.etree.ElementTree as ET
root=Path(__file__).resolve().parent.parent
base='https://www.whpphotography.com/'
ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9','i':'http://www.google.com/schemas/sitemap-image/1.1'}
tree=ET.parse(root/'sitemap.xml')
urls=[x.text for x in tree.findall('.//s:loc',ns)]
images=[x.text for x in tree.findall('.//i:loc',ns)]
assert len(urls)==len(set(urls)), 'Duplicate sitemap URLs'
class Links(HTMLParser):
 def __init__(self): super().__init__();self.links=[]
 def handle_starttag(self,tag,attrs):
  for k,v in attrs:
   if k in ('href','src','poster','data-full') and v:self.links.append(v)
def path_for(u):
 x=urlsplit(u)
 if x.scheme and x.scheme not in ('http','https'):return None
 if x.netloc and x.netloc not in ('whpphotography.com','www.whpphotography.com'):return None
 if not x.path:return None
 return root/(unquote(x.path).lstrip('/') or 'index.html')
def content_file(u):return root/(unquote(urlsplit(u).path).lstrip('/') or 'index.html')
fail=[]
for u in urls:
 f=content_file(u)
 if not f.is_file():fail.append(f'{u}: missing page');continue
 s=f.read_text()
 for label,pat in [('title',r'<title>.*?</title>'),('description',r'<meta name="description"[^>]*>'),('canonical',r'<link rel="canonical"[^>]*>')]:
  if len(re.findall(pat,s,re.S))!=1:fail.append(f'{f.name}: invalid {label} count')
 if f'<link rel="canonical" href="{u}">' not in s:fail.append(f'{f.name}: incorrect canonical')
 if 'content="noindex' in s:fail.append(f'{f.name}: noindex in sitemap')
 for data in re.findall(r'<script type="application/ld\+json">([\s\S]*?)</script>',s):
  try:
   g=json.loads(data)['@graph'];ids=[n['@id'] for n in g if '@id' in n]
   if len(ids)!=len(set(ids)):fail.append(f'{f.name}: duplicate structured-data IDs')
  except Exception as err:fail.append(f'{f.name}: JSON-LD {err}')
 a=Links();a.feed(s)
 for link in a.links:
  p=path_for(link)
  if p and not p.exists() and link!='/':fail.append(f'{f.name}: missing link {link}')
for u in images:
 if not content_file(u).is_file():fail.append(f'Missing image: {u}')
json.loads((root/'site.webmanifest').read_text())
if fail:raise SystemExit('\n'.join(sorted(set(fail))))
print(f'PASS: {len(urls)} canonical pages, {len(images)} portfolio images, internal assets, metadata, XML and JSON-LD.')
