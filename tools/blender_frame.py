"""Blender CLI helper. Run after loading a public .blend in background mode."""
import argparse
from pathlib import Path
import sys
import bpy

if not bpy.app.background:
    raise RuntimeError('Use Blender in background mode')
parser = argparse.ArgumentParser()
parser.add_argument('--view', choices=('fpv', '360'), default='fpv')
parser.add_argument('--start', type=int, default=6461)
parser.add_argument('--end', type=int, help='Inclusive last frame')
parser.add_argument('--scale', type=int, default=25)
parser.add_argument('--samples', type=int, default=8)
parser.add_argument('--out', type=Path, default=Path('frames'))
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
last = args.end if args.end is not None else args.start
if not (1 <= args.start <= last <= 7080 and 1 <= args.scale <= 100 and args.samples >= 1):
    parser.error('Check frame range, scale and samples')
scene = bpy.context.scene
spherical = args.view == '360'
kind = 'PANO' if spherical else 'PERSP'
scene.camera, = [x for x in scene.objects if x.type == 'CAMERA' and x.data.type == kind]
scene.render.engine = 'CYCLES'
scene.render.resolution_x = 3840
scene.render.resolution_y = 1920 if spherical else 2160
scene.render.resolution_percentage = args.scale
scene.cycles.samples = args.samples
scene.render.use_sequencer = False
scene.render.image_settings.file_format = 'PNG'
scene.render.use_file_extension = True
folder = args.out.resolve() / args.view
folder.mkdir(parents=True, exist_ok=True)
for frame in range(args.start, last + 1):
    target = folder / f'{frame:04d}.png'
    if target.exists():
        raise FileExistsError(target)
    scene.frame_set(frame)
    scene.render.filepath = str(target)
    if 'FINISHED' not in bpy.ops.render.render(write_still=True) or not target.is_file():
        raise RuntimeError(f'Render failed at frame {frame}')

