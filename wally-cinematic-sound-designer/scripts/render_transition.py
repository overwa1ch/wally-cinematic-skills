#!/usr/bin/env python3
"""Render effects for a music handoff or for a beat in an existing cue."""
import argparse
from decimal import Decimal, InvalidOperation
import json
import math
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

SAMPLE_RATE = 48_000
ANCHOR_IN_ASSET = 120_000
ASSET_DURATION = 240_000
DEFAULT_GAP = 24_000
DECLICK = 240
ASSETS = Path(__file__).resolve().parents[1] / 'assets' / 'music-transition'
LAYERS = {
    'riser': '01_Riser.flac',
    'hit': '02_Gate_Hit.flac',
    'tail': '03_Short_Tail.flac',
    'wind': '04_Windy_Swish.flac',
    'chimes': '05_Wind_Chimes.flac',
}
STEREO = f'aresample={SAMPLE_RATE},aformat=sample_fmts=fltp:channel_layouts=stereo'


def samples(text):
    try:
        value = Decimal(text)
        if value.is_finite() and value >= 0:
            return round(value * SAMPLE_RATE)
    except (InvalidOperation, OverflowError):
        pass
    raise argparse.ArgumentTypeError('use a finite, non-negative time in seconds')


def finite_db(text):
    try:
        value = float(text)
    except ValueError:
        pass
    else:
        if math.isfinite(value):
            return value
    raise argparse.ArgumentTypeError('gain must be a finite dB value')


def local_audio(text):
    path = Path(text).expanduser().resolve()
    if not path.is_file():
        raise argparse.ArgumentTypeError(f'audio file does not exist: {path}')
    return path


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    timing = parser.add_mutually_exclusive_group(required=True)
    timing.add_argument('--cut', type=samples, help='old music stops here, in output seconds')
    timing.add_argument('--beat', type=samples, help='align effects to a beat in the existing music, in output seconds')
    parser.add_argument('--entry', type=samples, help='new music starts here when using --cut, default is cut + 0.5 s')
    parser.add_argument('--duration', type=samples, required=True, help='output length in seconds')
    parser.add_argument('--output-dir', type=Path, required=True, help='new directory for results')
    parser.add_argument('--omit', action='append', choices=LAYERS, default=[], help='omit a sound layer, repeat as needed')
    parser.add_argument('--fx-gain-db', type=finite_db, default=0.0, help='gain for transition effects in dB, default 0')
    parser.add_argument('--music-a', type=local_audio, help='optional outgoing music file')
    parser.add_argument('--music-b', type=local_audio, help='optional incoming music file')
    parser.add_argument('--music-a-start', type=samples, default=None, help='source A seconds at output zero, default 0')
    parser.add_argument('--music-b-start', type=samples, default=None, help='source B seconds at output entry, default 0')
    parser.add_argument('--music-a-gain-db', type=finite_db, default=None, help='gain for outgoing music in dB, default 0')
    parser.add_argument('--music-b-gain-db', type=finite_db, default=None, help='gain for incoming music in dB, default 0')
    parser.add_argument('--compare', action='store_true', help='also render the same two music edits without effects')
    args = parser.parse_args()
    has_music_opts = any(
        value is not None
        for value in (args.music_a_start, args.music_b_start, args.music_a_gain_db, args.music_b_gain_db)
    )
    if args.beat is not None:
        if not 0 < args.beat < args.duration:
            parser.error('require 0 < beat < duration')
        if (
            args.entry is not None
            or args.music_a is not None
            or args.music_b is not None
            or has_music_opts
            or args.compare
        ):
            parser.error('--beat renders effects for an existing music track; use --cut for two-track controls')
        args.anchor = args.beat
    else:
        if args.entry is None:
            args.entry = args.cut + DEFAULT_GAP
        if not 0 < args.cut <= args.entry < args.duration:
            parser.error('require 0 < cut <= entry < duration')
        if (args.music_a is None) != (args.music_b is None):
            parser.error('provide both music files for a music mix')
        if args.music_a is None and has_music_opts:
            parser.error('music start and gain options require both music files')
        if args.compare and args.music_a is None:
            parser.error('--compare requires both music files')
        args.anchor = args.cut
    args.layers = [name for name in LAYERS if name not in args.omit]
    if not args.layers:
        parser.error('choose at least one sound layer')
    args.music_a_start = 0 if args.music_a_start is None else args.music_a_start
    args.music_b_start = 0 if args.music_b_start is None else args.music_b_start
    args.music_a_gain_db = 0.0 if args.music_a_gain_db is None else args.music_a_gain_db
    args.music_b_gain_db = 0.0 if args.music_b_gain_db is None else args.music_b_gain_db
    raw_output_dir = args.output_dir.expanduser()
    if raw_output_dir.exists() or raw_output_dir.is_symlink():
        parser.error(f'output directory already exists: {raw_output_dir}')
    try:
        args.output_dir = raw_output_dir.resolve()
    except (OSError, RuntimeError) as error:
        parser.error(f'invalid output directory: {raw_output_dir} ({error})')
    if args.output_dir.exists() or args.output_dir.is_symlink():
        parser.error(f'output directory already exists: {args.output_dir}')
    return args


def ffmpeg(inputs, graph, destination):
    command = ['ffmpeg', '-hide_banner', '-nostdin', '-loglevel', 'error']
    for source in inputs:
        command.extend(['-i', str(source)])
    command.extend(['-filter_complex', graph, '-map', '[out]', '-c:a', 'pcm_f32le', str(destination)])
    subprocess.run(command, check=True)


def route_mix(labels):
    if len(labels) == 1:
        return f'{labels[0]}anull'
    return ''.join(labels) + f'amix=inputs={len(labels)}:duration=longest:normalize=0'


def fade_out(length):
    fade = min(DECLICK, length)
    return f'afade=t=out:ss={length - fade}:ns={fade}'


def resolve_layers(args):
    layers = getattr(args, 'layers', None)
    if layers is None:
        layers = [name for name in LAYERS if name not in args.omit]
    if not layers:
        raise ValueError('choose at least one sound layer')
    return layers


def render_fx(args, destination):
    included = resolve_layers(args)
    shift = args.anchor - ANCHOR_IN_ASSET
    early = max(0, -shift)
    late = max(0, shift)
    filters, labels = [], []
    for index in range(len(included)):
        channel = f'[{index}:a:0]{STEREO},atrim=start_sample={early},asetpts=N/SR/TB'
        if early:
            channel += f',afade=t=in:ns={min(DECLICK, args.anchor)}'
        if late:
            channel += f',adelay={late}S:all=1'
        label = f'[layer{index}]'
        filters.append(channel + label)
        labels.append(label)
    filters.append(
        route_mix(labels) + f',volume={args.fx_gain_db}dB,apad=whole_len={args.duration},'
        f'atrim=end_sample={args.duration},{fade_out(args.duration)}[out]'
    )
    ffmpeg([ASSETS / LAYERS[name] for name in included], ';'.join(filters), destination)
    return included, shift


def trim_music(source, source_start, length, gain, outgoing, destination):
    window = f'atrim=start_sample={source_start}:end_sample={source_start + length}'
    fade = fade_out(length) if outgoing else f'afade=t=in:ns={min(length, DECLICK)}'
    ffmpeg([source], f'[0:a:0]{STEREO},{window},asetpts=N/SR/TB,{fade},volume={gain}dB[out]', destination)
    measured = wav_length(destination)
    if measured != length:
        raise ValueError(f'music source is too short: {source.name} (needed {length} samples, got {measured})')


def wav_length(path):
    file_size = path.stat().st_size
    with path.open('rb') as handle:
        header = handle.read(12)
        if len(header) < 12:
            raise ValueError(f'invalid WAV header: {path.name}')
        riff_id, _, wave_id = struct.unpack('<4sI4s', header)
        if riff_id not in (b'RIFF', b'RF64') or wave_id != b'WAVE':
            raise ValueError(f'invalid WAV container: {path.name}')
        block_align = None
        data_size = None
        ds64_data_size = None
        while True:
            chunk_header = handle.read(8)
            if len(chunk_header) < 8:
                break
            chunk_id, chunk_size = struct.unpack('<4sI', chunk_header)
            chunk_start = handle.tell()
            if chunk_id == b'ds64' and riff_id == b'RF64' and chunk_size >= 24:
                payload = handle.read(24)
                if len(payload) < 24:
                    raise ValueError(f'truncated WAV ds64 chunk: {path.name}')
                _, ds64_data_size, _ = struct.unpack('<QQQ', payload)
            elif chunk_id == b'fmt ' and chunk_size >= 16:
                payload = handle.read(16)
                if len(payload) < 16:
                    raise ValueError(f'truncated WAV fmt chunk: {path.name}')
                _, _, _, _, block_align, _ = struct.unpack('<HHIIHH', payload)
            elif chunk_id == b'data':
                if riff_id == b'RF64' and chunk_size == 0xFFFFFFFF:
                    if ds64_data_size is None:
                        raise ValueError(f'missing RF64 ds64 chunk: {path.name}')
                    data_size = ds64_data_size
                else:
                    data_size = chunk_size
                if chunk_start + data_size > file_size:
                    raise ValueError(f'truncated WAV data: {path.name}')
                if block_align is not None:
                    break
            skip = data_size if chunk_id == b'data' else chunk_size
            next_pos = chunk_start + skip + (skip & 1)
            if next_pos > file_size:
                break
            handle.seek(next_pos)
    if not block_align or data_size is None or data_size % block_align != 0:
        raise ValueError(f'could not determine WAV length: {path.name}')
    return data_size // block_align


def render_music(a, b, entry, fx, destination):
    inputs = [a, b]
    filters = ['[0:a:0]anull[a]', f'[1:a:0]adelay={entry}S:all=1[b]']
    labels = ['[a]', '[b]']
    if fx is not None:
        inputs.append(fx)
        labels.append('[2:a:0]')
    filters.append(route_mix(labels) + '[out]')
    ffmpeg(inputs, ';'.join(filters), destination)


def sample_peak(path):
    analysis = subprocess.run([
        'ffmpeg', '-hide_banner', '-nostdin', '-nostats', '-i', str(path),
        '-af', 'astats=measure_perchannel=none:measure_overall=Peak_level', '-f', 'null', '-',
    ], capture_output=True, text=True, check=True).stderr
    match = re.search(r'Peak level dB:\s+([-+]?(?:inf|nan|\d+(?:\.\d+)?))', analysis, re.IGNORECASE)
    if not match:
        raise ValueError(f'could not determine sample peak: {path.name}')
    token = match.group(1).lower()
    if token == '-inf':
        return None
    value = float(token)
    if not math.isfinite(value):
        raise ValueError(f'non-finite sample peak ({token} dBFS) in {path.name}; reduce gain')
    return value


def publish(files, directory):
    directory.mkdir()
    moved = []
    try:
        for path in files:
            target = directory / path.name
            path.rename(target)
            moved.append(target)
    except OSError:
        for path in moved:
            path.unlink()
        if not any(directory.iterdir()):
            directory.rmdir()
        raise


def render(args):
    if not shutil.which('ffmpeg'):
        raise ValueError('ffmpeg is required on PATH')
    for name in resolve_layers(args):
        asset = ASSETS / LAYERS[name]
        if not asset.is_file():
            raise ValueError(f'missing sound asset: {asset}')
    args.output_dir.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='.music-transition-', dir=args.output_dir.parent) as temporary_path:
        stage = Path(temporary_path)
        fx = stage / 'transition-fx.wav'
        layers, shift = render_fx(args, fx)
        results = [fx]
        if args.music_a is not None:
            a, b = stage / 'outgoing.wav', stage / 'incoming.wav'
            trim_music(args.music_a, args.music_a_start, args.cut, args.music_a_gain_db, True, a)
            trim_music(args.music_b, args.music_b_start, args.duration - args.entry, args.music_b_gain_db, False, b)
            music_mix = stage / 'music-with-transition.wav'
            render_music(a, b, args.entry, fx, music_mix)
            results.append(music_mix)
            if args.compare:
                compare = stage / 'music-direct.wav'
                render_music(a, b, args.entry, None, compare)
                results.append(compare)

        report = {
            'sample_rate': SAMPLE_RATE,
            'duration_samples': args.duration,
            'preset_window_pre_roll_cropped_sec': max(0, -shift) / SAMPLE_RATE,
            'preset_window_tail_cropped_sec': max(0, shift + ASSET_DURATION - args.duration) / SAMPLE_RATE,
            'layers': layers,
            'fx_gain_db': args.fx_gain_db,
            'sample_peak_dbfs': {},
        }
        if args.beat is not None:
            report['beat_anchor_sec'] = args.beat / SAMPLE_RATE
        else:
            report['old_music_stop_sec'] = args.cut / SAMPLE_RATE
            report['new_music_entry_sec'] = args.entry / SAMPLE_RATE
        if args.music_a is not None:
            report['music_inputs'] = {
                'a': {'file': args.music_a.name, 'source_start_sec': args.music_a_start / SAMPLE_RATE,
                      'gain_db': args.music_a_gain_db},
                'b': {'file': args.music_b.name, 'source_start_sec': args.music_b_start / SAMPLE_RATE,
                      'gain_db': args.music_b_gain_db},
            }
        for path in results:
            if wav_length(path) != args.duration:
                raise ValueError(f'unexpected output length: {path.name}')
            report['sample_peak_dbfs'][path.name] = sample_peak(path)
        manifest = stage / 'transition.json'
        manifest.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
        publish([*results, manifest], args.output_dir)
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    try:
        render(parse_args())
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(f'music-transition: {error}', file=sys.stderr)
        sys.exit(1)
