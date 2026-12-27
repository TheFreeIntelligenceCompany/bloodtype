"""package.py ORIGINAL.tar.gz OUT TARGET=BINARY...: release archives and manifest.json.

Takes the documentation layout from a release archive of the Rust typo of the same version, and
puts the Blood program, README and licenses in it. `typo update --self` reads manifest.json.
"""
import hashlib, io, json, re, sys, tarfile
from pathlib import Path
root = Path(__file__).resolve().parent.parent
original, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
version = re.search(r'version: "([^"]+)"', (root / 'package.blood').read_text())[1]
files = {}
with tarfile.open(original) as t:
    for m in t.getmembers():
        if m.isfile(): files[m.name.split('/', 1)[1]] = t.extractfile(m).read()
for name, source in {'README.typo.md': 'README.md', 'LICENSE': 'LICENSE', 'THIRD_PARTY_NOTICES.md': 'THIRD_PARTY_NOTICES.md'}.items():
    files[name] = (root / source).read_bytes()
for p in (root / 'vendor').rglob('*'):
    if p.is_file() and re.search('license|copying|notice', p.name, re.I): files[f'licenses/{p.relative_to(root)}'] = p.read_bytes()
files['licenses/src/edit/JSDIFF-LICENSE'] = (root / 'src/edit/JSDIFF-LICENSE').read_bytes()
for name in ['LICENSE', 'THIRD-PARTY-NOTICES.md', 'UNICODE-LICENSE.txt']:  # of the runtime inside the program
    files[f'licenses/blood/{name}'] = (Path.home() / '.blood/default' / name).read_bytes()
artifacts, sums = {}, []
for pair in sys.argv[3:]:
    target, binary = pair.split('=', 1); stem = f'typo-{version}-{target}'
    files['bin/typo'] = Path(binary).read_bytes()
    files['NOTICE'] = (f'typo {version} ({target}), written in Blood: https://github.com/TheFreeIntelligenceCompany/typo-blood\n'
        'README.md, CHANGELOG.md, docs/ and examples/ in this archive are from Pi 1.0.0 (MIT, Mario Zechner\n'
        'and the Pi contributors, LICENSE.pi): https://github.com/earendil-works/pi/tree/v1.0.0\n').encode()
    archive = out / f'{stem}.tar.gz'
    with tarfile.open(archive, 'w:gz', compresslevel=9) as t:
        for name in sorted(files):
            i = tarfile.TarInfo(f'{stem}/{name}'); i.size = len(files[name]); i.mtime = 946684800; i.mode = 0o755 if name == 'bin/typo' else 0o644
            t.addfile(i, io.BytesIO(files[name]))
    data = archive.read_bytes(); digest = hashlib.sha256(data).hexdigest(); sums.append(f'{digest}  {archive.name}')
    artifacts[target] = {'version': version, 'target': target, 'archive': archive.name, 'sha256': digest, 'sizeBytes': len(data), 'binary': 'bin/typo', 'stripComponents': 1}
(out / 'manifest.json').write_text(json.dumps({'kind': 'typo-managed-release', 'schemaVersion': 1, 'product': 'typo', 'version': version, 'artifacts': artifacts}, indent=2) + '\n')
(out / 'SHA256SUMS.txt').write_text('\n'.join(sums) + '\n')
