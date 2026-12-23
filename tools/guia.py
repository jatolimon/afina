#!/usr/bin/env python3
"""Genera las páginas de la guía (una por idioma) y sitemap.xml.

Los textos están en tools/guia/<idioma>.json; la plantilla, aquí. Tras cambiar un texto o la plantilla:

    python3 tools/guia.py

Escribe <idioma>/index.html y sitemap.xml en la raíz del proyecto. No edites esos archivos a mano: se regeneran.
Si la web cambia de dirección, basta con cambiar BASE (y la misma dirección en la cabecera de index*.html).
"""
import datetime, html, json, pathlib, struct

BASE = 'https://jatolimon.github.io/afina/'
ROOT = pathlib.Path(__file__).resolve().parent.parent
LANGS = ['gl', 'es', 'en', 'pt', 'fr', 'de', 'it']          # orden del selector de idioma
DEFAULT = 'en'                                               # x-default: a dónde va quien no tiene su idioma
APPS = {'gl': '', 'es': 'index.es.html', 'en': 'index.en.html'}   # versiones de la app, relativas a BASE
SECTIONS = ['what', 'start', 'read', 'sec', 'ex', 'own', 'tips', 'faq']

T = {l: json.loads((ROOT / 'tools' / 'guia' / f'{l}.json').read_text(encoding='utf-8')) for l in LANGS}
e = html.escape


def png_size(path):
    with open(path, 'rb') as f:
        return struct.unpack('>II', f.read(24)[16:24])


def img(name, alt, lazy):
    w, h = png_size(ROOT / 'img' / name)
    return (f'<img src="../img/{name}" width="{w}" height="{h}" alt="{e(alt)}"'
            + (' loading="lazy"' if lazy else ' fetchpriority="high"') + '>')


CSS = """
  :root { --bg: #0f1218; --panel: #171b24; --panel2: #1f2531; --line: #2b3242; --text: #e9ecf3; --muted: #8f98ad; --accent: #5b9dff; --ok: #3ddc97; }
  * { box-sizing: border-box; }
  html { scroll-behavior: smooth; }
  body { margin: 0; background: var(--bg); color: var(--text); font: 17px/1.6 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }
  a { color: var(--accent); }
  .top, main, footer { max-width: 860px; margin: 0 auto; padding: 0 18px; }
  .top { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 6px 16px; padding-top: 14px; padding-bottom: 6px; }
  .brand { font-weight: 700; font-size: 20px; color: var(--text); text-decoration: none; }
  .langs { display: flex; flex-wrap: wrap; gap: 4px 12px; font-size: 14px; margin: 0; padding: 0; list-style: none; }
  .langs a { text-decoration: none; }
  .langs [aria-current] { color: var(--text); font-weight: 600; }
  h1 { font-size: clamp(28px, 5vw, 40px); line-height: 1.15; margin: 28px 0 14px; letter-spacing: -.3px; }
  h2 { font-size: 24px; line-height: 1.25; margin: 48px 0 12px; }
  h3 { font-size: 17px; margin: 0 0 2px; }
  p { margin: 0 0 14px; }
  .lead { font-size: 19px; color: #c9cfdd; }
  .cta { display: flex; align-items: center; flex-wrap: wrap; gap: 10px 16px; margin: 22px 0 26px; }
  .btn { display: inline-block; background: var(--accent); color: #07111f; font-weight: 650; font-size: 18px; padding: 12px 26px; border-radius: 10px; text-decoration: none; }
  .btn:hover { filter: brightness(1.08); }
  .note { color: var(--muted); font-size: 15px; }
  img { display: block; width: 100%; height: auto; border: 1px solid var(--line); border-radius: 12px; background: var(--panel); }
  figure { margin: 18px 0; }
  .toc { font-size: 15px; color: var(--muted); margin: 26px 0 0; }
  .toc a { margin-right: 12px; display: inline-block; }
  ul, ol { margin: 0 0 14px; padding-left: 22px; }
  li { margin-bottom: 8px; }
  ol.steps { list-style: none; padding: 0; counter-reset: s; }
  ol.steps li { counter-increment: s; position: relative; padding: 14px 16px 14px 58px; background: var(--panel); border: 1px solid var(--line); border-radius: 12px; margin-bottom: 10px; }
  ol.steps li::before { content: counter(s); position: absolute; left: 16px; top: 14px; width: 28px; height: 28px; border-radius: 50%; background: var(--accent); color: #07111f; font-weight: 700; text-align: center; line-height: 28px; }
  ol.steps p { margin: 0; color: #c9cfdd; }
  dl { margin: 0; }
  dt { font-weight: 650; margin-top: 18px; }
  dd { margin: 4px 0 0; color: #c9cfdd; }
  footer { margin-top: 56px; padding-top: 20px; padding-bottom: 40px; border-top: 1px solid var(--line); color: var(--muted); font-size: 14px; }
"""


def page(lang):
    t = T[lang]
    url = f'{BASE}{lang}/'
    app_abs = BASE + APPS.get(lang, APPS[DEFAULT])
    alts = ''.join(f'<link rel="alternate" hreflang="{l}" href="{BASE}{l}/">\n' for l in LANGS)
    alts += f'<link rel="alternate" hreflang="x-default" href="{BASE}{DEFAULT}/">\n'
    ld = [
        {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': 'Afina', 'url': app_abs,
         'description': t['desc'], 'applicationCategory': 'MusicApplication', 'applicationSubCategory': 'EducationalApplication',
         'operatingSystem': 'Any', 'browserRequirements': 'Requires JavaScript and microphone access',
         'isAccessibleForFree': True, 'inLanguage': sorted(APPS), 'screenshot': f'{BASE}img/app-{t["shot"]}.png',
         'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'EUR'}},
        {'@context': 'https://schema.org', '@type': 'FAQPage', 'inLanguage': lang,
         'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in t['faq']]},
    ]
    langnav = ''.join(
        f'<li><a href="../{l}/" lang="{l}" hreflang="{l}"' + (' aria-current="page"' if l == lang else '') + f'>{e(T[l]["name"])}</a></li>'
        for l in LANGS)
    pairs = lambda items: ''.join(f'<li><b>{e(a)}:</b> {e(b)}</li>\n' for a, b in items)
    toc = ' '.join(f'<a href="#{s}">{e(t[s + "_h"])}</a>' for s in SECTIONS)     # con espacio: sin él la línea no puede partirse
    cta = f'<p class="cta"><a class="btn" href="{t["app"]}">{e(t["cta"])}</a><span class="note">{e(t["cta_note"])}</span></p>'
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t['title'])}</title>
<meta name="description" content="{e(t['desc'])}">
<link rel="canonical" href="{url}">
{alts}<meta property="og:type" content="website">
<meta property="og:site_name" content="Afina">
<meta property="og:title" content="{e(t['title'])}">
<meta property="og:description" content="{e(t['desc'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}img/og.png">
<meta property="og:locale" content="{t['og']}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0f1218">
<link rel="icon" href="../icon-192.png">
<link rel="apple-touch-icon" href="../icon-192.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')}</script>
<style>{CSS}</style>
</head>
<body>
<!-- Generado por tools/guia.py a partir de tools/guia/{lang}.json: no editar a mano. -->
<header class="top">
  <a class="brand" href="{t['app']}">Afina</a>
  <nav aria-label="{e(t['langs_label'])}"><ul class="langs">{langnav}</ul></nav>
</header>
<main>
  <h1>{e(t['h1'])}</h1>
  <p class="lead">{e(t['lead'])}</p>
  {cta}
  <figure>{img(f'app-{t["shot"]}.png', t['alt_app'], False)}</figure>
  <p class="toc">{toc}</p>

  <h2 id="what">{e(t['what_h'])}</h2>
  <ul>
{pairs(t['features'])}  </ul>

  <h2 id="start">{e(t['start_h'])}</h2>
  <ol class="steps">
{''.join(f'<li><h3>{e(a)}</h3><p>{e(b)}</p></li>' + chr(10) for a, b in t['steps'])}  </ol>

  <h2 id="read">{e(t['read_h'])}</h2>
  <ul>
{''.join(f'<li>{e(x)}</li>' + chr(10) for x in t['read'])}  </ul>
  <figure>{img(f'result-{t["shot"]}.png', t['alt_result'], True)}</figure>

  <h2 id="sec">{e(t['sec_h'])}</h2>
{''.join(f'  <p>{e(x)}</p>' + chr(10) for x in t['sec_p'])}
  <h2 id="ex">{e(t['ex_h'])}</h2>
  <p>{e(t['ex_p'])}</p>
  <ul>
{pairs(t['ex'])}  </ul>

  <h2 id="own">{e(t['own_h'])}</h2>
{''.join(f'  <p>{e(x)}</p>' + chr(10) for x in t['own'])}
  <h2 id="tips">{e(t['tips_h'])}</h2>
  <ul>
{pairs(t['tips'])}  </ul>

  <h2 id="faq">{e(t['faq_h'])}</h2>
  <dl>
{''.join(f'<dt>{e(q)}</dt><dd>{e(a)}</dd>' + chr(10) for q, a in t['faq'])}  </dl>
  {cta}
</main>
<footer>
  <p>{e(t['foot'])}</p>
  <ul class="langs">{langnav}</ul>
</footer>
</body>
</html>
"""


def sitemap():
    today = datetime.date.today().isoformat()
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']

    def group(urls, default):
        links = ''.join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{u}"/>' for l, u in urls.items())
        links += f'<xhtml:link rel="alternate" hreflang="x-default" href="{urls[default]}"/>'
        for u in urls.values():
            out.append(f'  <url><loc>{u}</loc><lastmod>{today}</lastmod>{links}</url>')

    group({l: f'{BASE}{l}/' for l in LANGS}, DEFAULT)
    group({l: BASE + f for l, f in APPS.items()}, DEFAULT)
    out.append('</urlset>')
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    for lang in LANGS:
        t = T[lang]
        assert set(T[DEFAULT]) == set(t), f'{lang}: claves distintas de {DEFAULT}: {set(T[DEFAULT]) ^ set(t)}'
        for k in ('features', 'steps', 'read', 'sec_p', 'ex', 'own', 'tips', 'faq'):
            assert len(t[k]) == len(T[DEFAULT][k]), f'{lang}: «{k}» tiene {len(t[k])} elementos y {DEFAULT} tiene {len(T[DEFAULT][k])}'
        if len(t['title']) > 62 or len(t['desc']) > 165:
            print(f'aviso {lang}: título {len(t["title"])} caracteres, descripción {len(t["desc"])}')
        d = ROOT / lang
        d.mkdir(exist_ok=True)
        (d / 'index.html').write_text(page(lang), encoding='utf-8')
    (ROOT / 'sitemap.xml').write_text(sitemap(), encoding='utf-8')
    print('guía generada:', ', '.join(LANGS), '+ sitemap.xml')
