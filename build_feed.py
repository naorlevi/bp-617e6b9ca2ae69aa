#!/usr/bin/env python3
"""Regenerate feed.xml from episodes.json. Usage: build_feed.py BASE_URL"""
import json, sys, os, email.utils, html
from datetime import datetime, timezone
from xml.sax.saxutils import escape
base = sys.argv[1].rstrip('/')
here = os.path.dirname(os.path.abspath(__file__))
eps = json.load(open(os.path.join(here, 'episodes.json'), encoding='utf-8'))
eps.sort(key=lambda e: e['pubdate_ts'], reverse=True)
def cd(s): return '<![CDATA[' + s.replace(']]>', ']]]]><![CDATA[>') + ']]>'
out = ['<?xml version="1.0" encoding="UTF-8"?>',
'<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:content="http://purl.org/rss/1.0/modules/content/" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:podcast="https://podcastindex.org/namespace/1.0">',
'<channel>',
'<title>פודקאסט ספרים</title>',
f'<link>{base}/</link>',
f'<atom:link href="{base}/show.rss" rel="self" type="application/rss+xml"/>',
'<language>he</language>',
'<description>סיכומי ספרים בעברית, עם כל העלילה, הדמויות והרעיונות המרכזיים.</description>',
'<itunes:author>פודקאסט ספרים</itunes:author>',
'<itunes:summary>סיכומי ספרים בעברית, עם כל העלילה, הדמויות והרעיונות המרכזיים.</itunes:summary>',
'<itunes:explicit>false</itunes:explicit>',
'<itunes:owner><itunes:name>פודקאסט ספרים</itunes:name><itunes:email>podcast@example.com</itunes:email></itunes:owner>',
'<itunes:type>episodic</itunes:type>',
f'<itunes:image href="{base}/cover.jpg"/>',
'<itunes:category text="Arts"><itunes:category text="Books"/></itunes:category>',
'<image><url>%s/cover.jpg</url><title>פודקאסט ספרים</title><link>%s/</link></image>' % (base, base)]
def pub(ts): return datetime.fromtimestamp(ts, timezone.utc).strftime('%a, %d %b %Y %H:%M:%S +0000')
for e in eps:
    url = f"{base}/episodes/{e['slug']}.mp3"
    page = f"{base}/episodes/{e['slug']}.html"
    short = f"פרק מספר {e['num']}: {e['title']}. סיכום מלא של הספר בעברית, כולל העלילה, הדמויות והרעיונות המרכזיים. התמליל המלא זמין בקישור."
    body = ''.join('<p>%s</p>\n' % html.escape(p).replace('\n', '<br/>') for p in e['transcript'].split('\n\n'))
    open(os.path.join(here, 'episodes', e['slug'] + '.html'), 'w', encoding='utf-8').write(
      '<!DOCTYPE html><html lang="he" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
      '<title>%s</title><style>body{font-family:sans-serif;max-width:40em;margin:1em auto;padding:0 1em;line-height:1.7;font-size:1.1em}</style></head><body><h1>%s</h1>\n%s</body></html>\n'
      % (html.escape(e['title']), html.escape(e['title']), body))
    out += ['<item>',
      f"<title>{escape(e['title'])}</title>",
      f"<link>{page}</link>",
      f"<description>{cd(short)}</description>",
      f"<itunes:summary>{escape(short)}</itunes:summary>",
      f'<enclosure url="{url}" length="{e["length"]}" type="audio/mpeg"/>',
      f"<guid isPermaLink=\"false\">{escape(e['guid'])}</guid>",
      f"<pubDate>{pub(e['pubdate_ts'])}</pubDate>",
      f"<itunes:duration>{e['duration']}</itunes:duration>",
      f"<itunes:author>פודקאסט ספרים</itunes:author>",
      f"<itunes:episode>{e['num']}</itunes:episode>",
      '<itunes:episodeType>full</itunes:episodeType>',
      '<itunes:explicit>false</itunes:explicit>',
      f'<podcast:transcript url="{page}" type="text/html" language="he"/>',
      '</item>']
out += ['</channel>', '</rss>']
data = '\n'.join(out) + '\n'
for fn in ('show.rss', 'feed.xml'):
    open(os.path.join(here, fn), 'w', encoding='utf-8').write(data)
# jsDelivr variant: media + cover + feed self-link on jsDelivr (correct MIME types); transcript pages stay on github.io
repo = base.rstrip('/').split('/')[-1]; user = base.split('//')[1].split('.')[0]
jsd = f'https://cdn.jsdelivr.net/gh/{user}/{repo}'
j = data.replace(f'{base}/show.rss', f'{jsd}/jsd.rss').replace(f'{base}/cover.jpg', f'{jsd}/cover.jpg')
j = j.replace(f'enclosure url="{base}/episodes/', f'enclosure url="{jsd}/episodes/')
open(os.path.join(here, 'jsd.rss'), 'w', encoding='utf-8').write(j)
# lite variant (github.io): minimal tag set, to separate "parser dislikes something" from "domain problem"
import re as _re
l = data
for pat in (r'<atom:link[^>]*/>\n', r'<image>.*?</image>\n', r'<link>[^<]*</link>\n', r'<podcast:transcript[^>]*/>\n',
            r'<itunes:episodeType>[^<]*</itunes:episodeType>\n', r'<itunes:type>[^<]*</itunes:type>\n', r'<itunes:owner>.*?</itunes:owner>\n'):
    l = _re.sub(pat, '', l, flags=_re.S)
l = l.replace(' xmlns:content="http://purl.org/rss/1.0/modules/content/" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:podcast="https://podcastindex.org/namespace/1.0"', '')
open(os.path.join(here, 'lite.rss'), 'w', encoding='utf-8').write(l)
print('feed.xml written,', len(eps), 'episodes')
