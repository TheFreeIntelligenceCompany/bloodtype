import sys, re, random, glob, os, subprocess
exec(open('/private/tmp/claude-501/s/142420472844/scratchpad/c1gen/fuzz.py').read().split("if __name__")[0])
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

groups = []
def group(name, recs):
    seen = set(); uniq = []
    for r in recs:
        if r not in seen: seen.add(r); uniq.append(r)
    data, out = run_oracle(uniq)
    cases = [(m, s, o) for (m, s), o in zip(uniq, out) if o != 'PANIC']
    groups.append((name, cases))

spec = suite('spec')
size = 100
for i in range(0, len(spec), size):
    group('CommonMark spec examples %d' % (i // size + 1), [('a', d) for d in spec[i:i+size]])
group('spec examples without extensions', [('c', d) for d in spec[::5]])
group('tables', [(m, d) for d in suite('table') + suite('gfm_table') for m in 'at'])
group('strikethrough', [('a', d) for d in suite('strikethrough') + suite('gfm_strikethrough') + [
    '~~a~~', '~a~', '~~~a~~~', 'a~~b~~c', '~~a~b~~', '*a ~~b* c~~', '~~**a**~~', '| ~~a~~ | ~b~ |\n|-|-|\n', '~~a\nb~~', '\\~~a~~', '~~ a ~~']])
group('task lists', [('a', d) for d in suite('gfm_tasklist') + [
    '- [ ] a\n- [x] b\n- [X] c\n', '1. [x] a\n2. [ ] b\n', '- [ ]\n', '- [x]\n  text\n', '- [ ] a\n\n- [x] b\n', '- [] a\n', '- [y] a\n',
    '* [ ] a\n  * [x] b\n', '> - [ ] q\n', '[ ] not a list\n', '- [x] # heading\n', '- [x]\ta\n', '- [x]  **a**\nlazy\n', '- [ ] a\n  - b\n\n  c\n']])
group('regressions 1', [('a', d) for d in suite('regression')[:120]])
group('regressions 2', [('a', d) for d in suite('regression')[120:]])
group('nested lists', [('a', d) for d in [
    '- a\n  - b\n    - c\n      - d\n- e\n', '1. a\n   1. b\n      1. c\n2. d\n', '- a\n\n  - b\n\n- c\n', '- a\n\t- b\n\t\t- c\n',
    '* a\n+ b\n- c\n', '10) a\n11) b\n', '- a\n> b\n- c\n', '- > a\n  > - b\n  >   c\n', '- ```\n  x\n\n  y\n  ```\n- z\n', '-\n\n  a\n', '- a\n - b\n  - c\n   - d\n    - e\n',
    '1. a\n\n       code\n\n2. b\n', '- | a |\n  |---|\n  | 1 |\n- b\n', '- # h\n  setext\n  ---\n', '> - a\n>\n>   b\n> - c\n', '- a\nlazy\n  - b\nlazy 2\n', '- [a]: /u\n\n  [a]\n', '- a\n\n\n- b\n', '2. a\n1. b\n', 'p\n2. not a list\n', 'p\n1. list\n', 'p\n-\n', '- <div>\n  x\n  </div>\n- y\n', '-\t\tindented\n']])
doc = ('# Title *x* #\r\n\r\nA paragraph with **bold**, _em_, ~~gone~~, `code`, [a link](http://x.y "t"), ![img](<a b.png>), <span a="1">x</span>,\n'
    'a [ref][r] and <http://auto.link> &amp; &#x1F600; é中\\*.  \nhard\\\nbreak\n\n[r]: /url \'Ref\ntitle\'\n\n> quote\n> - [x] task\n> - [ ] two\n>\n>   ```rust\n>   fn main() {}\n>   ```\n\n'
    '| a | b\\|c | `d` |\n|:--|:-:|--:|\n| *1* | 2 |\n| 3 | 4 | 5 | 6 |\n\n1. one\n\n   two\n2. three\n\n    indented code\n\n***\n\nSetext\n===\n\n<!-- comment\n-->\n<pre>\nraw\n</pre>\n~~~\nunclosed fence')
def cuts(d, every):
    n = len(d)
    return [('a', d[:i]) for i in range(1, n + 1, every)]
for k in range(3):
    group('unfinished documents %d' % (k + 1), cuts(doc, 1)[k*200:(k+1)*200])
group('unfinished blocks and inlines', [('a', d[:i]) for d in [
    '```js\nx\n```', '> ```\n> a\n\n', '| a | b |\n| - | - |\n| 1', '[a](http://x "y', '![a](b', '**a *b', '`` a `', '<a href="x', '<!-- x', '<![CDATA[x', '<?x', '<!DOCTYPE', '- [ ', '1. a\n   ```\n', '[r]: <u', '[r]: /u "t\n', 'a\n|', 'a\n|-', '&am', '<http://a'] for i in range(1, len(d) + 1)])
group('edge inputs', [(m, d) for d in ['', ' ', '\n', '\r\n', '\t', '\x00', 'a\r\nb\r\nc', 'a\rb', '# \n', '#\n', '```\r\na\r\n```\r\n', '<div>\r\n\r\n', '[ẞ]\n\n[SS]: /u\n', '[Á b]\n\n[á   B]: /u\n', '*a **b** c*', '***a***', '_a_b', 'a*"b"*', '[' * 40 + ']' * 40, '(' * 40, '[a](' + '(' * 40 + ')' * 40 + ')', '&#0;&#xD800;&#x110000;&nbsp;&ngE;&nope;', '\u00a0*a*\u00a0', '—**a**—', '“_q_”'] for m in 'act'])

total = sum(len(c) for _, c in groups)
out = ['namespace typo.crates.cmark', '',
       '// Expected values come from the vendored pulldown-cmark 0.13.0, run on the same inputs. Mode `a` has tables,',
       '// task lists and strikethrough, `t` tables alone and `c` none.', '']
helpers = open(base + '/c1gen/helpers.blood').read().split('\n', 1)[1].strip()
out += [helpers, '', '''/// `cases` holds a mode, a source and the expected dump for each case.
priv fn run_cases(cases: [str]) needs { std.test.Asserts } {
    let i: u64 = 0
    while i < cases.len() {
        let got = dump(cases[i], cases[i + 1])
        std.test.assert_eq_str(cases[i + 1], got, cases[i + 2])
        i += 3
    }
}''', '']
for n, (name, cases) in enumerate(groups):
    out.append('const CASES_%d: [str; %d] = [' % (n, len(cases) * 3))
    for m, s, o in cases:
        out.append('    %s, %s,\n    %s,' % (lit(m), lit(s), lit(o)))
    out.append(']')
    out.append('test "%s (%d cases)" { run_cases(CASES_%d) }' % (name, len(cases), n))
    out.append('')
out.append('''test "a reference definition before trailing spaces does not fail" {
    // pulldown-cmark 0.13.0 panics on this; the port gives an empty item.
    let got = dump("a", "- [b]: /url\\n      ")
    std.test.assert_eq_str("events", got, "<ul@0-18|<li@0-18|>li@0-18|>ul@0-18|")
}

test "parse gives the events of parse_offsets" {
    let source = "# a\\n\\n- [x] ~~b~~\\n\\n|c|\\n|-|\\n"
    let options = Options { enable_tables: true, enable_strikethrough: true, enable_tasklists: true }
    let events = parse(source, options)
    let spanned = parse_offsets(source, options)
    assert events.len() == spanned.len()
    for i in 0..events.len() {
        assert events[i] == spanned[i].0
    }
}

priv fn megabyte(unit: str) -> str {
    let out = ""
    while out.len() < 1_048_576 { out.push(unit) }
    out
}

test "a 1 MB document parses in under a second" {
    let unit = "## Heading\\n\\nSome *emphasis*, **strong**, ~~struck~~, `code` and [a link](http://example.com/x \\"t\\") here.\\n\\n- [x] done\\n  - nested &amp; more\\n\\n| a | b |\\n|---|---|\\n| 1 | 2 |\\n\\n> quoted text\\n\\n```rust\\nfn main() {}\\n```\\n\\n"
    let source = megabyte(unit)
    // Unbalanced runs, which a quadratic parser takes minutes over.
    let hostile: Vec<str> = [megabyte("*a* _b_ "), megabyte("[a]("), megabyte("` `` "), megabyte("<!--a "), megabyte("> ")[..65536].clone()]
    let options = Options { enable_tables: true, enable_strikethrough: true, enable_tasklists: true }
    provide { std.sys.Host } {
        let begin = std.sys.Clock.now()
        let events = parse(source, options)
        let elapsed = std.sys.Clock.now() - begin
        assert events.len() > 100_000
        std.sys.Stdio.eprintln("1 MB: ${events.len()} events, $elapsed ns")
        assert elapsed < 1_000_000_000
        for i in 0..hostile.len() {
            let start = std.sys.Clock.now()
            let count = parse(hostile[i], options).len()
            let took = std.sys.Clock.now() - start
            std.sys.Stdio.eprintln("hostile $i: $count events, $took ns")
            assert took < 5_000_000_000
        }
    }
}''')
open(base + '/w/c1/src/crates/cmark_tests.blood', 'w', newline='').write('\n'.join(out) + '\n')
print(total, [(n, len(c)) for n, c in groups])
