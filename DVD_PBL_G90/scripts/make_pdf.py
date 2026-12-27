"""REPORT.md -> REPORT.pdf (small converter for the constructs the report uses, printed by Edge)."""
import html, os, re, subprocess, tempfile, pathlib
from g90 import ROOT

CSS = '''body{font:10.5pt Calibri,Arial;margin:0}h1{font-size:18pt}h2{font-size:14pt;border-bottom:1px solid #888;margin-top:18px}
h3{font-size:11.5pt;margin-bottom:4px}table{border-collapse:collapse;width:100%;margin:6px 0}td,th{border:1px solid #999;padding:2px 5px;
text-align:left;vertical-align:top}th{background:#e8eef7}tr{page-break-inside:avoid}img{max-width:100%;max-height:105mm;display:block;margin:4px auto}
figure{margin:8px 0;page-break-inside:avoid}figcaption{text-align:center;font-size:9pt;color:#444}code{font-family:Consolas;font-size:9pt}
@page{size:A4;margin:14mm}'''


BASE = ROOT


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    return re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', s)


def convert(md):
    out, lines, i = [], md.split('\n'), 0
    while i < len(lines):
        s = lines[i]
        if not s.strip():
            i += 1
        elif s.startswith('#'):
            n = len(s) - len(s.lstrip('#'))
            out.append('<h%d>%s</h%d>' % (n, inline(s[n:].strip()), n))
            i += 1
        elif s.startswith('!['):
            cap, src = re.match(r'!\[(.*?)\]\((.*?)\)', s).groups()
            path = os.path.join(BASE, src)
            if not os.path.exists(path):
                raise SystemExit('missing picture: ' + src)
            out.append('<figure><img src="%s"><figcaption>%s</figcaption></figure>' % (pathlib.Path(path).as_uri(), inline(cap)))
            i += 1
        elif s.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                rows.append([c.strip() for c in lines[i].strip().strip('|').split('|')])
                i += 1
            body = ''.join('<tr>%s</tr>' % ''.join('<%s>%s</%s>' % (t, inline(c), t) for c in r)
                           for k, r in enumerate(rows) if k != 1 for t in ['th' if k == 0 else 'td'])
            out.append('<table>%s</table>' % body)
        else:
            item = s.startswith('- ')
            buf = [s[2:] if item else s]
            i += 1
            while i < len(lines) and lines[i].strip() and not lines[i].startswith(('#', '|', '- ', '![')):
                buf.append(lines[i].strip())
                i += 1
            out.append(('<ul><li>%s</li></ul>' if item else '<p>%s</p>') % inline(' '.join(buf)))
    return '<!DOCTYPE html><meta charset="utf-8"><style>%s</style>%s' % (CSS, '\n'.join(out))


if __name__ == '__main__':
    import sys
    md = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, 'REPORT.md')
    BASE = os.path.dirname(md)
    tmp = os.path.join(ROOT, 'raw_tmp', 'report.html')
    os.makedirs(os.path.dirname(tmp), exist_ok=True)
    open(tmp, 'w', encoding='utf-8').write(convert(open(md, encoding='utf-8').read()))
    pdf = md[:-3] + '.pdf'
    with tempfile.TemporaryDirectory() as prof:
        subprocess.run([r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe', '--headless', '--disable-gpu',
                        '--user-data-dir=' + prof, '--no-pdf-header-footer', '--print-to-pdf=' + pdf,
                        pathlib.Path(tmp).as_uri()], timeout=180)
    print(pdf, os.path.getsize(pdf))
