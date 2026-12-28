#!/usr/bin/env python3
"""Builds the Books section of katianacordoba.com.

From livres/_src/ (one JSON text per language, plus reader.html, the page-turning reader):
  * one Books page per language     livres/ · livres/en/ · livres/es/
  * the online book per language    livres/<slug>/ · livres/en/<slug>/ · livres/es/<slug>/
  * a PDF beside each online book   (needs Google Chrome + playwright + pypdf; skipped with --no-pdf)
  * the "Books" link in the menu of the three home pages, and the addresses in sitemap.xml
Run:  python3 tools/build_books.py [--no-pdf]
The texts are never rewritten: the script only turns them into pages.
"""
import base64, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_blog as B

ROOT, SITE = B.ROOT, B.SITE
SRC = os.path.join(ROOT, 'livres', '_src')
LANGS = ['fr', 'en', 'es']
D = {
 'fr': dict(menu='Livres', h1='Les livres de <em>Katiana.</em>', title='Les livres de Katiana', slug='l-amour-est-ce-qui-est', pdf='L-amour-est-ce-qui-est.pdf',
   book='L’amour est ce qui est', ed='Deuxième édition, revue et corrigée', role='Accompagnement individuel et soins sonores', by='Par Katiana Cordoba', ch='Chapitre', toc='Table des matières',
   text=['Il parle d’amour, mais d’un amour différent de celui qu’on nous a appris. Il parle d’un état qui existe sous toutes nos définitions, un état qui apparaît chaque fois que rien en nous ne se dispute avec la réalité.',
         'Ce livre est né de conversations avec mon mari, dans notre salon.'],
   read='Lire le livre', dl='Télécharger le PDF', free='Gratuit. Il peut être partagé librement, en entier et sans modification.', other='Aussi en', names={'en': 'anglais', 'es': 'espagnol'}, alt='Couverture du livre L’amour est ce qui est'),
 'en': dict(menu='Books', h1='Books by <em>Katiana.</em>', title='Books by Katiana', slug='love-is-what-is', pdf='Love-Is-What-Is.pdf',
   book='Love Is What Is', ed='Second edition, revised', role='Individual Support and Sound Healing', by='By Katiana Cordoba', ch='Chapter', toc='Contents',
   text=['It is about love, though a different love from the one we were taught. It is about a state that exists beneath all our definitions, a state that appears whenever nothing in us is arguing with reality.',
         'This book was born from conversations with my husband, in our living room.'],
   read='Read the book', dl='Download the PDF', free='Free. It may be shared freely, whole and unchanged.', other='Also in', names={'fr': 'French', 'es': 'Spanish'}, alt='Cover of the book Love Is What Is'),
 'es': dict(menu='Libros', h1='Libros de <em>Katiana.</em>', title='Libros de Katiana', slug='el-amor-es-lo-que-es', pdf='El-amor-es-lo-que-es.pdf',
   book='El amor es lo que es', ed='Segunda edición, revisada y corregida', role='Acompañamiento individual y sonoterapia', by='Por Katiana Cordoba', ch='Capítulo', toc='Contenido',
   text=['Trata del amor, pero de un amor diferente al que nos enseñaron. Trata de un estado que existe debajo de todas nuestras definiciones, un estado que aparece cada vez que nada en nosotros está peleando con la realidad.',
         'Este libro nació de conversaciones con mi esposo, en la sala de nuestra casa.'],
   read='Leer el libro', dl='Descargar el PDF', free='Gratis. Se puede compartir libremente, entero y sin cambios.', other='También en', names={'fr': 'francés', 'en': 'inglés'}, alt='Portada del libro El amor es lo que es'),
}
def index_path(l): return 'livres/' if l == 'fr' else f'livres/{l}/'
def book_path(l): return index_path(l) + D[l]['slug'] + '/'
def load(l): return json.load(open(os.path.join(SRC, l + '.json'), encoding='utf-8'))
def write(p, s):
    p = os.path.join(ROOT, p); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(s)
def js(x): return json.dumps(x, ensure_ascii=False).replace('</', '<\\/')
FONTS = 'https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=EB+Garamond:ital,wght@0,400;0,500;1,400&display=swap'

CSS = '''<style>
.bk{display:grid;grid-template-columns:minmax(0,20rem) minmax(0,30rem);justify-content:center;align-items:center;gap:clamp(28px,6vw,72px);margin:0 auto}
.bk-c{display:block;border-radius:4px 10px 10px 4px;box-shadow:0 1px 2px rgb(90 50 70/.2),0 34px 60px -28px rgb(90 50 70/.6);transition:transform .35s ease}
.bk-c:hover{transform:translateY(-4px)}
.bk-c img{width:100%;height:auto;border-radius:inherit}
.bk h2{margin:0 0 4px;font-family:var(--serif);font-weight:600;font-size:clamp(2.1rem,1.6rem + 2vw,3rem);line-height:1.05;text-wrap:balance}
.bk-e{margin:0 0 18px;color:var(--olive);font-weight:500}
.bk p.t{margin:0 0 14px;font-size:1.1rem;line-height:1.65}
.bk-go{display:flex;flex-wrap:wrap;gap:10px;margin:24px 0 16px}
.bk-r{display:inline-flex;align-items:center;gap:8px;min-height:50px;padding:0 24px;border-radius:999px;background:var(--accent);color:#FFF8F4;font-weight:600;text-decoration:none}
.bk-r:hover{background:var(--accent-deep)}
.bk-r svg{width:18px;height:18px}
.bk-go .soft{min-height:50px;padding:0 20px}
.bk-n{margin:0 0 4px;color:var(--ink-soft);font-size:.98rem}
@media (max-width:720px){.bk{grid-template-columns:minmax(0,1fr)}.bk-c{width:min(16rem,72vw);margin:0 auto}}
@media (prefers-reduced-motion:reduce){.bk-c{transition:none}.bk-c:hover{transform:none}}
</style>
'''

def books_page(l):
    d, path = D[l], index_path(l); pre = '../' * path.count('/')
    alts = {k: index_path(k) for k in LANGS}
    b = B.rel(pre, book_path(l))
    also = ' · '.join(f'<a href="{B.rel(pre, book_path(k))}" hreflang="{B.T[k]["html"]}">{n}</a>' for k, n in d['names'].items())
    h = B.head(l, pre, f"{d['title']} · Katiana Cordoba", d['book'] + '. ' + d['text'][0], path, alts, extra=CSS)
    h = h.replace('assets/' + B.T[l]['share'], f'assets/share-livre-{l}.jpg')
    return h + B.topbar(l, pre, alts, on_books=True) + f'''<main id="main" class="page">
  <header class="bh"><h1>{d['h1']}</h1>{B.BLOOM}</header>
  <article class="bk">
    <a class="bk-c" href="{b}" tabindex="-1" aria-hidden="true"><img src="{pre}assets/livre-amour-{l}.webp" width="560" height="791" alt="{d['alt']}"></a>
    <div>
      <h2>{d['book']}</h2>
      <p class="bk-e">{d['ed']}</p>
      {''.join(f'<p class="t">{B.esc(B.typo(x, l))}</p>' for x in d['text'])}
      <div class="bk-go"><a class="bk-r" href="{b}">{d['read']} {B.ARROW}</a><a class="soft" href="{b}{d['pdf']}" download>{d['dl']}</a></div>
      <p class="bk-n">{d['free']}</p>
      <p class="bk-n">{d['other']} {also}</p>
    </div>
  </article>
</main>
''' + B.footer(l, pre)

def reader_page(l):
    d, path = D[l], book_path(l); pre = '../' * path.count('/')
    alts = {k: book_path(k) for k in LANGS}
    h = B.head(l, pre, f"{d['book']} · Katiana Cordoba", d['text'][0], path, alts, 'book')
    h = h[:h.index('<body>')].replace('assets/' + B.T[l]['share'], f'assets/share-livre-{l}.jpg')
    h = re.sub(r'<link rel="stylesheet" href="https://fonts[^>]*>\n<link rel="stylesheet" href="[^"]*blog\.css">\n', f'<link rel="stylesheet" href="{FONTS}">\n', h).replace('#FBF6F1', '#eadccb')
    cfg = dict(lang=l, docTitle=f"{d['book']} · Katiana Cordoba", cover={l: f'{pre}assets/livre-amour-{l}.jpg'}, author=f'{pre}assets/livre-auteure.jpg',
               links={k: B.rel(pre, book_path(k)) for k in LANGS}, home={l: B.rel(pre, index_path(l))}, pdf={l: d['pdf']})
    t = open(os.path.join(SRC, 'reader.html'), encoding='utf-8').read().replace('__BOOKS__', js({l: load(l)})).replace('__CFG__', js(cfg))
    i = t.rindex('<script>')
    return (h + '<body>\n' + t[:i] + f'<script src="{pre}assets/page-flip.js"></script>\n' + t[i:]
            + '<script data-goatcounter="https://katianacordoba.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>\n</body>\n</html>\n')

# ------------------------------------------------------------------ PDF ----
def pdfs():
    from playwright.sync_api import sync_playwright
    from pypdf import PdfReader, PdfWriter
    import io
    uri = lambda p: 'data:image/jpeg;base64,' + base64.b64encode(open(p, 'rb').read()).decode()
    fdir = os.environ.get('BOOK_FONTS')  # folder with @fontsource packages (offline build)
    face = ''.join("@font-face{font-family:'%s';font-style:%s;font-weight:%d;src:url(data:font/woff2;base64,%s)}" % (n, st, w, base64.b64encode(open(f'{fdir}/{k}/files/{k}-latin-{w}-{st}.woff2', 'rb').read()).decode())
        for n, k in (('Cormorant Garamond', 'cormorant-garamond'), ('EB Garamond', 'eb-garamond')) for st in ('normal', 'italic') for w in (400, 500, 600)) if fdir else f"@import url('{FONTS}');"
    css = face + '''@page{size:5.8in 8.2in}*{box-sizing:border-box}body{margin:0;font:11.5pt/1.5 "EB Garamond",serif;color:#33261f}
    p{margin:0;text-indent:1.4em;text-align:justify;hyphens:auto;orphans:2;widows:2}
    section{break-before:page}section:first-child{break-before:auto}.op{text-align:center;padding:.55in 0 .32in}.eb{font:500 11pt "Cormorant Garamond";letter-spacing:.2em;text-transform:uppercase;color:#6f7d5c}
    h2{font:500 23pt/1.12 "Cormorant Garamond";color:#8f3d2c;margin:.12in 0 .16in;text-wrap:balance}.ln{width:1.1in;height:1px;background:#b48f4c;margin:0 auto}
    .f{text-indent:0}.f::first-letter{font:600 37pt/.8 "Cormorant Garamond";float:left;color:#8f3d2c;padding:.05em .07em 0 0}
    .sm p{font-size:10pt;text-indent:0;text-align:left;margin-bottom:.12in;hyphens:none}.dd{padding-top:1in}.dd p{font-style:italic;text-indent:0;text-align:center;margin-bottom:.17in;hyphens:none}
    .tt{height:6.6in;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}.tt h1{font:500 36pt/1.05 "Cormorant Garamond";color:#8f3d2c;margin:0 0 .25in;max-width:3.6in;text-wrap:balance}
    .tc div{display:flex;gap:.12in;padding:.055in 0;border-bottom:1px dotted #c9b6a3}.tc span:nth-child(2){flex:1}.au p{text-indent:0;text-align:left;margin-bottom:.12in;hyphens:none}.au img{width:100%;display:block;margin-bottom:.16in}'''
    with sync_playwright() as pw:
        exe = '/usr/bin/google-chrome'
        br = pw.chromium.launch(**({'executable_path': exe} if os.path.exists(exe) else {})); pg = br.new_page()
        def pr(l, body, num=False, margin='.7in', extra=''):
            pg.set_content(f'<html lang="{B.T[l]["html"]}"><style>{css}{extra}</style><body>{body}</body></html>'); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(400)
            m = dict(top=margin, bottom=margin, left=margin, right=margin)
            k = dict(display_header_footer=True, header_template='<i></i>', footer_template='<div style="width:100%;text-align:center;font:9px Georgia,serif;color:#7a6559"><span class="pageNumber"></span></div>') if num else {}
            return PdfReader(io.BytesIO(pg.pdf(width='5.8in', height='8.2in', print_background=True, margin=m, **k)))
        for l in LANGS:
            d, bk = D[l], load(l); e = lambda s: B.esc(B.typo(s, l)); starts = []; w = PdfWriter(); parts = []
            for i, s in enumerate(bk['sections']):
                last = i == len(bk['sections']) - 1
                parts.append(f'<section class="{"au" if last else ""}"><div class="op">' + (f'<div class="eb">{d["ch"]} {s["num"]}</div>' if s.get('num') else '') + f'<h2>{e(s["title"])}</h2><div class="ln"></div></div>'
                    + (f'<img src="{uri(os.path.join(ROOT, "assets/livre-auteure.jpg"))}">' if last else '')
                    + ''.join(f'<p class="{"f" if j == 0 and not last else ""}">{e(p)}</p>' for j, p in enumerate(s['paras'])) + '</section>')
            n = 1
            for p in parts:
                starts.append(n); n += len(pr(l, p, True).pages)
            body = pr(l, ''.join(parts), True)
            assert len(body.pages) == n - 1, (len(body.pages), n - 1)
            cover = pr(l, f'<img src="{uri(os.path.join(ROOT, f"assets/livre-amour-{l}.jpg"))}" style="display:block;width:5.8in;height:8.19in">', margin='0')
            toc = ''.join(f'<div><span style="width:.15in;color:#6f7d5c">{s.get("num", "")}</span><span>{e(s["title"])}</span><span>{a}</span></div>' for s, a in zip(bk['sections'], starts))
            front = pr(l, f'<section class="tt"><h1>{d["book"]}</h1><div class="ln"></div><p style="text-indent:0;text-align:center;font-size:14pt;margin-top:.25in"><i>{d["by"]}</i></p><p style="text-indent:0;text-align:center;color:#7a6559">{d["role"]}</p><p style="text-indent:0;text-align:center;color:#7a6559;margin-top:.5in"><i>{d["ed"]}</i></p></section>'
                f'<section class="sm">{"".join(f"<p>{e(p)}</p>" for p in bk["copyright"])}</section><section class="dd">{"".join(f"<p>{e(p)}</p>" for p in bk["dedication"])}</section><section class="tc"><div class="op" style="display:block;border:0;padding:.2in 0"><h2>{d["toc"]}</h2></div>{toc}</section>')
            for part in (cover, front, body):
                for p in part.pages: w.add_page(p)
            off = len(cover.pages) + len(front.pages)
            for s, a in zip(bk['sections'], starts):
                w.add_outline_item((f'{d["ch"]} {s["num"]} — ' if s.get('num') else '') + s['title'], off + a - 1)
            w.add_metadata({'/Title': d['book'], '/Author': 'Katiana Cordoba'}); w.compress_identical_objects()
            out = os.path.join(ROOT, book_path(l), d['pdf']); w.write(out)
            print(l, 'pdf', len(w.pages), 'pages', os.path.getsize(out) // 1024, 'KB')
        br.close()

def menus():
    for l, f in B.HOME_FILE.items():
        p = os.path.join(ROOT, f); s = open(p, encoding='utf-8', newline='').read()
        href = index_path(l)
        if f'<li><a href="{href}">' in s: continue
        a = f'<li><a href="{B.blog_path(l)}"><i aria-hidden="true"></i>Blog</a></li>'
        assert s.count(a) == 1, f
        s = s.replace(a, a + f'<li><a href="{href}"><i aria-hidden="true"></i>{D[l]["menu"]}</a></li>')
        open(p, 'w', encoding='utf-8', newline='').write(s)

def sitemap():
    p = os.path.join(ROOT, 'sitemap.xml'); s = open(p, encoding='utf-8').read(); o = ''
    for fn in (index_path, book_path):
        al = ''.join(f'    <xhtml:link rel="alternate" hreflang="{B.T[k]["html"]}" href="{SITE}{fn(k)}"/>\n' for k in LANGS) + f'    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{fn("fr")}"/>\n'
        for l in LANGS: o += f'  <url>\n    <loc>{SITE}{fn(l)}</loc>\n{al}  </url>\n'
    s = re.sub(r'  <!-- livres:start -->.*?<!-- livres:end -->\n', '', s, flags=re.S)
    open(p, 'w', encoding='utf-8').write(s.replace('</urlset>', f'  <!-- livres:start -->\n{o}  <!-- livres:end -->\n</urlset>'))

if __name__ == '__main__':
    for l in LANGS:
        write(index_path(l) + 'index.html', books_page(l)); write(book_path(l) + 'index.html', reader_page(l))
    menus(); sitemap()
    if '--no-pdf' not in sys.argv: pdfs()
