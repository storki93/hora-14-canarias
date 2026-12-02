import json,re,urllib.request,xml.etree.ElementTree as E
from datetime import datetime
from email.utils import format_datetime,parsedate_to_datetime
from pathlib import Path
with urllib.request.urlopen('https://fapi-top.prisasd.com/podcast/playser/hora_14_canarias.xml',timeout=45) as response:
    episodes=json.load(response)['data']
ns='http://www.itunes.com/dtds/podcast-1.0.dtd'
E.register_namespace('itunes',ns)
r=E.Element('rss',version='2.0')
c=E.SubElement(r,'channel')
def put(e,k,v): E.SubElement(e,k).text=str(v)
page='https://cadenaser.com/podcast/radio-club-tenerife/hora-14-canarias/2338/'
for k,v in dict(title='Hora 14 Canarias',link=page,description='Toda la actualidad de Canarias en el informativo de mediodía de Cadena SER. Las principales noticias de las islas, política, economía, sociedad y acontecimientos de interés regional, con la información de Radio Club Tenerife y la red de emisoras de la SER en Canarias.',language='es-es').items(): put(c,k,v)
E.SubElement(c,f'{{{ns}}}image',href='https://sdmedia.playser.cadenaser.com/playser/image/20249/05/1725531917666_771.png')
p=Path('docs/feed.xml')
items={i.findtext('guid'):i for i in E.parse(p).findall('channel/item')} if p.exists() else {}
count=0
for a in episodes:
    title=a.get('rss_title') or ''
    if not re.fullmatch(r'Hora 14 (?:Fin de semana )?Canarias \(\d{2}/\d{2}/\d{4}\)',title,re.I): continue
    asset=next((b for b in a.get('asset',[]) if b.get('mimetype') in ('audio/mp3','audio/mpeg') and b.get('size') and b.get('url')),None)
    if not asset: continue
    i=E.Element('item')
    guid='cadena-ser:'+str(a['id'])
    for k,v in dict(title=title,link=page,description=title,pubDate=format_datetime(datetime.fromisoformat(a['publication_date_start']))).items(): put(i,k,v)
    E.SubElement(i,'guid',isPermaLink='false').text=guid
    E.SubElement(i,'enclosure',url=asset['url'][0]['url'],length=str(asset['size']),type='audio/mpeg')
    items[guid]=i
    count+=1
if not count: raise ValueError('No complete episodes found')
c.extend(sorted(items.values(),key=lambda i:parsedate_to_datetime(i.findtext('pubDate')),reverse=True))
E.indent(r)
tmp=p.with_suffix('.tmp')
E.ElementTree(r).write(tmp,encoding='utf-8',xml_declaration=True)
tmp.replace(p)
print(len(items),c.find('item/title').text)
