"""Insert a "real output" sample table into each actor article.

Reads _samples/<article-slug>.json (made from a real Apify run) and puts a
self-styled table, with the field names as column headers and a "Try it here"
button, right after the article's quick answer (or after the key takeaways in
the Bilibili posts). The block sits between marker comments, so running this
again replaces it instead of adding a second copy. Re-run it after any script
that rebuilds the blog pages:

    python _tools/add_samples.py
"""
import glob, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
START, END = '<!-- sample-output:start -->', '<!-- sample-output:end -->'
URL_COLS = {'url', 'question_url'}
NUM = re.compile(r'^[#$-]?[\d,]+(\.\d+)?$')
MAX_CHARS = 90

CSS = """<style>
.so{margin:30px 0 34px;padding:22px 22px 20px;border-radius:26px;background:#fbf7f1;color:#2a2433;
  box-shadow:10px 10px 24px rgba(58,47,72,.14),-8px -8px 20px rgba(255,255,255,.9),inset 1px 1px 0 rgba(255,255,255,.7)}
.so-k{margin:0 0 4px;font:700 11px/1.3 'Plus Jakarta Sans',system-ui,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#6250d6}
.so h2.so-h{margin:0 0 8px;font-size:1.35rem;line-height:1.25}
.so-meta{margin:0 0 12px;font-size:.9rem;line-height:1.5;color:#5a5163}
.so-chips{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 14px;padding:0;list-style:none}
.so-chips li{padding:4px 10px;border-radius:999px;background:#ece8fb;color:#3a2f48;font:600 12px/1.4 'Plus Jakarta Sans',system-ui,sans-serif}
.so-scroll{max-height:460px;overflow:auto;border-radius:16px;border:1px solid #e4dccf;background:#fff;-webkit-overflow-scrolling:touch}
.so-scroll:focus{outline:2px solid #6250d6;outline-offset:2px}
.so table{border-collapse:separate;border-spacing:0;min-width:100%;font:13px/1.45 'Plus Jakarta Sans',system-ui,-apple-system,'Segoe UI',sans-serif}
.so th{position:sticky;top:0;z-index:2;background:#3a2f48;color:#fbf7f1;text-align:left;white-space:nowrap;padding:9px 12px;
  font:600 12px/1.3 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
.so td{padding:8px 12px;border-bottom:1px solid #f0e9de;white-space:nowrap;max-width:340px;overflow:hidden;text-overflow:ellipsis;vertical-align:top}
.so tbody tr:nth-child(even) td{background:#fbf8f3}
.so tbody tr:hover td{background:#f3effd}
.so th:first-child,.so td:first-child{position:sticky;left:0;z-index:1;text-align:right;color:#8a8297;background:#f6f1ea;min-width:28px}
.so th:first-child{z-index:3;background:#2a2433;color:#cfc6dc}
.so td.n{text-align:right;font-variant-numeric:tabular-nums}
.so td.e{color:#b7aec2}
.so td a{color:#6250d6;text-decoration:none;font-weight:600}
.so td a:hover{text-decoration:underline}
.so-foot{display:flex;flex-wrap:wrap;align-items:center;gap:12px 18px;margin-top:16px}
.so-foot p{margin:0;flex:1 1 260px;font-size:.9rem;line-height:1.5;color:#5a5163}
.so-foot .btn{flex:0 0 auto}
@media (max-width:640px){.so{padding:16px 14px;border-radius:20px}.so-scroll{max-height:400px}.so td{max-width:220px}}
</style>"""


def cell(col, v):
    if v is None:
        return '<td class="e">null</td>'
    if col in URL_COLS and v.startswith('http'):
        return f'<td><a href="{html.escape(v)}" rel="nofollow noopener" target="_blank">open ↗</a></td>'
    full = html.escape(v)
    short = html.escape(v if len(v) <= MAX_CHARS else v[:MAX_CHARS - 1].rstrip() + '…')
    cls = ' class="n"' if NUM.match(v) else ''
    title = f' title="{full}"' if len(v) > MAX_CHARS else ''
    return f'<td{cls}{title}>{short}</td>'


TEXT = {
    'en': {
        'kicker': 'Real output',
        'h': 'Sample output: {n} rows from a real {title} run',
        'meta': 'Exported from a run on {date}. Input: {input}. Column names are the exact field names in the dataset.',
        'rows': '{n} rows', 'fields': '{shown} of {total} fields shown', 'formats': 'JSON, CSV or Excel',
        'region': 'Sample output table, scrolls sideways',
        'btn': 'Try it here',
        'foot': "Like this output? Run {title} on your own input and download every field. Apify's free plan includes monthly usage credit.",
    },
    'zh': {
        'kicker': '真实输出 · Real output',
        'h': '输出示例：{title} 真实运行的 {n} 条数据',
        'meta': '导出自 {date} 的一次运行。输入：{input}。表头即数据集中的真实字段名。',
        'rows': '{n} 条数据', 'fields': '显示 {shown} / {total} 个字段', 'formats': 'JSON、CSV 或 Excel',
        'region': '输出示例表格，可左右滑动',
        'btn': '立即试用 · Try it here',
        'foot': '觉得数据不错？用你自己的视频或关键词运行 {title}，下载全部字段。Apify 免费套餐每月附赠使用额度。',
    },
}


def block(d):
    n, cols = len(d['rows']), d['columns']
    t = TEXT[d.get('lang', 'en')]
    head = '<th scope="col">#</th>' + ''.join(f'<th scope="col">{html.escape(c)}</th>' for c in cols)
    body = '\n'.join('<tr><td>' + str(i) + '</td>' + ''.join(cell(c, v) for c, v in zip(cols, r)) + '</tr>'
                     for i, r in enumerate(d['rows'], 1))
    title = html.escape(d['actorTitle'])
    v = {'n': n, 'title': title, 'date': d['runDate'], 'input': html.escape(d['input']),
         'shown': len(cols), 'total': d['fieldsTotal']}
    return f"""{START}
{CSS}
<section class="so" id="sample-output" aria-labelledby="sample-output-h">
  <p class="so-k">{t['kicker']}</p>
  <h2 class="so-h" id="sample-output-h">{t['h'].format(**v)}</h2>
  <p class="so-meta">{t['meta'].format(**v)}</p>
  <ul class="so-chips"><li>{t['rows'].format(**v)}</li><li>{t['fields'].format(**v)}</li><li>{t['formats']}</li></ul>
  <div class="so-scroll" tabindex="0" role="region" aria-label="{t['region']}">
    <table>
      <thead><tr>{head}</tr></thead>
      <tbody>
{body}
      </tbody>
    </table>
  </div>
  <div class="so-foot">
    <a class="btn big" href="{html.escape(d['url'])}">{t['btn']}</a>
    <p>{t['foot'].format(**v)}</p>
  </div>
</section>
{END}"""


ANCHORS = [
    # comparison and product posts: right after the quick answer
    (re.compile(r'(<section class="answer[^"]*" id="quick-answer".*?</section>)', re.S), r'\1\n'),
    # Bilibili guide posts: right after the key takeaways
    (re.compile(r'(<div class="takeaways">.*?</ul></div>)', re.S), r'\1\n'),
]


def apply(path, d):
    s = open(path, encoding='utf-8').read()
    s = re.sub(re.escape(START) + r'.*?' + re.escape(END) + r'\n?', '', s, flags=re.S)
    b = block(d)
    for rx, _ in ANCHORS:
        m = rx.search(s)
        if m:
            s = s[:m.end()] + '\n' + b + s[m.end():]
            open(path, 'w', encoding='utf-8', newline='').write(s)
            return True
    return False


if __name__ == '__main__':
    ok = True
    for f in sorted(glob.glob(os.path.join(ROOT, '_samples', '*.json'))):
        slug = os.path.splitext(os.path.basename(f))[0]
        page = os.path.join(ROOT, 'blog', slug + '.html')
        if not os.path.exists(page):
            print('missing page', slug); ok = False; continue
        done = apply(page, json.load(open(f, encoding='utf-8')))
        print(('ok   ' if done else 'NO ANCHOR ') + slug)
        ok &= done
    sys.exit(0 if ok else 1)
