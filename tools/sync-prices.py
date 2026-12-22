"""Make every price on the site match tools/prices.json (slug -> starting price in USD).

tools/prices.json must match the prices shown on cal.com/hunterporter/<slug>.
Run from anywhere: python3 tools/sync-prices.py, then python3 tools/validate-seo.py
"""
from pathlib import Path
import json,re
root=Path(__file__).resolve().parent.parent
P=json.loads((root/'tools/prices.json').read_text())
low=min(P.values())
OLD=r'\$(?!10\b)\d+(?:,\d{3})*'  # $10 is the onsite print price, never a session price
# A listing row: link to <slug>.html, then a "... from $N" label
row=re.compile(r'(href="([a-z0-9-]+)\.html"[^>]*><strong>[^<]*</strong>(?:</a>)?<span>[^<]*?from )\$\d+(?:,\d{3})*')
# Package cards that cover one booking type; combined cards (Senior & Graduation etc.) are set by hand
PACK={'Outdoor Adventure':'outdoor-adventure-photography','Pet &(?:amp;)? Family':'pet-and-family-photography','Business &(?:amp;)? Personal Branding':'business-branding-photography'}
PAGE={'outdoor-adventure-photographer-north-mississippi':'outdoor-adventure-photography','pet-family-photographer-north-mississippi':'pet-and-family-photography','branding-photographer-north-mississippi':'business-branding-photography'}
PHRASE=[(r'(branding session for your website and social media starts at )\$\d+(?:,\d{3})*','business-branding-photography'),(r'(Business branding:</strong> from )\$\d+(?:,\d{3})*','business-branding-photography')]
def cards(t,stem):
    for name,slug in PACK.items():
        t=re.sub(r'((?:<h3>|"name": "|\*\*)'+name+r'(?:</h3>|"|\*\*)(?:(?!From \$).){0,60}?From )\$\d+(?:,\d{3})*',lambda m:m[1]+f'${P[slug]}',t,flags=re.S)
    if stem in PAGE: t=re.sub(r'From \$\d+(?:,\d{3})*(?= (?:<span>)?\d+-minute)',f'From ${P[PAGE[stem]]}',t)
    for pat,slug in PHRASE: t=re.sub(pat,lambda m:m[1]+f'${P[slug]}',t)
    # a schema offer's minPrice always follows its own "From $N" description
    return re.sub(r'("description": "From \$(\d+)[^"]*", "priceSpecification": \{[^}]*"minPrice": ?)\d+',r'\1\2',t)
changed=[]
for f in sorted([*root.glob('*.html'),*root.glob('llms*.txt'),root/'business-facts.json']):
    s=t=f.read_text(); slug=f.stem
    if slug in P:
        t=re.sub(OLD+r'(?=\D)',lambda m:f'${P[slug]}',t)
        t=re.sub(r'("minPrice": ?)\d+',rf'\g<1>{P[slug]}',t)
    t=re.sub(r'"priceRange": "[^"]*"',f'"priceRange": "${low} and up"',t)
    t=row.sub(lambda m:m[1]+f'${P[m[2]]}' if m[2] in P else m[0],t)
    if slug not in P: t=cards(t,slug)
    if f.name=='business-facts.json':
        d=json.loads(t)
        for x in d['services']:
            n=re.search(r'\$(\d+)',x['rate']); x['minimum']=int(n[1]) if n else x['minimum']
        t=json.dumps(d,indent=2,ensure_ascii=False)+('\n' if s.endswith('\n') else '')
    if t!=s: f.write_text(t); changed.append(f.name)
print(len(changed),'files updated')
