"""Combine locally recorded narration stems with the TradePool visual tour (FFmpeg required)."""
from pathlib import Path
import argparse, subprocess, json, wave, tempfile

def ffmpeg(*args):
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y',*map(str,args)],check=True)
def duration(file):
    result=subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',str(file)],text=True)
    return float(result.strip())

def main():
    parser=argparse.ArgumentParser(description='Add an available recorded voice to the TradePool silent video')
    parser.add_argument('--wav-dir',type=Path,required=True)
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    video=root/'frontend/public/videos/tradepool-network-visual-tour.mp4'
    output=root/'frontend/public/videos/tradepool-network-voiced-tour.mp4'
    chapters=json.loads((root/'docs/voiceover-chapters.json').read_text(encoding='utf-8'))
    ends=[float(c['start']) for c in chapters[1:]]+[duration(video)]
    with tempfile.TemporaryDirectory() as d:
        temp=Path(d); audio=temp/'voice.wav'
        with wave.open(str(audio),'wb') as dest:
            dest.setnchannels(1);dest.setsampwidth(2);dest.setframerate(48000)
            for index,(chapter,end) in enumerate(zip(chapters,ends)):
                source=args.wav_dir/f'{index:02}.wav'
                if not source.is_file():raise FileNotFoundError(source)
                available=end-float(chapter['start'])
                if available<=0:raise ValueError('Invalid chapter timings')
                # Fit every narrated scene to the actual corresponding picture duration.
                speed=max(1.0,duration(source)/max(.5,available-.5))
                if speed>2.0:raise ValueError(f'Chapter {index+1} audio is too long for its segment')
                stem=temp/f'part{index:02}.wav'
                filters=[]
                if speed>1.01:filters.append(f'atempo={speed:.6f}')
                filters+=['highpass=f=90','acompressor=threshold=-21dB:ratio=1.9:attack=8:release=180',
                          'apad',f'atrim=0:{available:.3f}']
                ffmpeg('-i',source,'-af',','.join(filters),'-ar','48000','-ac','1','-c:a','pcm_s16le',stem)
                with wave.open(str(stem),'rb') as clip:
                    if clip.getnchannels()!=1 or clip.getframerate()!=48000 or clip.getsampwidth()!=2:
                        raise ValueError('Unexpected audio format')
                    dest.writeframes(clip.readframes(clip.getnframes()))
        ffmpeg('-i',video,'-i',audio,'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac',
               '-b:a','192k','-af','loudnorm=I=-16:TP=-1.5:LRA=11', '-movflags','+faststart','-shortest',output)
    print('Created:',output,'with embedded narration from your Windows voice or recordings')
if __name__=='__main__':main()
