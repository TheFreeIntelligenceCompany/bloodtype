import re, ast
base = '/private/tmp/claude-501/s/142420472844/scratchpad'
src = base + '/ref/vendor/pulldown-cmark/src'

def lit(s):
    out = ''
    for c in s:
        o = ord(c)
        if c == '"': out += '\\"'
        elif c == '\\': out += '\\\\'
        elif c == '$': out += '$$'
        elif c == '\n': out += '\\n'
        elif c == '\t': out += '\\t'
        elif o < 32 or o == 127 or (0x80 <= o < 0xa0): out += '\\u{%X}' % o
        elif o >= 0x80: out += '\\u{%X}' % o
        else: out += c
    return '"%s"' % out

def rows(items, per):
    return ''.join('    ' + ', '.join(items[i:i+per]) + ',\n' for i in range(0, len(items), per))

def arr(name, ty, items, per):
    return 'const %s: [%s; %d] = [\n%s]\n' % (name, ty, len(items), rows(items, per))

def unrust(s):
    s = re.sub(r'\\u\{([0-9A-Fa-f]+)\}', lambda m: chr(int(m[1], 16)), s)
    return s.replace('\\\\', '\\').replace('\\"', '"')

ent = re.findall(r'\(b"([A-Za-z0-9]+)", "((?:[^"\\]|\\.)*)"\)', open(src + '/entities.rs').read())
assert len(ent) == 2125
assert [e[0] for e in ent] == sorted(e[0] for e in ent)

tags = re.search(r'const HTML_TAGS: \[&str; 62\] = \[(.*?)\];', open(src + '/scanners.rs').read(), re.S)[1]
tags = re.findall(r'"([a-z0-9]+)"', tags)
assert len(tags) == 62

p = open(src + '/puncttable.rs').read()
def nums(name):
    body = re.search(r'const %s: \[u16; \d+\] = \[(.*?)\];' % name, p, re.S)[1]
    body = re.sub(r'//.*', '', body)
    return [x.strip() for x in body.split(',') if x.strip()]
tab, masks = nums('PUNCT_TAB'), None
m = re.search(r'const (PUNCT_MASKS): \[u16; \d+\]', p)
masks = nums('PUNCT_MASKS')
assert len(tab) == len(masks) == 727

fold = [l.split() for l in open(base + '/oracle-c1/fold.txt')]
fold = [f for f in fold if int(f[0], 16) >= 128]

out = open(base + '/c1gen/body.blood').read()
out += arr('HTML_TAGS', 'str', [lit(t) for t in tags], 10)
out += arr('ENTITY_NAMES', 'str', [lit(e[0]) for e in ent], 8)
out += arr('ENTITY_VALUES', 'str', [lit(unrust(e[1])) for e in ent], 8)
out += arr('PUNCT_TAB', 'u16', tab, 12)
out += arr('PUNCT_MASKS', 'u16', masks, 12)
out += arr('FOLD_FROM', 'u32', ['0x' + f[0].upper() for f in fold], 10)
out += arr('FOLD_TO', 'str', ['"%s"' % ''.join('\\u{%s}' % x.upper() for x in f[1:]) for f in fold], 6)
open(base + '/w/c1/src/crates/cmark.blood', 'w').write(out)
print(len(fold))
