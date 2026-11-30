"""Create web demonstration clips, source-derived stills, and the opening WebP."""

import argparse
import concurrent.futures
import json
import math
import re
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

PROJECT = Path(__file__).resolve().parents[1]
ASSETS = PROJECT / 'docs/assets'
MEDIA = ASSETS / 'media'
# Curated across all seven categories, with different platforms and target types.
SHOWCASE = [
    (283, 'E1', 'Catch a carousel banner'),
    (1566, 'B2', 'Trace a contour in Photoshop'),
    (5461, 'F6', 'Admit a participant'),
    (4776, 'G1', 'React to a moving target'),
    (1995, 'A1', 'Reset a control in VLC'),
    (8035, 'A3', 'Find the slide by its chart'),
    (3037, 'B1', 'Locate crop corners in Blender'),
    (6641, 'B3', 'Locate a drag source and destination'),
    (5282, 'C1', 'Close tabs in order'),
    (6887, 'D3', 'Spot inconsistent formatting'),
    (7140, 'D1', 'Find the flagged field'),
    (4822, 'E6', 'Catch an expiring undo'),
    (5730, 'E3', 'Skip when the control appears'),
    (4596, 'E7', 'Pause on the requested lyric'),
    (8207, 'F9', 'Find a seat before it is taken'),
    (4735, 'G1', 'Locate six moving targets'),
]
# Show platform, application, language and task variety without repeating a screen family in adjacent tiles.
MOSAIC_ROWS = [
    [8, 1977, 8052, 4713, 1319, 8207, 7292, 5250],
    [8193, 4889, 3402, 4628, 5982, 5141, 2810, 5365],
    [327, 6739, 7340, 5730, 8996, 7588, 1761, 8267],
    [4769, 3823, 6641, 283, 1566, 4822, 8004, 5994],
    [7030, 4612, 5282, 5461, 4776, 3037, 8147, 1631],
    [3076, 7025, 6887, 4735, 8035, 4644, 8095, 8651],
    [4596, 8449, 1803, 5728, 5865, 6511, 2001, 8177],
    [1208, 9019, 5307, 1995, 7140, 4692, 3310, 8327],
]
PLATFORM = {'win': 'Windows', 'mac': 'macOS', 'ubuntu': 'Ubuntu',
            'ios': 'iOS', 'ipadOS': 'iPadOS', 'android': 'Android'}
LANGUAGE = {'zh': 'Chinese', 'en': 'English', 'ja': 'Japanese',
            'de': 'German', 'fr': 'French'}


def windows(record):
    def times(value):
        tokens = re.findall(r'\d+(?:\.\d+)?', str(value))
        return [float(token) / 1000 for token in tokens]
    return list(zip(times(record['start_time']), times(record['end_time']), strict=True))


def read_record(dataset, sample):
    return json.loads((dataset / f'annotations/{sample:04}.json').read_text())


def frame(dataset, sample, second, output, width):
    subprocess.run([
        'ffmpeg', '-y', '-v', 'error', '-ss', f'{second:.3f}', '-i',
        str(dataset / f'videos/{sample:04}.mp4'), '-frames:v', '1',
        '-vf', f'scale={width}:-2', '-c:v', 'mjpeg', '-q:v', '3', str(output),
    ], check=True)
    if not output.is_file():
        raise ValueError(f'No frame for {sample:04} at {second:.3f} seconds')


def generate_demo(dataset, spec):
    sample, code, title = spec
    source = read_record(dataset, sample)
    spans = windows(source)
    seconds = float(source['duration']) / 1000
    near_target = min(seconds - .1, spans[0][0] + (spans[0][1] - spans[0][0]) / 2)
    poster_path = MEDIA / f'{sample:04}.jpg'
    frame(dataset, sample, near_target, poster_path, 940)
    subprocess.run([
        'ffmpeg', '-y', '-v', 'error', '-i', str(dataset / f'videos/{sample:04}.mp4'),
        '-an', '-vf', "scale='min(1100,iw)':-2", '-threads', '2',
        '-c:v', 'libx264', '-crf', '23', '-preset', 'fast', '-pix_fmt', 'yuv420p',
        '-movflags', '+faststart', str(MEDIA / f'{sample:04}.mp4'),
    ], check=True)
    return {
        'id': f'{sample:04}', 'scenario': code, 'title': title, 'instruction': source['instruction'],
        'platform': PLATFORM[source['platform']], 'language': LANGUAGE[source['language']],
        'duration': seconds, 'expert': float(source['human_mean']) / 1000,
        'windows': spans, 'geometry': {'bbox': 'Target regions', 'points': 'Target points',
                                      'sliding': 'Moving target'}[source['grounding_type']],
    }


def mosaic(dataset, staging):
    tile_size = 398, 248
    step_x, step_y = 400, 250
    output = Image.new('RGB', (step_x * 8, step_y * 8), '#132a38')
    with concurrent.futures.ThreadPoolExecutor(max_workers=7) as pool:
        work = []
        for row, samples in enumerate(MOSAIC_ROWS):
            for column, sample in enumerate(samples):
                record = read_record(dataset, sample)
                start, stop = windows(record)[0]
                use_second = min(float(record['duration']) / 1000 - .12, (start + stop) / 2)
                path = staging / f'{sample:04}.jpg'
                work.append((row, column, path, pool.submit(frame, dataset, sample, use_second, path, 760)))
        for row, column, path, job in work:
            job.result()
            tile = Image.open(path).convert('RGB')
            if tile.width / tile.height < .9:
                backdrop = ImageOps.fit(tile, tile_size).point(lambda value: int(value * .54))
                tile.thumbnail(tile_size, Image.Resampling.LANCZOS)
                backdrop.paste(tile, ((tile_size[0] - tile.width) // 2, 0))
                tile = backdrop
            else:
                tile = ImageOps.fit(tile, tile_size, centering=(.5, .46))
            output.paste(tile, (column * step_x + 1, row * step_y + 1))
    return output


def end_card(mosaic_image, font_dir):
    width, height = 960, 600
    field = mosaic_image.resize((width, height), Image.Resampling.LANCZOS)
    field = Image.blend(field, Image.new('RGB', (width, height), '#ecf2f2'), .90)
    draw = ImageDraw.Draw(field)
    display = ImageFont.truetype(str(font_dir / 'Georgia.ttf'), 62)
    label = ImageFont.truetype(str(font_dir / 'Arial.ttf'), 22)
    small = ImageFont.truetype(str(font_dir / 'Arial Bold.ttf'), 18)
    ink = '#14263b'
    draw.rounded_rectangle((36, 36, width - 36, height - 36), 18, outline='#b9cbca', width=1)
    draw.line((83, 132, width - 83, 132), fill='#99b4ad', width=2)
    draw.text((83, 100), 'TIME TO GROUND', font=small, fill='#125b52')
    draw.text((83, 193), 'ScreenSpot-Efficiency', font=display, fill=ink)
    draw.text((85, 289), 'Human-referenced evaluation of GUI grounding', font=label, fill='#42576a')
    draw.line((83, 382, width - 83, 382), fill='#99b4ad', width=1)
    logos = [
        ('opendatalab', (83, 417), (196, 45), None),
        ('sjtu', (338, 416), (56, 56), ('Shanghai Jiao Tong', 'University')),
        ('tsinghua', (646, 416), (56, 56), ('Tsinghua', 'University')),
    ]
    for name, xy, size, lines in logos:
        logo = Image.open(ASSETS / f'logos/{name}.png').convert('RGBA')
        logo = logo.crop(logo.getbbox())
        logo.thumbnail(size, Image.Resampling.LANCZOS)
        field.paste(logo, xy, logo)
        if lines:
            draw.multiline_text((xy[0] + 67, xy[1] + 4), '\n'.join(lines), font=small, fill=ink, spacing=4)
    return field


def generate_animation(mosaic_image, font_dir):
    width, height = 960, 600
    final = end_card(mosaic_image, font_dir)
    final.save(MEDIA / 'intro-poster.webp', 'WEBP', quality=88)
    sequence, durations = [], []
    for index in range(57):
        progress = index / 56
        eased = (1 - math.cos(math.pi * progress)) / 2
        frame_width = 800 * 4 ** eased
        frame_height = 500 * 4 ** eased
        bounds = (1600 - frame_width / 2, 1000 - frame_height / 2,
                  1600 + frame_width / 2, 1000 + frame_height / 2)
        sequence.append(mosaic_image.resize((width, height), Image.Resampling.LANCZOS, box=bounds))
        durations.append(850 if index == 0 else 1050 if index == 56 else 64)
    last = sequence[-1]
    for step in range(1, 11):
        sequence.append(Image.blend(last, final, step / 10))
        durations.append(70 if step < 10 else 2800)
    sequence[0].save(MEDIA / 'intro.webp', 'WEBP', save_all=True, append_images=sequence[1:],
                     duration=durations, loop=1, quality=72, method=5, allow_mixed=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dataset', type=Path)
    parser.add_argument('staging', type=Path)
    parser.add_argument('--font-dir', type=Path, default=Path('/System/Library/Fonts/Supplemental'))
    args = parser.parse_args()
    args.staging.mkdir(parents=True, exist_ok=True)
    MEDIA.mkdir(parents=True, exist_ok=True)
    source = mosaic(args.dataset, args.staging)
    generate_animation(source, args.font_dir)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        demos = list(pool.map(lambda spec: generate_demo(args.dataset, spec), SHOWCASE))
    (PROJECT / 'docs/data/samples.json').write_text(json.dumps(demos, ensure_ascii=False, indent=2) + '\n')
    print(f'Generated {len(demos)} demos and {sum(map(len, MOSAIC_ROWS))} opening tiles.')


if __name__ == '__main__':
    main()
