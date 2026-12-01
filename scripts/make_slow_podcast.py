import json,subprocess,re
from pathlib import Path
r=Path(__file__).resolve().parents[1];w=r/'.media-work';m=json.loads((r/'dist/audio-meta.json').read_text())
(w/'raw-concat.txt').write_text('\n'.join("file '"+str(w/f'raw-{i:02}.wav')+"'" for i in range(10)))
factor=sum(x['rawDuration'] for x in m)/2250
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(w/'raw-concat.txt'),'-af',f'atempo={factor},apad','-t','2250','-c:a','libmp3lame','-b:a','64k','-metadata','title=Unternehmensführung – ruhige Version (37:30 Minuten)','-metadata','artist=Dein Lernpaket · synthetische Stimme',str(r/'dist/assets/unternehmensfuehrung-ruhig.mp3')],check=True)
t='# Unternehmensführung – ruhiger Podcast (37:30 Minuten)\n\nGleicher Inhalt wie die 30-Minuten-Fassung, mit 20 % geringerem Sprechtempo und 25 % längeren Pausen.\n\n'
for x in m:
 s=round(x['start']*1.25);t+=f"## {s//60:02}:{s%60:02} · {x['title']}\n\n"+'\n\n'.join(x['blocks'])+'\n\n'
(r/'dist/podcast-transkript-ruhig.txt').write_text(t)
print('Ruhige MP3 fertig: 37:30, gleicher Inhalt, Tonhöhe erhalten')
