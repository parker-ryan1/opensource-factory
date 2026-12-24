"""Lists every body, joint and different part of the design. Writes EXPORT/uses.json and one wrapper assembly per different part.
python list_bodies.py EXPORT      (EXPORT/project holds the design's text files)"""
import re, json, sys
X = sys.argv[1]; P = X + '/project/'; U = []; J = []


def walk(f, pre):
    for l in open(P + f + '.txt', encoding='utf8'):
        l = l.strip(); m = re.match(r'use (\w+) = (part|assembly)\("([^"]+)"(?:, (.*))?\)$', l)
        if m:
            n, k, p, a = m.groups(); a = a or ''; mirror = 'mirror' in a; a = ', '.join(x for x in a.split(', ') if x and 'mirror' not in x)
            if k == 'assembly': walk(p, pre + n + '.')
            else: U.append(dict(name=pre + n, part=p, args=a, mirror=mirror))
        m = re.match(r'joint (\w+) = (\w+)\(([\w.]+), ([\w.]+)(.*)\)$', l)
        if m: J.append(dict(name=pre + m[1], kind=m[2], a=pre + m[3], b=pre + m[4], rest=m[5]))


walk('main.asm', ''); V = sorted({(u['part'], u['args']) for u in U})
for i, (p, a) in enumerate(V):
    open(f'{P}zz{i}.asm.txt', 'w', newline='\n').write(f'partdown 2\nassembly "One" {{\n  use a = part("{p}"{", " + a if a else ""})\n}}\n')
for u in U: u['v'] = V.index((u['part'], u['args']))
json.dump(dict(U=U, J=J, V=V), open(X + '/uses.json', 'w'), indent=0); print(len(U), 'bodies', len(J), 'joints', len(V), 'different parts')
