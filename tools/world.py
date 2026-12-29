#!/usr/bin/env python3
"""Writes src/world.blood from two lists, so that parallel branches can add lines without conflicts.

tools/cells.txt    <Cell name> | <Blood type>            a shared value (Rust Arc<Mutex<T>>)
                   <Chan name> | <Blood type>            a channel of that type
tools/statics.txt  <module>.<NAME> | <handle> | <first value>
                   where <handle> is Flag, Counter, Signal or a Cell name

A static is `bloodtype.world.<MODULE>_<NAME>`; its module says
    pub const NAME: bloodtype.world.CellX = bloodtype.world.<MODULE>_<NAME>
"""
import re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'src/world.blood'

def rows(name):
    seen, out = set(), []
    for line in (ROOT / 'tools' / name).read_text().splitlines():
        if not line.strip() or line.startswith('#'): continue
        parts = [p.strip() for p in line.split(' | ')]
        if parts[0] in seen: continue
        seen.add(parts[0]); out.append(parts)
    return out

def table(name): return re.sub(r'(?<!^)([A-Z])', r'_\1', name).lower()

def main():
    text = OUT.read_text()
    cells, statics = rows('cells.txt'), rows('statics.txt')
    # The API of a cell and of a channel is the text between these markers in the templates below.
    cell_t = (ROOT / 'tools/cell.tmpl').read_text()
    chan_t = (ROOT / 'tools/chan.tmpl').read_text()
    o = ['/// Shared values behind Copy handles: one table for each Rust `Mutex<T>` or channel type.',
         '/// A handle is an index, so cloning a struct that holds one shares the value, like `Arc`.',
         '/// Written by tools/world.py from tools/cells.txt and tools/statics.txt. Do not edit.',
         'namespace bloodtype.world', '', 'pub struct Tables {']
    for n, t in cells:
        box = 'Queue' if n.startswith('Chan') else 'Slot'
        o.append(f'    {table(n)}: Vec<bloodtype.rt.{box}<{t}>> = []')
    o.append('}\n')
    for n, t in cells:
        o.append((chan_t if n.startswith('Chan') else cell_t).replace('@NAME@', n).replace('@TABLE@', table(n)).replace('@TYPE@', t))
    ids, push, known = {}, [], {n for n, _ in cells}
    for full, handle, first in statics:
        i = ids.get(handle, 0); ids[handle] = i + 1
        ty = f'bloodtype.rt.{handle}' if handle in ('Flag', 'Counter', 'Signal') else f'bloodtype.world.{handle}'
        if ty.startswith('bloodtype.world') and handle not in known: raise SystemExit(f'statics.txt: {full}: {handle} is not in cells.txt')
        o.append(f'pub const {full.replace(".", "_").upper()}: {ty} = {ty} {{ id: {i} }}')
        if handle == 'Flag': push.append(f'    w.flags.push({first})')
        elif handle == 'Signal': push.append('    w.signals.push(bloodtype.rt.SignalState {})')
        elif handle == 'Counter': push.append(f'    w.counters.push({first})')
        else: push.append(f'    w.tables.{table(handle)}.push(bloodtype.rt.Slot {{ value: Option.Some({first}) }})')
    o += ['', '/// The first values of the statics above, in the order of their ids.', 'pub fn statics(mut w: bloodtype.rt.World) {', *push, '}', '']
    new = '\n'.join(o)
    if new != text: OUT.write_text(new)

if __name__ == '__main__': main()
