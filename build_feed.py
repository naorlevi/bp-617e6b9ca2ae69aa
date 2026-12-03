#!/usr/bin/env python3
"""Regenerate feed.xml from episodes.json. Usage: build_feed.py BASE_URL"""
import json, sys, os, email.utils
from xml.sax.saxutils import escape
base = sys.argv[1].rstrip('/')
here = os.path.dirname(os.path.abspath(__file__))
eps = json.load(open(os.path.join(here, 'episodes.json'), encoding='utf-8'))
eps.sort(key=lambda e: e['pubdate_ts'], reverse=True)
def cd(s): return '<![CDATA[' + s.replace(']]>', ']]]]><![CDATA[>') + ']]>'
out = ['<?xml version="1.0" encoding="UTF-8"?>',
'<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:content="http://purl.org/rss/1.0/modules/content/" xmlns:atom="http://www.w3.org/2005/Atom">',
'<channel>',
'<title>פודקאסט ספרים</title>',
f'<link>{base}/</link>',
f'<atom:link href="{base}/feed.xml" rel="self" type="application/rss+xml"/>',
'<language>he</language>',
'<description>סיכומי ספרים בעברית, עם כל העלילה, הדמויות והרעיונות המרכזיים.</description>',
'<itunes:author>פודקאסט ספרים</itunes:author>',
'<itunes:summary>סיכומי ספרים בעברית, עם כל העלילה, הדמויות והרעיונות המרכזיים.</itunes:summary>',
'<itunes:explicit>false</itunes:explicit>',
'<itunes:type>episodic</itunes:type>',
'<itunes:block>yes</itunes:block>',
f'<itunes:image href="{base}/cover.jpg"/>',
'<itunes:category text="Arts"><itunes:category text="Books"/></itunes:category>',
'<image><url>%s/cover.jpg</url><title>פודקאסט ספרים</title><link>%s/</link></image>' % (base, base)]
for e in eps:
    url = f"{base}/episodes/{e['slug']}.mp3"
    out += ['<item>',
      f"<title>{escape(e['title'])}</title>",
      f"<description>{cd(e['transcript'])}</description>",
      f"<itunes:summary>{cd(e['transcript'])}</itunes:summary>",
      f'<enclosure url="{url}" length="{e["length"]}" type="audio/mpeg"/>',
      f"<guid isPermaLink=\"false\">{escape(e['guid'])}</guid>",
      f"<pubDate>{email.utils.formatdate(e['pubdate_ts'])}</pubDate>",
      f"<itunes:duration>{e['duration']}</itunes:duration>",
      f"<itunes:author>פודקאסט ספרים</itunes:author>",
      f"<itunes:episode>{e['num']}</itunes:episode>",
      '<itunes:explicit>false</itunes:explicit>',
      '</item>']
out += ['</channel>', '</rss>']
open(os.path.join(here, 'feed.xml'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('feed.xml written,', len(eps), 'episodes')
