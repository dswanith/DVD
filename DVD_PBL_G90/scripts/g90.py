"""Run Spectre (GPDK090) on the Cadence VM over SSH and parse the results on Windows."""
import io, os, re, subprocess, tarfile, numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VM = 'buet@cadvm'    # the alias in ~/.ssh/config carries the old key types this VM needs
OPT = ['-o', 'BatchMode=yes', '-o', 'ConnectTimeout=40', '-o', 'LogLevel=ERROR',
       '-o', 'ServerAliveInterval=10', '-o', 'ServerAliveCountMax=6']
REMOTE = 'dvd_pbl_g90'
SPECTRE = 'spectre'      # loop.py points this at the Verilog-A capable shadow tree (vm_va_fix.sh)
MODELS = '/home/buet/cadence/gpdk090_v4.6/models/spectre/gpdk090.scs'
VDD = 1.2
CORNERS = {'TT': ('NN', 27, 1.0), 'SS': ('SS', 125, 0.9), 'FF': ('FF', -40, 1.1)}


def header(corner):
    sec, temp, k = CORNERS[corner]
    return ('simulator lang=spectre\nglobal 0\ninclude "%s" section=%s\n'
            'parameters vsup=%g\nsimopt options temp=%g save=selected\n' % (MODELS, sec, VDD * k, temp))


def n(name, d, g, s, b, w, l=0.1, m=1):
    return '%s (%s %s %s %s) gpdk090_nmos1v w=%gu l=%gu m=%g\n' % (name, d, g, s, b, w, l, m)


def p(name, d, g, s, b, w, l=0.1, m=1):
    return '%s (%s %s %s %s) gpdk090_pmos1v w=%gu l=%gu m=%g\n' % (name, d, g, s, b, w, l, m)


def ssh(cmd):
    return subprocess.run(['ssh', '-n'] + OPT + [VM, cmd], capture_output=True, text=True, stdin=subprocess.DEVNULL)


def scp(src, dst, check=True):
    """Copy with no console input (a background job otherwise hangs Windows scp); retry a stalled transfer."""
    for attempt in (1, 2, 3):
        try:
            r = subprocess.run(['scp', '-O', '-q'] + OPT + [src, dst], stdin=subprocess.DEVNULL,
                               capture_output=True, timeout=90)
        except subprocess.TimeoutExpired:
            continue
        if r.returncode == 0 or not check:
            return r
    raise RuntimeError('scp failed: %s -> %s' % (src, dst))


def run(name, netlist, keep_netlist=True):
    """Simulate one netlist; return list of plots [{signal: array}]. The raw file on the VM is removed."""
    for sub in ('netlists', 'logs', 'raw_tmp'):
        os.makedirs(os.path.join(ROOT, sub), exist_ok=True)
    local = os.path.join(ROOT, 'netlists', name + '.scs')
    with open(local, 'w', newline='\n') as f:
        f.write(netlist)
    d = '%s/%s' % (REMOTE, name)
    # one login per simulation (each costs 10 s on this VM): netlist goes in on stdin, results come back as a tar
    cmd = ('source ~/.bashrc >/dev/null 2>&1; mkdir -p %s && cd %s && cat > tb.scs && %s tb.scs -format nutascii '
           '-raw tb.raw =log spectre.log </dev/null >/dev/null 2>&1; gzip -f tb.raw </dev/null; '
           'tar cf - spectre.log tb.raw.gz 2>/dev/null; cd /; rm -rf %s' % (d, d, SPECTRE, d if d.startswith('/') else '~/' + d))
    r = subprocess.run(['ssh'] + OPT + [VM, cmd], input=netlist.encode(), capture_output=True)
    got = {}
    if r.stdout:
        with tarfile.open(fileobj=io.BytesIO(r.stdout)) as tf:
            got = {m.name: tf.extractfile(m).read() for m in tf.getmembers() if m.name in ('spectre.log', 'tb.raw.gz')}
    tail = got.get('spectre.log', r.stderr).decode(errors='replace')
    with open(os.path.join(ROOT, 'logs', name + '.log'), 'w', errors='replace') as f:
        f.write(tail)
    if not re.search(r'completes with 0 errors', tail) or 'tb.raw.gz' not in got:
        raise RuntimeError('spectre failed for %s:\n%s' % (name, tail[-3000:]))
    raw = os.path.join(ROOT, 'raw_tmp', name + '.raw.gz')
    with open(raw, 'wb') as f:
        f.write(got['tb.raw.gz'])
    plots = parse(raw)
    os.remove(raw)
    return plots


def run_many(jobs, par=4):
    """Simulate several netlists {name: text} in ONE login, up to `par` at a time. Returns {name: plots}."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w') as tf:
        for name, text in jobs.items():
            with open(os.path.join(ROOT, 'netlists', name + '.scs'), 'w', newline=chr(10)) as f:
                f.write(text)
            m = tarfile.TarInfo(name + '/tb.scs')
            m.size = len(text.encode())
            tf.addfile(m, io.BytesIO(text.encode()))
    d = '/dev/shm/dvd_pbl_g90/batch_%d' % os.getpid()
    cmd = ('source ~/.bashrc >/dev/null 2>&1; mkdir -p %s && cd %s && tar xf - && ls | xargs -P %d -I X sh -c '
           '"cd X && %s tb.scs -format nutascii -raw tb.raw =log spectre.log </dev/null >/dev/null 2>&1; gzip -f tb.raw" '
           '</dev/null; ls | xargs -P %d -I X true; tar cf - */spectre.log */tb.raw.gz 2>/dev/null; cd /; rm -rf %s'
           % (d, d, par, SPECTRE, par, d))
    cmd = cmd.replace("ls | xargs -P %d -I X sh -c" % par, "ls > /tmp/pbl_jobs_$$; xargs -P %d -I X -a /tmp/pbl_jobs_$$ sh -c" % par)
    cmd = cmd.replace("ls | xargs -P %d -I X true;" % par, "rm -f /tmp/pbl_jobs_$$;")
    r = subprocess.run(['ssh'] + OPT + [VM, cmd], input=buf.getvalue(), capture_output=True)
    if not r.stdout:
        raise RuntimeError('batch failed: ' + r.stderr.decode(errors='replace')[-500:])
    out, bad = {}, []
    with tarfile.open(fileobj=io.BytesIO(r.stdout)) as tf:
        got = {m.name: tf.extractfile(m).read() for m in tf.getmembers() if m.isfile()}
    for name in jobs:
        log = got.get(name + '/spectre.log', b'').decode(errors='replace')
        with open(os.path.join(ROOT, 'logs', name + '.log'), 'w', errors='replace') as f:
            f.write(log)
        if 'completes with 0 errors' not in log or name + '/tb.raw.gz' not in got:
            bad.append((name, [x for x in log.split(chr(10)) if 'ERROR' in x][:3]))
            continue
        raw = os.path.join(ROOT, 'raw_tmp', name + '.raw.gz')
        with open(raw, 'wb') as f:
            f.write(got[name + '/tb.raw.gz'])
        out[name] = parse(raw)
        os.remove(raw)
    if bad:
        raise RuntimeError('spectre failed: %s' % bad)
    return out


def parse(path):
    import gzip
    lines = gzip.open(path, 'rt', errors='replace').read().split('\n')
    plots, i = [], 0
    while i < len(lines):
        if lines[i].startswith('No. Variables:'):
            nv = int(lines[i].split(':')[1])
        elif lines[i].startswith('No. Points:'):
            npt = int(lines[i].split(':')[1])
        elif lines[i].startswith('Variables:'):
            first = lines[i][len('Variables:'):].split()
            names = [first[1]] if first else []
            i += 1
            while len(names) < nv:
                names.append(lines[i].split()[1])
                i += 1
            assert lines[i].startswith('Values:'), lines[i]
            toks = []
            rest = lines[i][len('Values:'):].split()
            toks += rest
            i += 1
            while len(toks) < npt * (nv + 1):
                toks += lines[i].split()
                i += 1
            if any(',' in z for z in toks[:2 * (nv + 1)]):
                toks = [z.split(',')[0] for z in toks]
            a = np.array(toks, dtype=float).reshape(npt, nv + 1)[:, 1:]
            plots.append({nm: a[:, k] for k, nm in enumerate(names)})
            continue
        i += 1
    return plots


def crossings(t, v, level, tstart=0.0):
    idx = np.where((v[:-1] < level) & (v[1:] >= level) & (t[1:] > tstart))[0]
    return t[idx] + (level - v[idx]) * (t[idx + 1] - t[idx]) / (v[idx + 1] - v[idx])


def freq(plot, sig, tstart, min_swing=0.2):
    t, v = plot['time'], plot[sig]
    w = v[t > tstart]
    if w.max() - w.min() < min_swing:
        return 0.0
    c = crossings(t, v, (w.max() + w.min()) / 2, tstart)
    return (len(c) - 1) / (c[-1] - c[0]) if len(c) > 2 else 0.0


def avg(plot, sig, tstart):
    t, v = plot['time'], plot[sig]
    k = t > tstart
    return np.trapezoid(v[k], t[k]) / (t[k][-1] - t[k][0])
