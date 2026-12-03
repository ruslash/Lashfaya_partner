"""Собирает index.html из content.md и about.html из about.md.
## Раздел        — заголовок раздела
@info            — сразу после заголовка: следующий текст показывается как инфо-блок без кнопки
=== Название     — карточка с кнопкой «Скопировать»
**жирный**, _курсив_, [текст](url). В карточках с «WhatsApp» в названии * и _ остаются как есть."""
import html, re



def fmt(s, raw=False):
    s = html.escape(s, quote=False)
    s = re.sub(r'\[(.+?)\]\(([^)\s]+)\)', r'<a href="\2" target="_blank">\1</a>', s)
    s = re.sub(r'(?<!["=>])(https?://[^\s<]+)', r'<a href="\1" target="_blank">\1</a>', s)
    if raw:
        return s
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'(?<![\w/])_(.+?)_(?![\w])', r'<i>\1</i>', s)
    return s


def body(text, raw=False):
    paras = [p.strip('\n') for p in text.strip().split('\n\n') if p.strip()]
    def one(p):
        if p.startswith('!img '):
            return f'<img src="{html.escape(p[5:].strip())}" alt="" style="display:block;width:100%;max-width:320px;border-radius:12px;margin:4px 0">'
        return fmt(p, raw).replace('\n', '<br>')
    return '<br><br>'.join(one(p) for p in paras)


def build(src, fname, h1, sub, nav_links):
    out, nav = [], []
    for i, sec in enumerate(re.split(r'^## ', src, flags=re.M)):
        if not sec.strip():
            continue
        title, _, rest = sec.partition('\n')
        sid = f's{i}'
        nav.append(f'<a href="#{sid}">{html.escape(title.strip())}</a>')
        out.append(f'<h2 id="{sid}">{html.escape(title.strip())}</h2>')
        rest = rest.strip('\n')
        if rest.startswith('@info'):
            info, _, rest = rest[5:].partition('\n=== ')
            rest = ('=== ' + rest) if rest else ''
            out.append(f'<div class="info">{body(info)}</div>')
        for card in re.split(r'^=== ', rest, flags=re.M):
            if not card.strip():
                continue
            ct, _, cb = card.partition('\n')
            raw = 'whatsapp' in ct.lower()
            out.append(f'<div class="lbl">{html.escape(ct.strip())}</div>'
                       f'<button class="cp" onclick="cp(this)">📋 Скопировать</button>'
                       f'<div class="post">{body(cb, raw)}</div>')

    page = f'''<!doctype html>
    <html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{h1} · ЛэшФая</title>
    <style>
    :root{{--bg:#140a0c;--card:#22131a;--ink:#f6ece4;--mute:#bfa89a;--gold:#d9b273;--line:#3a2229}}
    *{{box-sizing:border-box}}
    body{{margin:0;background:var(--bg);color:var(--ink);font-family:-apple-system,system-ui,sans-serif;font-size:17px;line-height:1.5}}
    .wrap{{max-width:600px;margin:0 auto;padding:24px 16px 60px}}
    .hero{{text-align:center;padding:24px 0 8px}}
    .hero .k{{color:var(--gold);letter-spacing:.2em;font-size:12px;text-transform:uppercase}}
    .hero h1{{font-size:30px;margin:8px 0;color:var(--gold);font-weight:700}}
    .hero p{{color:var(--mute);margin:0}}
    nav{{display:flex;flex-wrap:wrap;gap:8px;margin:20px 0 8px}}
    nav a{{color:var(--ink);text-decoration:none;border:1px solid var(--line);border-radius:20px;padding:6px 12px;font-size:14px;background:var(--card)}}
    h2{{color:var(--gold);font-size:22px;margin:36px 0 12px;scroll-margin-top:12px}}
    .info,.post{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px}}
    .post{{margin:0 0 24px}}
    .lbl{{font-size:12px;color:var(--mute);text-transform:uppercase;letter-spacing:.08em;margin:0 0 8px}}
    .cp{{display:block;width:100%;padding:14px;margin:0 0 10px;border:0;border-radius:12px;background:var(--gold);color:#1a0d10;font-size:16px;font-weight:700}}
    .cp.ok{{background:#6fbf73}}
    a{{color:var(--gold)}}
    a.big{{display:block;text-align:center;background:var(--card);border:1px solid var(--gold);border-radius:14px;padding:14px;margin:16px 0;font-weight:700;text-decoration:none}}
    .contacts{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin:16px 0;font-size:15px}}
    .foot{{text-align:center;color:var(--mute);font-size:13px;margin-top:40px}}
    </style></head><body><div class="wrap">
    <div class="hero"><div class="k">ЛэшФая 2027 · 14-15 января · Москва</div><h1>{h1}</h1>
    <p>{sub}</p></div>
    {nav_links}
    <nav>{"".join(nav)}</nav>
    {"".join(out)}
    <div class="foot">Вопросы по партнёрской программе: напиши «ПАРТНЁР» @dima_golubar 💎</div>
    </div>
    <script>
    function done(b){{var t=b.textContent;b.textContent='✅ Скопировано';b.classList.add('ok');setTimeout(function(){{b.textContent=t;b.classList.remove('ok')}},1800)}}
    function sel(el){{var r=document.createRange();r.selectNodeContents(el);var s=window.getSelection();s.removeAllRanges();s.addRange(r);try{{document.execCommand('copy')}}catch(e){{}}s.removeAllRanges()}}
    function cp(b){{if(b.classList.contains('ok'))return;var el=b.nextElementSibling;if(window.ClipboardItem&&navigator.clipboard&&navigator.clipboard.write){{navigator.clipboard.write([new ClipboardItem({{'text/html':new Blob([el.innerHTML],{{type:'text/html'}}),'text/plain':new Blob([el.innerText],{{type:'text/plain'}})}})]).then(function(){{done(b)}},function(){{sel(el);done(b)}})}}else{{sel(el);done(b)}}}}
    </script></body></html>
    '''
    open(fname, 'w', encoding='utf-8').write(page)
    print(fname, len(out), 'blocks')


TOP = ('<div class="contacts">📢 Официальный Телеграм-канал: <a href="https://t.me/lashfaya" target="_blank">t.me/lashfaya</a><br>'
       '🌐 Сайт: <a href="http://lashfire.tilda.ws/" target="_blank">lashfire.tilda.ws</a><br>'
       '💬 Связь с нами: <a href="https://t.me/dima_golubar" target="_blank">@dima_golubar</a></div>')
build(open('content.md', encoding='utf-8').read(), 'index.html', 'Партнёрам ЛэшФая',
      'Всё для приглашения коллег в одном месте. Нажимай «Скопировать» и отправляй: выделения сохранятся.',
      TOP + '<a class="big" href="about.html">📖 Вся информация о конференции: программа, спикеры, тарифы →</a>')
build(open('about.md', encoding='utf-8').read(), 'about.html', 'О конференции',
      'Если коллега просит подробности, бери тексты отсюда. Нажимай «Скопировать» и отправляй.',
      '<a class="big" href="index.html">← Назад к материалам партнёра</a>' + TOP)
