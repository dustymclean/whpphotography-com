"""Make every price on the site match Hunter's live Cal.com page.

Run from anywhere:  python3 tools/sync-prices.py
It reads https://cal.com/hunterporter, takes "Starting at $X" from each session, and
updates the service pages, session cards, town pages, packages and structured data.
Then run tools/validate-seo.py.
"""
import html,json,re,sys,urllib.request
from pathlib import Path
root=Path(__file__).resolve().parent.parent
src=Path(sys.argv[1]).read_text() if len(sys.argv)>1 else urllib.request.urlopen(urllib.request.Request('https://cal.com/hunterporter',headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read().decode()
live={}
for card in src.split('data-testid="event-type-link"')[1:] if 'data-testid="event-type-link"' in src else re.split(r'(?=<a [^>]*href="/hunterporter/)',src)[1:]:
    s=re.search(r'/hunterporter/([a-z0-9-]+)',card);p=re.search(r'starting at \$([\d,]+)',card.split('</a>')[0],re.I)
    if s and p and s[1] not in live:live[s[1]]=int(p[1].replace(',',''))
if len(live)<115:sys.exit(f'Only {len(live)} prices found on Cal.com; page format may have changed. Nothing was updated.')
usd=lambda n:f'${n:,}'
old={}
for s in live:
    f=root/f'{s}.html'
    if not f.exists():print('No page for',s);continue
    t=f.read_text();m=re.search(r'<strong>Starting price:</strong> \$([\d,]+)',t)
    if not m:print('No price on page',s);continue
    o=int(m[1].replace(',',''));old[s]=o
    if o!=live[s]:
        t=re.sub(re.escape(usd(o))+r'(?![\d,]*\d)',usd(live[s]).replace('\\',''),t)
        t=t.replace(f'"minPrice": {o},',f'"minPrice": {live[s]},');f.write_text(t)
package={'Mini Portrait Session':['mini-portrait-session'],'Signature Photography Session':['signature-portrait-session'],'Premium Photography Experience':['premium-portrait-session'],'Family Photography':['family-photography'],'Couples & Engagement':['couples-photography','engagement-photography'],'Children’s Portraits':['childrens-portrait-photography'],'Maternity':['maternity-photography'],'Senior & Graduation':['senior-portrait-photography','graduation-portrait-photography'],'Pageant & Professional Headshots':['pageant-headshots','professional-headshots'],'Individual & Lifestyle':['individual-portrait-photography','lifestyle-photography'],'Outdoor Adventure':['outdoor-adventure-photography'],'Pet & Family':['pet-and-family-photography'],'Business & Personal Branding':['business-branding-photography','personal-branding-photography']}
rate={n:min(live[s] for s in l) for n,l in package.items()}
low=min(live.values())
one={'outdoor-adventure-photographer-north-mississippi.html':'Outdoor Adventure','branding-photographer-north-mississippi.html':'Business & Personal Branding','pet-family-photographer-north-mississippi.html':'Pet & Family'}
def ld(m):
    d=json.loads(m[2])
    for n in d.get('@graph',[]):
        if n.get('@type')=='Offer' and n.get('name') in rate and 'priceSpecification' in n:
            n['description']=re.sub(r'From \$[\d,]+',lambda _:'From '+usd(rate[n['name']]),n['description']);n['priceSpecification']['minPrice']=rate[n['name']]
    return m[1]+json.dumps(d,ensure_ascii=False)+m[3]
for f in list(root.glob('*.html'))+[root/'llms.txt',root/'llms-full.txt']:
    t=a=f.read_text()
    t=re.sub(r'(<span data-price="([a-z0-9-]+)">from )\$[\d,]+',lambda m:m[1]+usd(live[m[2]]) if m[2] in live else m[0],t)
    for n,r in rate.items():
        e=html.escape(n,quote=False)
        t=re.sub(r'(<h3>'+re.escape(e)+r'</h3>(?:<p[^>]*>|<[^>]+>)*From )\$[\d,]+',lambda m:m[1]+usd(r),t)
        t=re.sub(r'(\*\*'+re.escape(n)+r'\*\* — From )\$[\d,]+',lambda m:m[1]+usd(r),t)
    if f.name in one:t=re.sub(r'From \$[\d,]+(?= \d+-minute photoshoot)',lambda m:'From '+usd(rate[one[f.name]]),t)
    b=rate['Business & Personal Branding']
    t=re.sub(r'(Business branding:</strong> from )\$\d[\d,]*\d,?',lambda m:m[1]+usd(b)+',',t)
    t=re.sub(r'(branding session for your website and social media starts at )\$[\d,]+',lambda m:m[1]+usd(b),t)
    t=re.sub(r'(full sessions from )\$[\d,]+',lambda m:m[1]+usd(min(rate['Signature Photography Session'],rate['Individual & Lifestyle'])),t)
    t=re.sub(r'"priceRange": "\$[\d,]+ and up"',f'"priceRange": "{usd(low)} and up"',t)
    if '"priceSpecification"' in t and f.name=='book.html':t=re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)',ld,t,flags=re.S)
    if t!=a:f.write_text(t)
f=root/'business-facts.json';d=json.loads(f.read_text())
for s in d['services']:
    if s['name'] in rate:s['minimum']=rate[s['name']];s['rate']=re.sub(r'\$[\d,]+',lambda _:usd(rate[s['name']]),s['rate'])
f.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
ch=[(s,old[s],live[s]) for s in old if old[s]!=live[s]]
print(f'{len(live)} live prices read; {len(ch)} changed.')
for c in ch:print('  %s: $%s -> $%s'%c)
