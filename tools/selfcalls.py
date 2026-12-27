"""Lists closures that call the function they are written in: Blood refuses to link those
(`bad_callback`). Take the child out, call, put it back; or call through a second function."""
import glob, re, sys

def strip(s):
    """Blanks comments and string text, keeping `${...}` and the length."""
    out, i, n, stack = [], 0, len(s), []
    in_str = False
    while i < n:
        c = s[i]
        if in_str:
            if c == '\\': out.append('  '); i += 2; continue
            if c == '$' and s[i + 1:i + 2] == '{': stack.append('i'); in_str = False; out.append('  '); i += 2; continue
            if c == '"': in_str = False
            out.append('\n' if c == '\n' else ' '); i += 1; continue
        if s.startswith('//', i):
            j = s.find('\n', i); j = n if j < 0 else j
            out.append(' ' * (j - i)); i = j; continue
        if c == "'":
            m = re.match(r"'(\\u\{[^}]*\}|\\.|[^\\'])'", s[i:i + 14])
            if m: out.append(' ' * len(m[0])); i += len(m[0]); continue
        if c == '"': in_str = True; out.append(' '); i += 1; continue
        if c == '{' and stack: stack.append('b')
        if c == '}' and stack and stack.pop() == 'i': in_str = True; out.append(' '); i += 1; continue
        out.append(c); i += 1
    return ''.join(out)

fns, short = {}, {}
for f in sorted(glob.glob('src/**/*.blood', recursive=True)):
    if f.endswith('_tests.blood'): continue
    s = strip(open(f).read()); ns = re.search(r'^namespace (\S+)', s, re.M)
    if not ns: continue
    ns = ns[1]
    for m in re.finditer(r'^(?:@\w+(?:\([^\n]*\))? )*(?:pub |priv )?fn ([\w.]+)', s, re.M):
        end = s.find('\n}\n', m.end()); eol = s.find('\n', m.end())
        if s[m.end():eol].rstrip().endswith('}'): end = eol
        fns[(ns, m[1])] = (f, s, m.end(), end)
        short.setdefault(m[1].split('.')[-1], []).append((ns, m[1]))

def callees(ns, text):
    for c in re.finditer(r'((?:[\w]+\.)*)(\w+)(?:<[^<>()]*>)?\(', text):
        q, name = c[1][:-1], c[2]
        if q and (q, name) in fns: yield (q, name), c.start()
        elif not q and (ns, name) in fns: yield (ns, name), c.start()
        elif q:
            full = f'{q}.{name}'
            hit = [k for k in short.get(name, []) if '.' in k[1] and (full == k[0] + '.' + k[1] or (k[0] == ns and full == k[1]))]
            if hit: yield hit[0], c.start()
            else:
                # A method on a value: only when the name is unique among methods.
                cand = [k for k in short.get(name, []) if '.' in k[1]]
                if len(cand) == 1 and not q.startswith('std') : yield cand[0], c.start()
        elif text[max(0, c.start() - 1)] == '.':
            cand = [k for k in short.get(name, []) if '.' in k[1]]
            if len(cand) == 1: yield cand[0], c.start()

def closures(s, a, b):
    """The spans of closure blocks between a and b."""
    stack = []
    body = s.find('{', a)
    for i in range(a, b):
        if s[i] == '{':
            head = s[s.rfind('\n', 0, i) + 1:i].rstrip()
            block = re.search(r'\b(if|while|for|match|loop|else|catch|needs|fails|struct|enum|provide|scope|try)\b[^{}]*$', head)
            params = re.match(r'\s*(mut |move )?[\w(][\w ,():.<>]*=>|\s*=>', s[i + 1:i + 200])
            stack.append((i, (bool(params) and not re.search(r'\bmatch\b[^{}]*$|\bcatch$', head)) or (head.endswith(')') and not block)))
        elif s[i] == '}' and stack:
            j, is_closure = stack.pop()
            if is_closure: yield j, i

bad = 0
for k, (f, s, a, b) in fns.items():
    for x, y in closures(s, a, b):
        for c, at in callees(k[0], s[x:y]):
            if c == k:
                print(f'{f}:{s.count(chr(10), 0, x + at) + 1}: {k[1]}'); bad = 1; break
sys.exit(bad)
