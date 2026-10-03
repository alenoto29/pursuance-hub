"""Sequential local transcription/rendering with content-addressed artifacts."""
import json
from pathlib import Path
import shutil
import subprocess
import textwrap

from core import ROOT, STATE, check_pause, digest, file_hash, read_json, run_dir, space, transcript, write_json, require_models_unloaded


def executable(name):
    # Homebrew's lean ffmpeg lacks libass; prefer ffmpeg-full when installed.
    full = Path('/opt/homebrew/opt/ffmpeg-full/bin') / name
    return str(full) if name in ('ffmpeg', 'ffprobe') and full.exists() else name


def command(args, timeout=1800, cwd=None):
    args = [executable(args[0]), *args[1:]]
    result = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    if result.returncode:
        raise ValueError('Media command failed: ' + result.stderr[-2000:])
    return result.stdout


def probe(path):
    return json.loads(command(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(path)], 30))


def transcribe(video, provenance, c):
    require_models_unloaded()
    if provenance.get('authorized') is not True:
        raise ValueError('Video authorization required')
    video = Path(video).resolve(strict=True)
    model = Path(c['whisper_model'])
    model = model if model.is_absolute() else ROOT / model
    model = model.resolve(strict=True)
    media = probe(video)
    if not any(s['codec_type'] == 'audio' for s in media['streams']):
        raise ValueError('Source video has no audio')
    key = digest({'video': file_hash(video), 'model': file_hash(model), 'language': c['campaign']['language'], 'adapter': 1})
    directory = STATE / 'transcripts' / key
    directory.mkdir(parents=True, exist_ok=True)
    cache = directory / 'transcript.json'
    if cache.exists():
        # Authorization/provenance is input, never inherited silently from cache.
        data = read_json(cache)
        data['source'] = dict(provenance, content_hash=file_hash(video))
        return transcript(data)
    check_pause()
    space(c)
    wav = directory / 'audio.wav'
    command(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(video), '-vn', '-ar', '16000', '-ac', '1', '-c:a', 'pcm_s16le', str(wav)])
    try:
        command(['whisper-cli', '-m', str(model), '-f', str(wav), '-l', c['campaign']['language'], '-oj', '-of', str(directory / 'whisper')])
        raw = read_json(directory / 'whisper.json')
        segments = [{'id': f's{i:04}', 'start': s['offsets']['from'] / 1000, 'end': s['offsets']['to'] / 1000,
                     'text': s['text'].strip()} for i, s in enumerate(raw['transcription']) if s['text'].strip() and s['offsets']['to'] > s['offsets']['from']]
        data = transcript({'source': dict(provenance, content_hash=file_hash(video)), 'segments': segments})
        write_json(cache, data)
        return data
    finally:
        wav.unlink(missing_ok=True)


def timestamp(seconds):
    ms = round(seconds * 1000)
    return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'


def subtitles(segments, clip):
    lines = []
    for s in segments:
        if s['id'] in clip['segment_ids']:
            text = s['text'].replace('\n', ' ').replace('\r', ' ').replace('-->', '→')
            # Plain SRT only; prevent libass interpreting injected styling.
            text = text.replace('<', '‹').replace('>', '›').replace('{', '(').replace('}', ')').replace('\\', '/')
            words = text.split()
            groups = [' '.join(words[i:i+3]) for i in range(0, len(words), 3)]
            for i, group in enumerate(groups):
                start = s['start'] - clip['start'] + (s['end'] - s['start']) * i / len(groups)
                end = s['start'] - clip['start'] + (s['end'] - s['start']) * (i+1) / len(groups)
                lines.append(f'{len(lines)+1}\n{timestamp(start)} --> {timestamp(end)}\n' + '\n'.join(textwrap.wrap(group, 34)) + '\n')
    return '\n'.join(lines)


def styled_subtitles(segments, clip, settings):
    w, h = settings['width'], settings['height']
    y = h // 2 - round(w * .04) if settings['layout'] == 'split' else h - round(h * .14)
    size = round(w * .052)
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 0

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Default,Arial,{size},&H00FFFFFF,&H0000E8FF,&H00101010,&H80000000,-1,0,0,0,100,100,0,0,1,3,1,2,40,40,40,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    def ass_time(value):
        centis = round(value * 100)
        return f'{centis//360000}:{centis//6000%60:02}:{centis//100%60:02}.{centis%100:02}'
    events = []
    for block in subtitles(segments, clip).strip().split('\n\n'):
        rows = block.splitlines()
        if len(rows) < 3:
            continue
        def seconds(value):
            hh, mm, ss = value.replace(',', '.').split(':')
            return int(hh)*3600+int(mm)*60+float(ss)
        start, end = [seconds(t) for t in rows[1].split(' --> ')]
        words = ' '.join(rows[2:]).split()
        text = ' '.join(words[:-1])
        if text: text += ' '
        text += r'{\c&H0000E8FF&}' + words[-1] + r'{\c&H00FFFFFF&}'
        position = r'{\an2\pos(' + f'{w//2},{y}' + r')\fad(60,60)}'
        events.append(f'Dialogue: 0,{ass_time(start)},{ass_time(end)},Default,,0,0,0,,{position}{text}')
    return header + '\n'.join(events) + '\n'


def validate_render(settings):
    for name in ('width', 'height'):
        if type(settings.get(name)) is not int or not 320 <= settings[name] <= 1920 or settings[name] % 2:
            raise ValueError('Render dimensions must be even integers from 320 to 1920')
    if type(settings.get('fps')) is not int or not 1 <= settings['fps'] <= 60:
        raise ValueError('Invalid render FPS')
    if settings.get('layout') not in ('single', 'split'):
        raise ValueError('Unknown render layout')


def render(run_id, video, c):
    require_models_unloaded()
    directory = run_dir(run_id)
    selection = read_json(directory / 'selection.json')
    data = read_json(directory / 'transcript.json')
    video = Path(video).resolve(strict=True)
    source_hash = file_hash(video)
    if data['source'].get('content_hash') != source_hash:
        raise ValueError('Video hash does not match transcript provenance; bind it using ingest or attach-video first')
    source_probe = probe(video)
    if not any(s['codec_type'] == 'audio' for s in source_probe['streams']):
        raise ValueError('Video requires audio')
    settings = c['render']
    validate_render(settings)
    second = None
    if settings['layout'] == 'split':
        if settings.get('second_authorized') is not True or not settings.get('second_video'):
            raise ValueError('Split layout needs an explicitly authorized second video')
        second = Path(settings['second_video']).resolve(strict=True)
    # A pending or failed new render must not leave old approvals exportable.
    write_json(directory / 'renders.json', [])
    outputs = []
    for clip in selection['clips']:
        check_pause()
        space(c)
        if clip['end'] > float(source_probe['format']['duration']) + .1:
            raise ValueError('Clip exceeds source video duration')
        fingerprint = digest({'clip': clip, 'video': source_hash, 'render': settings,
                              'second_hash': file_hash(second) if second else None, 'subtitle_version': 3, 'layout_version': 2})
        target = directory / clip['id'] / fingerprint
        target.mkdir(parents=True, exist_ok=True)
        artifact = target / 'artifact.json'
        if artifact.exists() and (target / 'preview.mp4').exists():
            saved = read_json(artifact)
            if saved['video_hash'] == file_hash(target / 'preview.mp4'):
                outputs.append(saved)
                continue
        (target / 'captions.srt').write_text(subtitles(data['segments'], clip))
        (target / 'captions.ass').write_text(styled_subtitles(data['segments'], clip, settings))
        w, h = settings['width'], settings['height']
        duration = clip['end'] - clip['start']
        args = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', str(clip['start']), '-t', str(duration), '-i', str(video)]
        caption = 'subtitles=captions.ass'
        crop = lambda height: f'scale={w}:{height}:force_original_aspect_ratio=increase,crop={w}:{height},setsar=1'
        if second:
            half = (h // 2) // 2 * 2
            def panel(index, height, name):
                return (f'[{index}:v]split=2[{name}s][{name}b];'
                        f'[{name}b]{crop(height)},gblur=sigma=20[{name}bg];'
                        f'[{name}s]scale={w}:{height}:force_original_aspect_ratio=decrease,setsar=1[{name}fg];'
                        f'[{name}bg][{name}fg]overlay=(W-w)/2:(H-h)/2:shortest=1[{name}]')
            filters = panel(0, half, 'top') + ';' + panel(1, h-half, 'bottom')
            filters += f';[top][bottom]vstack=inputs=2,{caption}[v]'
            args += ['-stream_loop', '-1', '-i', str(second), '-filter_complex', filters, '-map', '[v]', '-map', '0:a:0']
        else:
            args += ['-vf', crop(h) + ',' + caption, '-map', '0:v:0', '-map', '0:a:0']
        args += ['-t', str(duration), '-r', str(settings['fps']), '-c:v', 'libx264', '-threads', '2', '-preset', 'veryfast',
                 '-crf', '23', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-movflags', '+faststart', 'preview.part.mp4']
        command(args, cwd=target)
        info = probe(target / 'preview.part.mp4')
        stream = next(s for s in info['streams'] if s['codec_type'] == 'video')
        if stream['width'] != w or stream['height'] != h or abs(float(info['format']['duration']) - duration) > .5:
            raise ValueError('Rendered media failed dimensions/duration checks')
        if not any(s['codec_type'] == 'audio' for s in info['streams']):
            raise ValueError('Rendered media missing audio')
        (target / 'preview.part.mp4').replace(target / 'preview.mp4')
        saved = {'clip_id': clip['id'], 'fingerprint': fingerprint, 'video_hash': file_hash(target / 'preview.mp4'),
                 'relative_path': str((target / 'preview.mp4').relative_to(directory)), 'settings': settings,
                 'duration': duration, 'checks': {'dimensions': True, 'duration': True, 'audio_stream': True},
                 'warning': 'Segment captions may be coarse. Human check required for legibility, audio and contextual fidelity.'}
        write_json(artifact, saved)
        outputs.append(saved)
    write_json(directory / 'renders.json', outputs)
    return outputs


def current_artifact(run_id, clip_id):
    directory = run_dir(run_id)
    outputs = read_json(directory / 'renders.json') if (directory / 'renders.json').exists() else []
    item = next((x for x in outputs if x['clip_id'] == clip_id), None)
    if item is None:
        raise ValueError('Render required before review')
    path = (directory / item['relative_path']).resolve(strict=True)
    if not path.is_relative_to(directory.resolve()) or path.suffix != '.mp4':
        raise ValueError('Invalid media path')
    if file_hash(path) != item['video_hash']:
        raise ValueError('Artifact changed; render again before approval/export')
    return item, path
