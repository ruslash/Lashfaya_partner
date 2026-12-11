"""Собирает index.html: стартовая страница с плитками, каждая плитка открывает свой раздел.
content.md  - материалы для приглашения (первая группа плиток)
about.md    - информация о конференции (вторая группа плиток)
## Раздел        - плитка и её раздел
@info            - сразу после заголовка: инфо-блок без кнопки
=== Название     - карточка с кнопкой «Скопировать»
!img файл        - картинка
**жирный**, _курсив_, [текст](url). В карточках с «WhatsApp» в названии * и _ остаются как есть."""
import html, re, os


def fmt(s, raw=False):
    s = html.escape(s, quote=False)
    s = re.sub(r'\[(.+?)\]\(([^)\s]+)\)', r'<a href="\2" target="_blank">\1</a>', s)
    s = re.sub(r'(?<!["=>])(https?://[^\s<]+)', r'<a href="\1" target="_blank">\1</a>', s)
    if raw:
        return s
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'(?<![\w/])_(.+?)_(?![\w])', r'<i>\1</i>', s)
    s = re.sub(r'(</b>|</i>) ', r'\1&nbsp;', s)
    s = re.sub(r' (<b>|<i>)', r'&nbsp;\1', s)
    return s


def body(text, raw=False):
    paras = [p.strip('\n') for p in text.strip().split('\n\n') if p.strip()]

    def one(p):
        if p.startswith('!gallery '):
            d = p[9:].strip()
            fs = sorted(f for f in os.listdir(d) if f.endswith('.jpg'))
            return '<div class="gal">' + ''.join(f'<a href="{d}/{f}" target="_blank"><img loading="lazy" src="{d}/{f}" alt=""></a>' for f in fs) + '</div>'
        if p.startswith('!img '):
            return f'<img src="{html.escape(p[5:].strip())}" alt="" class="pic">'
        return fmt(p, raw).replace('\n', '<br>')
    return '<br><br>'.join(one(p) for p in paras)


def sections(src, prefix):
    res = []
    for i, sec in enumerate(re.split(r'^## ', src, flags=re.M)):
        if not sec.strip():
            continue
        title, _, rest = sec.partition('\n')
        title = title.strip()
        out = []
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
        link = ''
        if ' -> ' in title:
            title, link = title.split(' -> ', 1)
        emoji, _, name = title.partition(' ')
        res.append((f'{prefix}{i}', emoji, name, ''.join(out), link.strip()))
    return res


A = sections(open('content.md', encoding='utf-8').read(), 'm')
B = sections(open('about.md', encoding='utf-8').read(), 'c')
C = sections(open('uch.md', encoding='utf-8').read(), 'u')

def program_md():
    src = open('../lashf_posts/program.py', encoding='utf-8').read()
    ns = {}
    exec(src[:src.index('\nimport os')], ns)
    out = []
    for day, (end, items) in ns['DAYS'].items():
        lines = [f'🗓 **{day}**']
        for t, typ, title, desc, who, note in items:
            if typ == 'talk':
                lines.append(f'**{t}** {title}' + (f' · _{who}_' if who else ''))
            else:
                lines.append(f'{t} ☕ {title}')
        lines.append(f'{end} окончание дня')
        out.append('\n'.join(lines))
    return '\n\n'.join(out)
D = sections(open('spk.md', encoding='utf-8').read().replace('{PROGRAM}', program_md()), 's')


def tiles(lst):
    return ''.join(f'<a class="tile{" must" if "Обязательно" in n or lk else ""}" href="{lk or "#" + sid}"><span class="e">{e}</span><span class="t">{html.escape(n)}{"<small>Зови коллег и получай выплаты →</small>" if lk else ""}</span></a>'
                   for sid, e, n, _, lk in lst)


BACK = '<a class="back" href="#">← Ко всем разделам</a>'
panels = ''.join(f'<section class="panel" id="{sid}">{BACK}<h2>{e} {html.escape(n)}</h2>{content}{BACK}</section>'
                 for sid, e, n, content, lk in A + B + C if not lk)

CONTACTS = ('<div class="contacts">📢 Официальный Телеграм-канал: <a href="https://t.me/lashfaya" target="_blank">t.me/lashfaya</a><br>'
            '🌐 Сайт: <a href="http://lashfire.tilda.ws/" target="_blank">lashfire.tilda.ws</a><br>'
            '💬 Связь с нами: <a href="https://t.me/dima_golubar" target="_blank">https://t.me/dima_golubar</a></div>')

def page(title, sub, groups, panel_list, foot='Вопросы по партнёрской программе: напиши «ПАРТНЁР» <a href="https://t.me/dima_golubar" target="_blank">https://t.me/dima_golubar</a> 💎'):
    panels = ''.join(f'<section class="panel" id="{sid}">{BACK}<h2>{e} {html.escape(n)}</h2>{content}{BACK}</section>' for sid, e, n, content, lk in panel_list if not lk)
    return f'''<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · ЛэшФая</title>
<style>
:root{{--bg:#140a0c;--card:#22131a;--ink:#f6ece4;--mute:#bfa89a;--gold:#d9b273;--line:#3a2229}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font-family:-apple-system,system-ui,sans-serif;font-size:17px;line-height:1.5}}
.wrap{{max-width:640px;margin:0 auto;padding:20px 16px 60px}}
.hero{{text-align:center;padding:20px 0 4px}}
.hero .k{{color:var(--gold);letter-spacing:.2em;font-size:12px;text-transform:uppercase}}
.hero h1{{font-size:30px;margin:8px 0;color:var(--gold);font-weight:700}}
.hero p{{color:var(--mute);margin:0}}
h3{{color:var(--gold);font-size:15px;text-transform:uppercase;letter-spacing:.12em;margin:28px 0 12px}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}
.tile{{display:flex;flex-direction:column;justify-content:space-between;gap:10px;min-height:112px;background:linear-gradient(160deg,#2c1820,#1d0f14);border:1px solid var(--line);border-radius:16px;padding:14px;color:var(--ink);text-decoration:none;font-weight:600;font-size:15px;line-height:1.3}}
.tile:active{{border-color:var(--gold)}}
.tile .e{{font-size:28px}}
.gal{{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin:4px 0}}
.gal img{{width:100%;aspect-ratio:3/4;object-fit:cover;border-radius:10px;display:block}}
.paybtn{{display:block;text-align:center;background:var(--gold);color:#1a0d10;border-radius:14px;padding:14px;margin:0 0 16px;font-weight:700;text-decoration:none}}
.tile small{{display:block;font-weight:400;color:var(--mute);font-size:13px;margin-top:4px}}
.tile.must{{grid-column:1/-1;min-height:96px;border:1px solid var(--gold);background:linear-gradient(160deg,#3a1d26,#22111a)}}
.panel{{display:none}}
body.open .home{{display:none}}
.panel.show{{display:block}}
.back{{display:block;text-align:center;background:var(--card);border:1px solid var(--gold);border-radius:14px;padding:12px;margin:8px 0 16px;font-weight:700;text-decoration:none;color:var(--gold)}}
h2{{color:var(--gold);font-size:24px;margin:8px 0 16px}}
.info,.post{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px;margin:0 0 24px}}
.lbl{{font-size:12px;color:var(--mute);text-transform:uppercase;letter-spacing:.08em;margin:0 0 8px}}
.cp{{display:block;width:100%;padding:14px;margin:0 0 10px;border:0;border-radius:12px;background:var(--gold);color:#1a0d10;font-size:16px;font-weight:700}}
.cp.ok{{background:#6fbf73}}
.pic{{display:block;width:100%;max-width:320px;border-radius:12px;margin:4px 0}}
a{{color:var(--gold)}}
.contacts{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin:16px 0 0;font-size:15px}}
.foot{{text-align:center;color:var(--mute);font-size:13px;margin-top:40px}}
</style></head><body><div class="wrap">
<div class="home">
<div class="hero"><div class="k">ЛэшФая 2027 · 14-15 января · Москва</div><h1>{title}</h1>
<p>{sub}</p></div>
{CONTACTS}
<div style="height:16px"></div>{groups}
</div>
{panels}
<div class="foot">{foot}</div>
</div>
<script>
function route(){{var id=location.hash.slice(1);var on=false;document.querySelectorAll('.panel').forEach(function(p){{var s=p.id===id;p.classList.toggle('show',s);if(s)on=true}});
document.body.classList.toggle('open',on);window.scrollTo(0,0)}}
window.addEventListener('hashchange',route);route();
document.querySelectorAll('a.back').forEach(function(a){{a.addEventListener('click',function(e){{e.preventDefault();history.pushState('',document.title,location.pathname);route()}})}});
function done(b){{var t=b.textContent;b.textContent='✅ Скопировано';b.classList.add('ok');setTimeout(function(){{b.textContent=t;b.classList.remove('ok')}},1800)}}
function sel(el){{var r=document.createRange();r.selectNodeContents(el);var s=window.getSelection();s.removeAllRanges();s.addRange(r);try{{document.execCommand('copy')}}catch(e){{}}s.removeAllRanges()}}
function cp(b){{if(b.classList.contains('ok'))return;var el=b.nextElementSibling;if(window.ClipboardItem&&navigator.clipboard&&navigator.clipboard.write){{navigator.clipboard.write([new ClipboardItem({{'text/html':new Blob([el.innerHTML],{{type:'text/html'}}),'text/plain':new Blob([el.innerText],{{type:'text/plain'}})}})]).then(function(){{done(b)}},function(){{sel(el);done(b)}})}}else{{sel(el);done(b)}}}}
</script></body></html>
'''
P=page('Партнёрам ЛэшФая', 'Выбери раздел. Внутри тексты с кнопкой «Скопировать»: выделения сохранятся.',
    f'<h3>Материалы для приглашения</h3><div class="grid">{tiles(A)}</div><h3>Информация о конференции</h3><div class="grid">{tiles(B)}</div>', A + B)
open('index.html', 'w', encoding='utf-8').write(P)
open('partner.html', 'w', encoding='utf-8').write(P)
open('info.html', 'w', encoding='utf-8').write(page('Участницам ЛэшФая', 'Всё важное о конференции в одном месте. Выбери раздел 👇',
    '<a class="paybtn" href="https://pay.lashfaya.ru" target="_blank">💳 Страница оплаты и доплаты</a>' + f'<div class="grid">{tiles(C)}</div>', C, 'Вопросы о конференции: <a href="https://t.me/dima_golubar" target="_blank">https://t.me/dima_golubar</a> 💎'))
open('spikeram.html', 'w', encoding='utf-8').write(page('Спикерам ЛэшФая', 'Всё для спикеров ЛэшФая 2027 в одном месте. Выберите раздел 👇',
    f'<div class="grid">{tiles(D)}</div>', D, 'Вопросы: <a href="https://t.me/dima_golubar" target="_blank">https://t.me/dima_golubar</a> 💎'))
open('about.html', 'w', encoding='utf-8').write('<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=index.html"><title>ЛэшФая</title>')
print(len(A), len(B), len(C), 'tiles')

# зеркало на lashfaya.vercel.app: участницы на главной, партнёры на /partner
import os, shutil
M = '../lashfaya'
if os.path.isdir(M + '/.git'):
    shutil.copy('info.html', M + '/index.html')
    for f in ['info.html', 'partner.html', 'spikeram.html', 'example-badge.jpg', 'certificate-1000.png', 'vercel.json']:
        if os.path.exists(f):
            shutil.copy(f, M + '/' + f)
    shutil.copytree('img', M + '/img', dirs_exist_ok=True)
    open(M + '/pay.html', 'w', encoding='utf-8').write('<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=https://pay.lashfaya.ru"><title>Оплата ЛэшФая</title><a href="https://pay.lashfaya.ru">Перейти к оплате</a>')
    print('mirrored to lashfaya')
