"""SEO check for a folder of built HTML pages (works for any static site).

    python3 tools/seo_check.py            # this repo
    python3 tools/seo_check.py path/to/site

For every page it reports the title and description length, the number of h1 headings, the words of visible text,
photos without alt text or missing photo files, broken internal links and anchors, and the structured data types.
It checks that the structured data parses, that product offers are complete, that FAQ questions in the data are
visible on the page, and that every sitemap entry and sitemap photo exists. Pages with "noindex" skip the length checks.
See docs/SEO-PLAYBOOK.md for the rules behind each check.
"""
import json, re, sys, pathlib
from html.parser import HTMLParser
from urllib.parse import urlparse

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.')
PAGES = sorted(ROOT.glob('*.html'))
TITLE = (30, 70)       # characters; Google shows about 60
DESC = (70, 165)       # characters; Google shows about 155
problems, notes = [], []


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.h1, self.imgs, self.links, self.ids, self.ld, self.text = 0, [], [], set(), [], []
        self.title, self._in_title, self._ld, self._skip = '', False, None, 0

    def handle_starttag(self, tag, a):
        a = dict(a)
        if 'id' in a: self.ids.add(a['id'])
        if tag == 'h1': self.h1 += 1
        if tag == 'img': self.imgs.append(a)
        if tag == 'a' and 'href' in a: self.links.append(a['href'])
        if tag == 'title': self._in_title = True
        if tag == 'script':
            self._ld = [] if a.get('type') == 'application/ld+json' else None
            self._skip += 1
        if tag in ('style', 'svg'): self._skip += 1

    def handle_endtag(self, tag):
        if tag == 'title': self._in_title = False
        if tag == 'script':
            if self._ld is not None: self.ld.append(''.join(self._ld)); self._ld = None
            self._skip -= 1
        if tag in ('style', 'svg'): self._skip -= 1

    def handle_data(self, d):
        if self._in_title: self.title += d
        if self._ld is not None: self._ld.append(d)
        elif not self._skip: self.text.append(d)


def exists(url_path):
    """A site path like /half-wig, /half-wig.html or assets/x.jpg -> is there a file for it?"""
    path = url_path.split('#')[0].split('?')[0].lstrip('/')
    if path in ('', '.'): path = 'index.html'
    f = ROOT / path
    return f.is_file() or (ROOT / (path + '.html')).is_file() or (f.is_dir() and (f / 'index.html').is_file())


files = {p.name for p in PAGES}
for page in PAGES:
    html = page.read_text(encoding='utf-8')
    p = Page(); p.feed(html)
    name = page.name
    desc = re.search(r'<meta name="description" content="([^"]*)"', html)
    robots = re.search(r'<meta name="robots" content="([^"]*)"', html)
    private = bool(robots and 'noindex' in robots.group(1))
    words = len(' '.join(p.text).split())
    notes.append(f'{name:20} title {len(p.title):3}  desc {len(desc.group(1)) if desc else 0:3}  h1 {p.h1}  words {words:5}  photos {len(p.imgs):3}'
                 + ('  (noindex)' if private else ''))
    if p.h1 != 1: problems.append(f'{name}: {p.h1} h1 headings (want 1)')
    if not re.search(r'<link rel="canonical" href="https?://', html): problems.append(f'{name}: no canonical link')
    if not private:
        if not TITLE[0] <= len(p.title) <= TITLE[1]: problems.append(f'{name}: title is {len(p.title)} characters')
        if not desc or not DESC[0] <= len(desc.group(1)) <= DESC[1]: problems.append(f'{name}: description is {len(desc.group(1)) if desc else 0} characters')
    for im in p.imgs:
        if 'alt' not in im: problems.append(f'{name}: photo without alt text: {im.get("src")}')
    for m in re.finditer(r'(?:src|srcset|imagesrcset)="([^"]+)"', html):
        for part in m.group(1).split(','):
            v = part.strip().split(' ')[0]
            if v and not v.startswith(('http', 'data:', '//')) and not exists(v): problems.append(f'{name}: missing file {v}')
    for href in p.links:
        if href.startswith('#'):
            if href[1:] and href[1:] not in p.ids: problems.append(f'{name}: anchor {href} is not on the page')
        elif not href.startswith(('http', 'mailto:', 'tel:', '//', 'javascript:')) and not exists(href):
            problems.append(f'{name}: broken link {href}')
    for block in p.ld:
        try:
            data = json.loads(block)
        except ValueError as e:
            problems.append(f'{name}: structured data does not parse: {e}'); continue
        nodes = data.get('@graph', [data])
        notes.append(f'{"":20} structured data: {", ".join(str(n.get("@type")) for n in nodes)}')
        visible = ' '.join(' '.join(p.text).split())
        for n in nodes:
            t = n.get('@type')
            for prod in (n.get('hasVariant', []) if t == 'ProductGroup' else [n] if t == 'Product' else []):
                o = prod.get('offers', {})
                o = o[0] if isinstance(o, list) else o
                missing = [k for k in ('price', 'priceCurrency', 'availability') if not o.get(k)]
                if missing: problems.append(f'{name}: offer for {prod.get("name")} is missing {", ".join(missing)}')
            if t == 'ProductGroup':
                notes.append(f'{"":20} {n.get("name")}: {len(n.get("hasVariant", []))} variants')
            if t == 'FAQPage':
                qs = n.get('mainEntity', [])
                notes.append(f'{"":20} FAQ: {len(qs)} questions')
                for q in qs:
                    if ' '.join(q['name'].split()) not in visible: problems.append(f'{name}: FAQ question not visible on the page: {q["name"][:60]}')

sitemap = ROOT / 'sitemap.xml'
if sitemap.is_file():
    sm = sitemap.read_text(encoding='utf-8')
    for loc in re.findall(r'<loc>([^<]+)</loc>', sm):
        if not exists(urlparse(loc).path): problems.append(f'sitemap: {loc} has no page')
    for im in re.findall(r'<image:loc>([^<]+)</image:loc>', sm):
        if not exists(urlparse(im).path): problems.append(f'sitemap: photo {im} is missing')
else:
    problems.append('no sitemap.xml')
if not (ROOT / 'robots.txt').is_file():
    problems.append('no robots.txt')

print('\n'.join(notes))
print('\nPROBLEMS:\n- ' + '\n- '.join(problems) if problems else '\nNO PROBLEMS FOUND')
sys.exit(1 if problems else 0)
