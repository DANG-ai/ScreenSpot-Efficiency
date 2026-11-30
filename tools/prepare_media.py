"""Create web demonstration clips and the opening video mosaic."""

import argparse
import concurrent.futures
import json
import math
import random
import re
import subprocess
from io import BytesIO
from pathlib import Path

import numpy as np
from fontTools.ttLib import TTFont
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
# The center of the montage preserves the hand-curated opening and its surrounding examples.
MOSAIC_CENTER = [
    [8, 1977, 8052, 4713, 1319, 8207, 7292, 5250],
    [8193, 4889, 3402, 4628, 5982, 5141, 2810, 5365],
    [327, 6739, 7340, 5730, 8996, 7588, 1761, 8267],
    [4769, 3823, 6641, 283, 8651, 4822, 8004, 5994],
    [7030, 4612, 5282, 5461, 4776, 3037, 8147, 1631],
    [3076, 7025, 6887, 4735, 8035, 4644, 8095, 1566],
    [4596, 8449, 1803, 5728, 5865, 6511, 2001, 8177],
    [1208, 9019, 5307, 1995, 7140, 4692, 3310, 8327],
]
PLATFORM = {'win': 'Windows', 'mac': 'macOS', 'ubuntu': 'Ubuntu',
            'ios': 'iOS', 'ipadOS': 'iPadOS', 'android': 'Android'}
LANGUAGE = {'zh': 'Chinese', 'en': 'English', 'ja': 'Japanese',
            'de': 'German', 'fr': 'French'}
WIDE_GRID = (36, 24)
NARROW_GRID = (24, 24)
OUTER_TILE_COUNTS = {
    WIDE_GRID: {'win': 502, 'mac': 144, 'ubuntu': 30, 'ios': 34, 'ipadOS': 47, 'android': 43},
    NARROW_GRID: {'win': 316, 'mac': 92, 'ubuntu': 24, 'ios': 22, 'ipadOS': 30, 'android': 28},
}


def windows(record):
    def times(value):
        tokens = re.findall(r'\d+(?:\.\d+)?', str(value))
        return [float(token) / 1000 for token in tokens]
    return list(zip(times(record['start_time']), times(record['end_time']), strict=True))


def read_record(dataset, sample):
    return json.loads((dataset / f'annotations/{sample:04}.json').read_text())


def frame(dataset, sample, second, output, width):
    subprocess.run([
        'ffmpeg', '-y', '-v', 'error', '-threads', '2', '-ss', f'{second:.3f}', '-i',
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


def mosaic_tiles(dataset, grid):
    center_ids = {sample for row in MOSAIC_CENTER for sample in row}
    records = {platform: [] for platform in PLATFORM}
    for path in sorted((dataset / 'annotations').glob('*.json')):
        sample = int(path.stem)
        if sample in center_ids or not (dataset / f'videos/{sample:04}.mp4').is_file():
            continue
        record = json.loads(path.read_text())
        records[record['platform']].append((sample, record))

    # SS-E IDs cluster by task source. Draw from evenly spaced intervals within each
    # platform, and show the smaller platforms at a useful visual frequency.
    rng = random.Random(9160)
    surrounding = []
    for platform, count in OUTER_TILE_COUNTS[grid].items():
        pool = records[platform]
        assert len(pool) >= count
        for index in range(count):
            low = index * len(pool) // count
            high = (index + 1) * len(pool) // count
            surrounding.append(pool[rng.randrange(low, high)])
    rng.shuffle(surrounding)
    columns, rows = grid
    center_width, center_height = len(MOSAIC_CENTER[0]), len(MOSAIC_CENTER)
    left, top = (columns - center_width) // 2, (rows - center_height) // 2
    outer = iter(surrounding)
    for row in range(rows):
        for column in range(columns):
            in_center = top <= row < top + center_height and left <= column < left + center_width
            if in_center:
                sample = MOSAIC_CENTER[row - top][column - left]
                record = read_record(dataset, sample)
            else:
                sample, record = next(outer)
            yield row, column, sample, record, in_center


WIDE_SIZE = (1920, 800)
NARROW_SIZE = (1200, 750)
MOSAIC_FPS = 24
PLAYBACK_SPEED = 2.0
# Begin near a visible change in the four clips that headline the mosaic.
CLOSE_UP_STARTS = {283: 0, 8651: .85, 5461: 2.85, 4776: 0}
ZOOM_START = 1.25
ZOOM_END = 6.1
MOSAIC_END = 8.1
TITLE_START = 8.6
TITLE_END = 11.6
LOOP_END = 12.1


def tile_layout(second, grid, size):
    columns, rows = grid
    width, height = size
    progress = min(1, max(0, (second - ZOOM_START) / (ZOOM_END - ZOOM_START)))
    eased = (1 - math.cos(math.pi * progress)) / 2
    zoom = (rows / 2) ** eased
    wide = grid == WIDE_GRID
    visible_columns = (3 if wide else 2) * zoom
    step_x, step_y = width / visible_columns, height / (2 * zoom)
    # Ease from the center of the three headline columns to the full grid center.
    offset = .25 * (1 + math.cos(math.pi * min(1, (zoom - 1) / 3))) if wide else 0
    x_origin = width / 2 - step_x * (columns / 2 + offset)
    y_origin = height / 2 - step_y * rows / 2
    layout = []
    for row in range(rows):
        top = round(y_origin + row * step_y)
        bottom = round(y_origin + (row + 1) * step_y) - 1
        if bottom <= 0 or top >= height:
            continue
        for col in range(columns):
            left = round(x_origin + col * step_x)
            right = round(x_origin + (col + 1) * step_x) - 1
            if right > 0 and left < width:
                layout.append(((row, col), (left, top), (right - left, bottom - top)))
    return layout


def decode_tile(dataset, staging, sample, record, size, first_frame):
    width, height = size
    valid_start = windows(record)[0][0]
    clip_duration = float(record['duration']) / 1000
    wanted_length = min(clip_duration, (TITLE_START - first_frame / MOSAIC_FPS) * PLAYBACK_SPEED + .25)
    start = max(0, min(valid_start - .25, clip_duration - wanted_length))
    start = CLOSE_UP_STARTS.get(sample, start)
    wanted_length = min(wanted_length, clip_duration - start)
    tile_path = staging / (
        f'{sample:04}-{width}-{height}-{start:.3f}-{wanted_length:.3f}'
        f'-{PLAYBACK_SPEED:g}x-{MOSAIC_FPS}fps-neutral.rgb'
    )
    frame_bytes = width * height * 3
    if not tile_path.exists() or tile_path.stat().st_size < frame_bytes:
        video_filter = (
            f'setpts=PTS/{PLAYBACK_SPEED},fps={MOSAIC_FPS},'
            f'scale={width}:{height}:force_original_aspect_ratio=decrease:force_divisible_by=2,'
            f'pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:0x0a0a0a,setsar=1'
        )
        subprocess.run([
            'ffmpeg', '-y', '-v', 'error', '-threads', '2', '-filter_threads', '1',
            '-ss', f'{start:.3f}', '-i', str(dataset / f'videos/{sample:04}.mp4'),
            '-t', f'{wanted_length / PLAYBACK_SPEED:.3f}', '-vf', video_filter,
            '-an', '-pix_fmt', 'rgb24', '-threads:v', '1', '-f', 'rawvideo', str(tile_path),
        ], check=True)
    frame_count, remainder = divmod(tile_path.stat().st_size, frame_bytes)
    if not frame_count or remainder:
        raise ValueError(f'Invalid decoded frames for SS-E sample {sample:04}')
    return np.memmap(tile_path, mode='r', dtype=np.uint8, shape=(frame_count, height, width, 3))


def prepare_tiles(dataset, staging, layouts, grid):
    cells = list(mosaic_tiles(dataset, grid))
    columns, rows = grid
    assert len(cells) == len({sample for _, _, sample, _, _ in cells}) == columns * rows

    first_seen = {}
    for frame_index, layout in enumerate(layouts):
        for position, _, _ in layout:
            first_seen.setdefault(position, frame_index)
    if len(first_seen) != len(cells):
        raise ValueError('Some samples never enter the field of view')

    opening_cells = {position: size for position, _, size in layouts[0]}
    with concurrent.futures.ThreadPoolExecutor(max_workers=7) as pool:
        jobs = {}
        for row, col, sample, record, central in cells:
            position = row, col
            size = (960, 600) if position in opening_cells else (320, 200) if central else (96, 60)
            activation = first_seen[position]
            jobs[position] = (activation, pool.submit(decode_tile, dataset, staging, sample, record, size, activation))
        return {position: (activation, job.result()) for position, (activation, job) in jobs.items()}


def render_mosaic(layout, clips, frame_index, size):
    output = Image.new('RGB', size, '#0A0A0A')
    for position, origin, size in layout:
        activation, frames = clips[position]
        source = frames[(frame_index - activation) % len(frames)]
        tile = Image.fromarray(source).resize(size, Image.Resampling.BILINEAR)
        output.paste(tile, origin)
    return output


def end_card(mosaic_image):
    width, height = mosaic_image.size
    field = Image.blend(Image.new('RGB', mosaic_image.size, '#FFFFFF'), mosaic_image, .14)
    draw = ImageDraw.Draw(field)
    font_source = TTFont(ASSETS / 'fonts/mona-sans.woff2')
    font_source.flavor = None
    font_data = BytesIO()
    font_source.save(font_data)
    font_bytes = font_data.getvalue()

    def sized_font(text, scale, weight, stretch):
        axes = {'wght': weight, 'wdth': stretch, 'opsz': 16}
        values = [axes.get(axis.axisTag, axis.defaultValue) for axis in font_source['fvar'].axes]
        font = ImageFont.truetype(BytesIO(font_bytes), 100)
        font.set_variation_by_axes(values)
        _, top, _, bottom = font.getbbox(text)
        font = ImageFont.truetype(BytesIO(font_bytes), round(100 * height * scale / (bottom - top)))
        font.set_variation_by_axes(values)
        return font

    left = round(width * .08)
    scale = 1.25
    title = 'ScreenSpot-Efficiency'
    subtitle = 'Time to Ground: Can GUI Grounding Match Human Efficiency?'
    title_font = sized_font(title, .09 * scale, 620, 100)
    subtitle_font = sized_font(subtitle, .03 * scale, 400, 100)
    institutions = (
        ('opendatalab', ''),
        ('sjtu', 'Shanghai Jiao Tong University'),
        ('tsinghua', 'Tsinghua University'),
    )
    logos = []
    for name, caption in institutions:
        with Image.open(ASSETS / f'logos/{name}.png') as original:
            logo = original.convert('RGBA')
        logos.append((logo.crop(logo.getchannel('A').getbbox()), caption))

    right = width - left
    minimum_gap = math.ceil(width * .03)
    maximum_height = round(height * .065 * scale)
    for logo_height in range(maximum_height, 0, -1):
        ratio = logo_height / maximum_height
        school_font = sized_font(institutions[1][1], .024 * scale * ratio, 520, 100)
        label_gap = round(width * .013 * scale * ratio)
        widths = [round(logo.width * logo_height / logo.height) for logo, _ in logos]
        captions = [math.ceil(max(school_font.getlength(caption), school_font.getbbox(caption)[2]))
                    if caption else 0 for _, caption in logos]
        group_gap = (right - left - sum(widths) - sum(captions) - 2 * label_gap) // 2
        if group_gap >= minimum_gap:
            break
    else:
        raise ValueError('The three institution groups do not fit inside the end card.')

    title_height = title_font.getbbox(title, anchor='lt')[3]
    subtitle_height = subtitle_font.getbbox(subtitle, anchor='lt')[3]
    title_gap = round(height * .026 * scale)
    divider_gap = round(height * .045 * scale)
    logo_gap = round(height * .036 * scale)
    group_height = title_height + title_gap + subtitle_height + divider_gap + 1 + logo_gap + logo_height
    y = (height - group_height) // 2
    draw.text((left, y), title, font=title_font, fill='#002060', anchor='lt')
    y += title_height + title_gap
    draw.text((left, y), subtitle, font=subtitle_font, fill='#395A75', anchor='lt')
    y += subtitle_height + divider_gap
    draw.line((left, y, right, y), fill='#111111', width=1)
    x, y = left, y + 1 + logo_gap
    for index, (logo, caption) in enumerate(logos):
        logo = logo.resize((widths[index], logo_height), Image.Resampling.LANCZOS)
        field.paste(logo, (x, y), logo)
        x += logo.width
        if caption:
            x += label_gap
            text_height = school_font.getbbox(caption, anchor='lt')[3]
            draw.text((x, y + (logo_height - text_height) // 2), caption,
                      font=school_font, fill='#111111', anchor='lt')
            x += captions[index]
        if index < len(logos) - 1:
            x += group_gap
    assert x <= right
    print(f'End-card credits: x={left}–{x}, height={logo_height}, group gap={group_gap} px.', flush=True)
    return field


def generate_animation(dataset, staging, grid, size, social_only=False, previews=None):
    active_frames = math.ceil(TITLE_START * MOSAIC_FPS)
    layouts = [tile_layout(index / MOSAIC_FPS, grid, size) for index in range(active_frames)]
    clips = prepare_tiles(dataset, staging, layouts, grid)
    overview = render_mosaic(layouts[-1], clips, len(layouts) - 1, size)
    wide = grid == WIDE_GRID
    if wide:
        share_mosaic = ImageOps.fit(overview, (1200, 630), method=Image.Resampling.LANCZOS)
        end_card(share_mosaic).save(ASSETS / 'social-preview.png', optimize=True)
    if social_only:
        return
    opening = render_mosaic(layouts[0], clips, 0, size)
    title = end_card(overview)
    stem = f'intro-motion-{PLAYBACK_SPEED:g}x' + ('' if wide else '-narrow')
    target = size if wide else NARROW_SIZE
    opening.resize(target, Image.Resampling.LANCZOS).save(MEDIA / f'{stem}-cover.webp', quality=86)
    title.resize(target, Image.Resampling.LANCZOS).save(MEDIA / f'{stem}-title.webp', quality=88)
    if previews and wide:
        for name, frame in [('close', opening), ('overview', overview), ('end', title)]:
            frame.save(previews / f'film_{name}.png')

    width, height = size
    maxrate = '5500k' if wide else '3300k'
    command = [
        'ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', f'{width}x{height}', '-r', str(MOSAIC_FPS), '-i', 'pipe:0',
        '-vf', f'scale={target[0]}:{target[1]}:flags=lanczos',
        '-c:v', 'libx264', '-threads', '4', '-preset', 'fast', '-crf', '19',
        '-maxrate', maxrate, '-bufsize', maxrate, '-pix_fmt', 'yuv420p',
        '-g', str(2 * MOSAIC_FPS), '-movflags', '+faststart', str(MEDIA / f'{stem}.mp4'),
    ]
    print(f'Compositing {len(clips)} video sources at {MOSAIC_FPS} fps.', flush=True)
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        title_bytes = title.tobytes()
        for index in range(round(LOOP_END * MOSAIC_FPS)):
            second = index / MOSAIC_FPS
            if index < active_frames:
                frame = render_mosaic(layouts[index], clips, index, size)
                if second >= MOSAIC_END:
                    fade = (second - MOSAIC_END) / (TITLE_START - MOSAIC_END)
                    frame = Image.blend(frame, title, fade)
                raw = frame.tobytes()
            elif second < TITLE_END:
                raw = title_bytes
            else:
                fade = (second - TITLE_END) / (LOOP_END - TITLE_END)
                raw = Image.blend(title, opening, fade).tobytes()
            encoder.stdin.write(raw)
        encoder.stdin.close()
        if encoder.wait():
            raise subprocess.CalledProcessError(encoder.returncode, command)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dataset', type=Path)
    parser.add_argument('staging', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--intro-only', action='store_true', help='Preserve the sample gallery')
    mode.add_argument('--social-only', action='store_true', help='Render only the sharing preview')
    parser.add_argument('--previews', type=Path, help='Save three original-resolution wide video frames')
    args = parser.parse_args()
    args.staging.mkdir(parents=True, exist_ok=True)
    MEDIA.mkdir(parents=True, exist_ok=True)
    if args.previews:
        args.previews.mkdir(parents=True, exist_ok=True)
    generate_animation(args.dataset, args.staging, WIDE_GRID, WIDE_SIZE,
                       social_only=args.social_only, previews=args.previews)
    if args.social_only:
        return
    generate_animation(args.dataset, args.staging, NARROW_GRID, (1920, 1200))
    if args.intro_only:
        return
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        demos = list(pool.map(lambda spec: generate_demo(args.dataset, spec), SHOWCASE))
    (PROJECT / 'docs/data/samples.json').write_text(json.dumps(demos, ensure_ascii=False, indent=2) + '\n')
    print(f'Generated {len(demos)} demos.')


if __name__ == '__main__':
    main()
