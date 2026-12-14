"""Verify release inputs and prepare a portable Linux GPU work folder. Python 3.11+, standard library."""
from pathlib import Path, PurePosixPath
import argparse, hashlib, json, re, shutil, zipfile

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def release_path(name):
    sums = {line.split()[1]: line.split()[0] for line in (ROOT / 'SHA256SUMS.txt').read_text('ascii').splitlines() if line.strip()}
    path = ROOT / 'production' / name
    if not path.is_file():
        raise SystemExit(f'Missing production/{name}. Download the release asset first.')
    if digest(path) != sums[name]:
        raise SystemExit(f'Wrong checksum for {name}. Use release assets matching the code version.')
    return path


def extract(name, destination):
    path = release_path(name)
    if destination.exists():
        raise SystemExit(f'Refusing to overwrite {destination}. Use a fresh folder.')
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        if len(set(names)) != len(names):
            raise ValueError('Duplicate member')
        for key in names:
            if (not re.fullmatch(r'[\w./-]+', key, re.ASCII) or '..' in key or PurePosixPath(key).is_absolute()):
                raise ValueError('Unexpected member path')
        records = json.loads(z.read('inputs.json')) if name == 'skyway.zip' else None
        if records is not None and (len(records) != 327 or set(records) != set(names) - {'inputs.json'}):
            raise ValueError('Incomplete render scene')
        destination.mkdir(parents=True, exist_ok=False)
        for key in names:
            target = destination / key
            target.parent.mkdir(parents=True, exist_ok=True)
            with z.open(key) as src, target.open('xb') as out:
                shutil.copyfileobj(src, out, 1024 * 1024)
            if records is not None and key != 'inputs.json':
                if target.stat().st_size != records[key]['size'] or digest(target) != records[key]['sha256']:
                    raise ValueError(f'Input mismatch for {key}')
    print(f'Extracted {name} to {destination}')


def plan(frame=None, seconds=None, shard=None):
    header, *rows = (ROOT / 'renderer' / 'full.txt').read_text('ascii').splitlines()
    if len(rows) != 59:
        raise ValueError('Expected 59 two-second rows')
    if frame is not None:
        if not 1 <= frame <= 7080:
            raise ValueError('Use a 1-based frame in [1,7080]')
        i = frame - 1
        a, b = rows[i // 120].split()[2:4]
        rows = [f'{i} 0 {a} {b} still']
    elif seconds is not None:
        a, b = seconds
        if not (0 <= a < b <= 118 and a % 2 == b % 2 == 0):
            raise ValueError('Use two even seconds in [0,118], e.g. 104 118')
        rows = rows[a // 2:b // 2]
    elif shard is not None:
        i, n = shard
        if not 1 <= i <= n <= len(rows):
            raise ValueError('Use shard index and count, both 1-based')
        # Contiguous intervals keep temporal history. Use both views’ sample counts as a cost estimate.
        weights = [sum(map(int, r.split()[2:4])) for r in rows]
        prefix = [0]
        for weight in weights:
            prefix.append(prefix[-1] + weight)
        cuts = [0]
        for k in range(1, n):
            options = range(cuts[-1] + 1, len(rows) - (n - k) + 1)
            cuts.append(min(options, key=lambda x: abs(n * prefix[x] - prefix[-1] * k)))
        cuts.append(len(rows))
        rows = rows[cuts[i-1]:cuts[i]]
    return '\n'.join([header, *rows]) + '\n'


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder', nargs='?', type=Path, help='New work directory')
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument('--authoring', action='store_true', help='Unpack authoring.zip into inputs/')
    group.add_argument('--frame', type=int)
    group.add_argument('--seconds', nargs=2, type=int, metavar=('FROM', 'TO'))
    group.add_argument('--shard', nargs=2, type=int, metavar=('INDEX', 'COUNT'))
    args = ap.parse_args()
    if args.authoring:
        if args.folder is not None:
            ap.error('--authoring always uses inputs/')
        extract('authoring.zip', ROOT / 'inputs')
        return
    if args.folder is None:
        ap.error('Provide a new output directory')
    instructions = plan(args.frame, args.seconds, args.shard)
    extract('skyway.zip', args.folder)
    for name in ('launch.cu', 'trace.cu', 'shared.h', 'rain.h', 'post.h', 'weather.h'):
        shutil.copyfile(ROOT / 'renderer' / name, args.folder / name)
    (args.folder / 'take.txt').write_text(instructions, 'ascii', newline='\n')
    print(instructions)


if __name__ == '__main__':
    main()

