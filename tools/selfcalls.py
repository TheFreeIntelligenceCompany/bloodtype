"""Lists functions that call themselves from inside a closure or a `do` block: Blood cannot link those."""
import glob, re
for f in sorted(glob.glob('src/**/*.blood', recursive=True)):
    s = re.sub(r'//[^\n]*', '', open(f).read())
    ns = (re.search(r'^namespace (\S+)', s, re.M) or [0, ''])[1]
    for m in re.finditer(r'^(?:pub |priv )?fn ([\w.]+)[^\n]*\{\n(.*?)^\}', s, re.M | re.S):
        name, body = m[1], m[2]
        short = name.split('.')[-1]
        pat = rf'(?<![\w.])(?:{re.escape(ns)}\.)?{re.escape(name)}\(' if '.' not in name else rf'(?:\.{short}|{re.escape(name)})\('
        for c in re.finditer(pat, body):
            stack = []
            for i in range(c.start()):
                if body[i] == '{':
                    head = body[body.rfind('\n', 0, i) + 1:i].strip()
                    head = re.split(r'=>\s*(?=[^)]*$)', head)[-1]
                    params = re.match(r'\s*[\w ,()]*=>', body[i + 1:i + 120])
                    block = re.search(r'(^|\W)(if|while|for|match|loop|else)\b(?!.*\)\s*\([^()]*$)', head)
                    stack.append(head.endswith(')') and (not block or bool(params) and 'match' not in head) or head.endswith(' fn'))
                elif body[i] == '}' and stack: stack.pop()
            if any(stack):
                print(f'{f}:{s[:m.start(2) + c.start()].count(chr(10)) + 1}: {name}')
                break
