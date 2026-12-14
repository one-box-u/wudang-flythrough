"""Assemble verified contiguous OptiX segment pairs without re-encoding video."""
from pathlib import Path
import argparse
import json
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
NOTICE = (
    "produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH "
    "2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. / "
    "© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed "
    "by ESA WorldCover consortium. Zanaga et al., ESA WorldCover 10 m 2021 v200. / "
    "Meta and World Resources Institute (WRI) – 2024. High Resolution Canopy Height Maps (CHM). "
    "Source imagery for CHM © 2016 Maxar. Both datasets clipped and adapted, CC BY 4.0. / "
    "Wudang Flythrough by one-box-u, CC BY 4.0. See CREDITS.md."
)


def probe(path):
    info = subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', path])
    return json.loads(info)['streams']


def inspect(path, suffix, frames, sound=False, spherical=False):
    streams = probe(path)
    video = streams[0]
    height = 2160 if suffix == 'A' else 1920
    if (video.get('codec_name') != 'h264' or video.get('pix_fmt') != 'yuv420p'
            or video.get('width') != 3840 or video.get('height') != height
            or video.get('avg_frame_rate') != '60/1' or int(video.get('nb_frames', 0)) != frames
            or abs(float(video['duration']) - frames / 60) > 0.001):
        raise ValueError(f'Incompatible video stream in {path}')
    if sound and (len(streams) != 2 or streams[1].get('codec_name') != 'aac'
                  or abs(float(streams[1]['duration']) - frames / 60) > 0.023):
        raise ValueError(f'Audio mismatch in {path}')
    if spherical and not any(d.get('projection') == 'equirectangular' for d in video.get('side_data_list', [])):
        raise ValueError('Spherical Video V2 metadata missing')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('segments', type=Path, help='Folder containing all wNNNN_A.mp4 and wNNNN_B.mp4 pairs')
    p.add_argument('--out', type=Path, required=True, help='New directory for finished files')
    p.add_argument('--seconds', type=int, nargs=2, default=(0, 118), metavar=('FROM', 'TO'))
    p.add_argument('--audio', type=Path, help='Full-length soundtrack, e.g. inputs/audio/master.m4a')
    p.add_argument('--spatial', type=Path, help='Path to the official spatialmedia Python package directory')
    args = p.parse_args()
    a, b = args.seconds
    if not (0 <= a < b <= 118 and a % 2 == b % 2 == 0):
        p.error('Use two even seconds within 0 to 118')
    if args.out.exists():
        p.error('Choose a new output directory')
    if args.audio and not args.audio.is_file():
        p.error('Missing input soundtrack')
    if args.spatial and not (args.spatial / '__main__.py').is_file():
        p.error('Expected a spatialmedia directory containing __main__.py')
    all_names = {sid: [f'w{n:04d}_{sid}.mp4' for n in range(a*60, b*60, 120)] for sid in 'AB'}
    for sid, names in all_names.items():
        for name in names:
            inspect(args.segments / name, sid, 120)
    args.out.mkdir(exist_ok=False, parents=True)
    with tempfile.TemporaryDirectory(dir=args.out) as folder:
        tmp = Path(folder)
        for sid, names in all_names.items():
            dest = tmp / ('Wudang-FPV.mp4' if sid == 'A' else 'Wudang-360.mp4')
            # All filenames come from numeric bounds. Run ffmpeg in the input directory.
            listing = "ffconcat version 1.0\n" + ''.join(
                f"file 'file:{name}'\nduration 2.000000\n" for name in names)
            cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-n', '-f', 'concat',
                   '-safe', '0', '-protocol_whitelist', 'pipe,file', '-i', 'pipe:0']
            if args.audio:
                cmd += ['-i', str(args.audio.resolve()), '-map', '0:v:0', '-map', '1:a:0']
                if (a, b) == (0, 118):
                    cmd += ['-c:a', 'copy']
                else:
                    cmd += ['-af', f'atrim=start={a}:end={b},asetpts=PTS-STARTPTS',
                            '-c:a', 'aac', '-ar', '48000', '-b:a', '320k']
            else:
                cmd += ['-map', '0:v:0', '-an']
            cmd += ['-map_metadata', '-1', '-metadata', 'comment='+NOTICE, '-c:v', 'copy',
                    '-video_track_timescale', '60000', '-movflags', '+faststart', str(dest.resolve())]
            subprocess.run(cmd, cwd=args.segments, input=listing.encode('ascii'), check=True)
            if sid == 'B' and args.spatial:
                marked = tmp / 'tagged.mp4'
                subprocess.run([sys.executable, args.spatial, '-i', '-2', '-s', 'none', dest, marked], check=True)
                marked.replace(dest)
            inspect(dest, sid, (b-a)*60, bool(args.audio), sid == 'B' and bool(args.spatial))
        for filename in ('Wudang-FPV.mp4', 'Wudang-360.mp4'):
            (tmp / filename).rename(args.out / filename)
    print('Verified two views:', (b-a)*60, 'frames per view')
    if not args.spatial:
        print('The panorama is untagged. Use a 2:1 equirectangular viewer or pass --spatial.')


if __name__ == '__main__':
    main()

