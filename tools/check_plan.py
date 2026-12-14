"""Offline schedule tests. No GPU or external Python package needed."""
from prepare import plan

def rows(**kwargs):
    return plan(**kwargs).splitlines()[1:]

def main():
    schedule = rows(seconds=(0, 118))
    assert len(schedule) == 59
    for i, line in enumerate(schedule):
        a, b, fpv, pano, shot = line.split()
        assert int(a) == 120*i and int(b) == 120*(i+1)
        assert shot == f'w{i*120:04d}' and int(fpv) > 0 and int(pano) > 0
    for count in range(1, 60):
        assert [r for i in range(1, count+1) for r in rows(shard=(i,count))] == schedule
    assert rows(frame=6461) == ['6460 0 48 36 still']
    assert rows(frame=1)[0].startswith('0 0 ')
    assert rows(frame=7080)[0].startswith('7079 0 ')
    assert rows(seconds=(104,118)) == schedule[52:]
    for bad in ({'frame':0}, {'frame':7081}, {'seconds':(3,8)}, {'shard':(3,2)}):
        try:
            plan(**bad)
        except ValueError:
            continue
        raise AssertionError(bad)
    print('OK: 7080 frames, 59 segment pairs, contiguous partitions for 1 to 59 workers')

if __name__ == '__main__':
    main()

