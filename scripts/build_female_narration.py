"""Create a SINGLE, clear female-neural-voice MP4 from the silent TradePool tour.

Local/demo voice tool: connects to the Microsoft online voice service through
community edge-tts. For licensed public commercial narration, use a voice
provider whose usage rights and availability have been confirmed.

Requirements: `py -3.12 -m pip install edge-tts`, and `ffmpeg` + `ffprobe` on PATH.
This NEVER mixes audio from the old video; the output is sourced from the
video-only visual tour, with one narration stem scheduled per scene.
"""
import argparse
import asyncio
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCENES = ROOT / 'docs' / 'voiceover-chapters.json'
SILENT_VIDEO = ROOT / 'frontend/public/videos/tradepool-network-visual-tour.mp4'
PUBLISHED_VIDEO = ROOT / 'frontend/public/videos/tradepool-complete-walkthrough.mp4'


def run(*arguments):
    return subprocess.run(list(map(str, arguments)), check=True, text=True, capture_output=True)


def media_duration(path):
    return float(run('ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                     '-of', 'default=nw=1:nk=1', path).stdout.strip())


def audio_streams(path):
    result=run('ffprobe', '-v', 'error', '-select_streams', 'a',
               '-show_entries', 'stream=index', '-of', 'csv=p=0', path).stdout
    return len(result.splitlines())


async def synthesize(chapters, voice, rate, folder):
    try:
        import edge_tts
    except ImportError as error:
        raise RuntimeError('Install the voice module first: py -3.12 -m pip install edge-tts') from error
    for i, item in enumerate(chapters):
        mp3=folder / f'{i:02}.mp3'
        text=item['script'].replace('TradePool Network', 'TradePool Global')
        await edge_tts.Communicate(text, voice=voice, rate=rate).save(str(mp3))
        if not mp3.exists() or mp3.stat().st_size < 1000:
            raise RuntimeError(f'No audible speech generated for scene {i+1}')


def build(voice, rate):
    for name in ('ffmpeg', 'ffprobe'):
        if not shutil.which(name):
            raise RuntimeError(f'{name} was not found. Install FFmpeg and reopen the VS Code PowerShell terminal.')
    if not SILENT_VIDEO.exists():
        raise RuntimeError('Silent source movie is missing. Reinstall the source patch first.')
    if audio_streams(SILENT_VIDEO) != 0:
        raise RuntimeError('Safety check: the visual source unexpectedly has sound; refusing to mix audio.')
    chapters=json.loads(SCENES.read_text(encoding='utf-8'))
    length=media_duration(SILENT_VIDEO)
    starts=[float(c['start']) for c in chapters]
    if not all(0<=a<b<length for a,b in zip(starts,starts[1:])):
        raise RuntimeError('Narration scene timestamps are invalid.')
    with tempfile.TemporaryDirectory(prefix='tradepool-female-voice-') as directory:
        folder=Path(directory)
        print('Generating one clear female-voice narration per scene ...')
        asyncio.run(synthesize(chapters,voice,rate,folder))
        # Exact 48 kHz mono PCM segments, with reserved silence before each scene.
        # Nothing overlaps: a scene is padded or time-adjusted to its allotted window.
        pieces=[]
        ends=starts[1:]+[length]
        for i, end in enumerate(ends):
            mp3=folder / f'{i:02}.mp3'
            duration=media_duration(mp3)
            allowed=end-starts[i]
            # Leave a short pause after the spoken words.
            speed=max(1.0,duration/max(0.5,allowed-0.65))
            if speed>=2.0:
                raise RuntimeError(f'Scene {i+1} is too long for the visual timeline. Try --rate +10%.')
            output=folder/f'{i:02}.wav'
            filter_chain=(f'atempo={speed:.6f},highpass=f=80,lowpass=f=11500,'
                          f'aresample=48000,apad,atrim=0:{allowed:.6f},'
                          'afade=t=in:st=0:d=0.15')
            run('ffmpeg','-hide_banner','-v','error','-y','-i',mp3,
                '-af',filter_chain,'-ac','1','-ar','48000','-c:a','pcm_s16le',output)
            pieces.append(output)
        import wave
        narration=folder/'female-voice.wav'
        with wave.open(str(narration),'wb') as merged:
            merged.setnchannels(1);merged.setsampwidth(2);merged.setframerate(48000)
            for part in pieces:
                with wave.open(str(part),'rb') as stream:
                    if stream.getnchannels()!=1 or stream.getframerate()!=48000 or stream.getsampwidth()!=2:
                        raise RuntimeError('Unexpected audio output format')
                    merged.writeframes(stream.readframes(stream.getnframes()))
        final=folder/'new-single-voice.mp4'
        run('ffmpeg','-hide_banner','-v','error','-y',
            '-i',SILENT_VIDEO,'-i',narration,'-map','0:v:0','-map','1:a:0',
            '-c:v','copy','-c:a','aac','-b:a','192k','-af','loudnorm=I=-16:TP=-1.5:LRA=11',
            '-movflags','+faststart','-shortest',final)
        if audio_streams(final)!=1 or abs(media_duration(final)-length)>1:
            raise RuntimeError('The voice export failed validation. Previous published movie left unchanged.')
        shutil.copy2(final,PUBLISHED_VIDEO)
    print('SUCCESS: Narration has been rebuilt without the old overlapping track.')
    print('Female voice:',voice)
    print('Video:',PUBLISHED_VIDEO)
    print('Next: docker compose up -d --build frontend')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description='Rebuild TradePool narration using a single female neural voice')
    parser.add_argument('--voice',default='en-KE-AsiliaNeural',help='e.g. en-KE-AsiliaNeural or en-GB-SoniaNeural')
    parser.add_argument('--rate',default='-5%',help='Narration rate such as -5%% or +5%%')
    params=parser.parse_args()
    try:build(params.voice,params.rate)
    except Exception as error:
        print('VOICE GENERATION DID NOT COMPLETE:',error,file=sys.stderr)
        print('Existing published video was not replaced by failed output.',file=sys.stderr)
        sys.exit(1)
