# Optional recorded voice-over export. Requires Windows PowerShell 5.1 (System.Speech), Python and FFmpeg.
# It uses an installed Windows voice, not a studio voice model. Check pronunciation before sharing publicly.
[CmdletBinding()]
param([string]$ProjectPath=(Join-Path $env:USERPROFILE 'KCB_TradePool_Investor_Complete'),[string]$VoiceName='')
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Speech
$chapters=Get-Content -Raw (Join-Path $ProjectPath 'docs/voiceover-chapters.json') | ConvertFrom-Json
$synth=New-Object System.Speech.Synthesis.SpeechSynthesizer
$installed=@($synth.GetInstalledVoices() | ForEach-Object {$_.VoiceInfo.Name})
Write-Host ('Installed Windows voices: '+($installed -join ', '))
if ($VoiceName) { if($installed -notcontains $VoiceName){throw "Voice not installed: $VoiceName"}; $synth.SelectVoice($VoiceName) }
$synth.Rate=0;$synth.Volume=100
$out=Join-Path $ProjectPath 'tmp/voiceover'
New-Item -Force -ItemType Directory -Path $out | Out-Null
for($i=0;$i -lt $chapters.Count;$i++){
  $filename=Join-Path $out ('{0:D2}.wav' -f $i)
  $synth.SetOutputToWaveFile($filename)
  $synth.Speak([string]$chapters[$i].script)
  $synth.SetOutputToNull()
  Write-Host "Generated chapter $($i+1) / $($chapters.Count)"
}
$synth.Dispose()
& py -3.12 (Join-Path $ProjectPath 'scripts/mux_voiceover.py') --wav-dir $out
if($LASTEXITCODE -ne 0){throw 'Audio mux failed. Ensure ffmpeg.exe and ffprobe.exe are installed and on PATH.'}
Write-Host 'Created voiced MP4. Rebuild frontend: docker compose up -d --build frontend'
