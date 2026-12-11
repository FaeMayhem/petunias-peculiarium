"""Builds sources.html: the library's reference shelf. Every source and every 'see more online' link from every episode page, grouped by episode, newest first.
Run after adding or changing an episode page:  python3 tools/build_sources.py"""
import os, re, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORDER = ['ep05-worth-his-weight-in-dimes', 'bonus-padihershef', 'ep04-turkey-for-mr-littlefield', 'ep03-ether-dome', 'ep02-lady-in-black', 'bonus-spider-diary', 'ep01-forty-feet-down', 'ep01-footnotes-pickwick']
def section(src, h2):
    m = re.search(r'<h2>' + re.escape(h2) + r'</h2>\s*(<(ol|ul)[^>]*>.*?</\2>)', src, re.S)
    return m.group(1) if m else ''
def main():
    tpl = open(os.path.join(ROOT, 'transcripts.html')).read()
    parts = []
    for slug in ORDER + sorted(f[:-5] for f in os.listdir(os.path.join(ROOT, 'episodes')) if f.endswith('.html') and not f.startswith('_') and f[:-5] not in ORDER):
        src = open(os.path.join(ROOT, 'episodes', slug + '.html')).read()
        title = html.unescape(re.search(r'<title>([^|<]*)', src).group(1)).strip()
        kind = 'Bonus' if slug.startswith('bonus') else 'Episode ' + str(int(slug[2:4]))
        more = section(src, 'See more online'); srcs = section(src, 'Sources')
        rec = ''.join(section(src, h) for h in ('Record and legend', 'Read the trial for yourself'))
        if not (more or srcs): continue
        body = f'<details class="shelf"><summary><span class="kind">{kind}</span> {html.escape(title)} <a class="ep" href="episodes/{slug}.html">episode page</a></summary>'
        if srcs: body += '<h3>Sources</h3>' + srcs
        if rec: body += '<h3>Primary records</h3>' + rec
        if more: body += '<h3>To read and look at online</h3>' + more
        parts.append(body + '</details>')
    main_html = ('<main class="wrap">\n    <p>Everything Petunia read for each episode, so you can read it too. Tap an episode to open its shelf.</p>\n    '
                 + '\n    '.join(parts) + '\n  </main>')
    out = re.sub(r'<main class="wrap">.*?</main>', lambda m: main_html, tpl, flags=re.S)
    out = out.replace('Transcripts | ', 'The reference shelf | ').replace('<h1>Transcripts</h1>', '<h1>The reference shelf</h1>')
    out = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', r'\1Every source and further reading for every episode of Petunia&#x27;s Peculiarium.', out)
    out = re.sub(r'<p class="tagline plain">[^<]*</p>', '<p class="tagline plain">Every source, for every episode, in one place.</p>', out)
    out = out.replace(' aria-current="page"', '')
    css = ('<style>.shelf{border:1px solid rgba(200,170,110,.35);border-radius:6px;margin:.8em 0;padding:.2em .9em;background:rgba(0,0,0,.18)}'
           '.shelf summary{cursor:pointer;padding:.6em 0;font-size:1.08em}.shelf summary .kind{opacity:.7;font-size:.85em;margin-right:.4em}'
           '.shelf summary .ep{font-size:.8em;margin-left:.5em}.shelf h3{margin:.9em 0 .3em;font-size:1em;opacity:.85}.shelf li{margin:.35em 0}.shelf .why{opacity:.75;font-size:.92em}</style>')
    out = out.replace('</head>', '  ' + css + '\n</head>', 1)
    open(os.path.join(ROOT, 'sources.html'), 'w').write(out)
if __name__ == '__main__': main()
