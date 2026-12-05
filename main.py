import json, os, re

M = {'happy': 'yay', 'sad': 'sorry', 'tired': 'rest', 'anxious': 'breathe',
     'angry': 'vent', 'excited': 'woohoo', 'lonely': 'beside', 'bored': 'game'}
W = re.compile(r'[^\W_]+')


def words(s):
    return W.findall(s)


def names(s):
    return [w for w in words(s) if w != 'I' and w[0].isupper()]


ind = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
outd = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
os.makedirs(outd, exist_ok=True)
for fn in sorted(os.listdir(ind)):
    if not fn.endswith('.in'):
        continue
    c = json.load(open(os.path.join(ind, fn), encoding='utf-8'))
    mset = {w.lower() for w in words(c['message']) if len(w) >= 3}
    users = [h[6:] for h in c['history'] if h.startswith('user: ')]
    comps = [h[11:] for h in c['history'] if h.startswith('companion: ')]
    rec = []
    for line in users:
        if any(len(w) >= 3 and w.lower() in mset for w in words(line)):
            for n in names(line):
                if n not in rec:
                    rec.append(n)
    mn = []
    for n in names(c['message']):
        if n not in mn:
            mn.append(n)
    reply = c['name'] + ', ' + M[c['mood']] + '! ' + (' '.join(rec) + ' ' if rec else '') + 'sweetheart mode on, always here for you.'
    if comps and [w.lower() for w in words(reply)] == [w.lower() for w in words(comps[-1])]:
        reply += ' again.'
    rem, cur = [], ''
    for n in mn:
        t = n if not cur else cur + ' ' + n
        if len(t) > 100:
            rem.append(cur)
            cur = n
        else:
            cur = t
    if cur:
        rem.append(cur)
    p = os.path.join(outd, fn[:-3] + '.out')
    with open(p, 'w', encoding='utf-8') as f:
        f.write(json.dumps({'reply': reply, 'remember': rem}) + '\n')
    os.chmod(p, 0o644)
