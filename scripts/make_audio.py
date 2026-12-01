import json,wave,re,subprocess,os,time
from pathlib import Path
from piper import PiperVoice,SynthesisConfig
ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'.media-work'
course=json.loads((ROOT/'content/course.json').read_text())
v=PiperVoice.load(WORK/'de.onnx')
config=SynthesisConfig(length_scale=1.04,noise_scale=.5,noise_w_scale=.333)
intro='Willkommen zu deinem Lern-Sprint in Unternehmensführung. Diese Wiederholung basiert auf deiner zwölfseitigen Klausurzusammenfassung. Du hörst die wichtigsten Begriffe, ein durchgehendes Beispiel, Eselsbrücken und kleine Abruffragen. Wenn du gerade fährst, antworte nur im Kopf und konzentriere dich auf den Verkehr. Beim zweiten Durchgang kannst du versuchen, die Antwort schon vor der Auflösung zu formulieren. Los geht es.'
closer='Damit hast du den Kern einmal gehört. Für die Klausur gilt: Begriff nennen, an der konkreten Situation begründen und ein passendes Beispiel geben. Wenn zwei Zuordnungen möglich sind, erkläre, welcher Aspekt überwiegt. Wiederhole jetzt besonders die Rollen, die drei Führungsebenen, die fünf Ellipsen und die vier Perspektiven der Balanced Scorecard. Ein zweiter Durchgang hilft dir am meisten, wenn du aktiv mitdenkst. Viel Erfolg für deine Klausur.'
def spoken(t):
 for a,b in [('CampusBike','Campus Bike'),('KPIs','Kennzahlen'),('KPI','Kennzahl'),('BSC','Balanced Scorecard'),('SWOT','Stärken Schwächen Chancen Risiken Analyse'),('CRM','Kundenmanagementsystem'),('EBITDA','operatives Ergebnis vor Zinsen, Steuern und Abschreibungen'),('Free Cashflow','frei verfügbarer Zahlungsüberschuss'),('→',', dann '),('·',', '),('↔','im Gegensatz zu'),(' / ',' oder '),(' /',' oder '),('G–V–V','G, V, V'),('R–S–S','R, S, S'),('I–P–R–V','I, P, R, V'),('P–O–P–F–K','P, O, P, F, K'),('A–O–W–P–R','A, O, W, P, R'),('K–W–I–W–E','K, W, I, W, E'),('L–P–K–F','L, P, K, F')]:t=t.replace(a,b)
 return t
meta=[]
for i,c in enumerate(course):
 blocks=[]
 if i==0:blocks.append((intro,1.3))
 blocks.append((f"Kapitel {i+1}. {c['short']}. {c['intro']}",.7))
 for s in c['sections']:blocks.append((s['title']+'. '+s['text'],.7))
 blocks.append(('Ein Beispiel. '+c['example']['text'],.8))
 blocks.append(('Deine Eselsbrücke. '+c['mnemonic']['title']+' '+c['mnemonic']['text'],1.3))
 blocks.append((c['audioExtra'],.8))
 blocks.append(('Jetzt bist du dran. '+c['oral']['q']+' Denk kurz darüber nach.',6))
 blocks.append(('Eine mögliche Antwort lautet: '+c['oral']['answer'],1))
 q=c['quiz'][i%3]
 blocks.append(('Noch eine kurze Kontrollfrage. '+q['q'],4))
 blocks.append(('Die Antwort: '+q['a'][q['correct']]+'. '+q['why'],.8))
 blocks.append(('Zum Mitnehmen: '+c['remember'],1.3))
 if i==9:blocks.append((closer,1))
 raw=WORK/f'raw-{i:02}.wav'
 timing=[]
 if not raw.exists():
  with wave.open(str(raw),'wb') as out:
   out.setnchannels(1);out.setsampwidth(2);out.setframerate(22050)
   for j,(txt,pause) in enumerate(blocks):
    start=out.getnframes()/22050
    tmp=WORK/'block.wav'
    with wave.open(str(tmp),'wb') as wf:v.synthesize_wav(spoken(txt),wf,syn_config=config)
    with wave.open(str(tmp),'rb') as wf:out.writeframes(wf.readframes(wf.getnframes()))
    end=out.getnframes()/22050
    timing.append({'start':start,'end':end,'text':txt})
    out.writeframes(b'\x00\x00'*int(pause*22050))
  (WORK/f'timing-{i:02}.json').write_text(json.dumps(timing,ensure_ascii=False))
 with wave.open(str(raw),'rb') as wf:dur=wf.getnframes()/wf.getframerate()
 meta.append({'index':i,'id':c['id'],'title':c['short'],'rawDuration':dur,'blocks':[x[0] for x in blocks]})
 print(f"Sprache {i+1}/10: {dur:.1f} Sekunden",flush=True)
rawtotal=sum(x['rawDuration'] for x in meta)
factor=rawtotal/1800
print(f'Rohdauer {rawtotal:.2f}, Tempoanpassung {factor:.3f}',flush=True)
if not .65<factor<1.5:raise RuntimeError('Tempoanpassung zu groß; Skript überarbeiten')
start=0
asset=ROOT/'dist/assets'
for m in meta:
 i=m['index'];dur=m['rawDuration']/factor;m['start']=start;m['duration']=dur
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(WORK/f'raw-{i:02}.wav'),'-af',f'atempo={factor}', '-ar','44100','-c:a','pcm_s16le',str(WORK/f'chapter-{i:02}.wav')],check=True)
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(WORK/f'chapter-{i:02}.wav'),'-c:a','libmp3lame','-b:a','64k',str(asset/f'audio-{i:02}.mp3')],check=True)
 def stamp(x):
  ms=round(x*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02}.{ms%1000:03}'
 cues=['WEBVTT','']
 for t in json.loads((WORK/f'timing-{i:02}.json').read_text()):
  sentences=re.split(r'(?<=[.!?])\s+',t['text']); total=sum(len(s) for s in sentences); pos=t['start']/factor
  for s in sentences:
   length=(t['end']-t['start'])/factor*len(s)/total
   cues.extend([f'{stamp(pos)} --> {stamp(pos+length)}',s,'']);pos+=length
 (asset/f'captions-{i:02}.vtt').write_text('\n'.join(cues))
 start+=dur
(WORK/'concat.txt').write_text('\n'.join("file '"+str(WORK/f'chapter-{i:02}.wav')+"'" for i in range(10)))
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(WORK/'concat.txt'),'-af','apad','-t','1800','-c:a','libmp3lame','-b:a','64k','-metadata','title=Unternehmensführung – 30 Minuten Lern-Sprint','-metadata','artist=Dein Lernpaket · synthetische Stimme',str(asset/'unternehmensfuehrung-30-minuten.mp3')],check=True)
(ROOT/'dist/audio-meta.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
transcript='# Unternehmensführung – Podcast-Transkript\n\nBasis: hochgeladene Zusammenfassung, 12 Seiten. Synthetische deutsche Stimme (Piper / Thorsten). Mit Denkpausen, Gesamtdauer 30 Minuten.\n\n'
for m in meta:
 sec=round(m['start']);transcript+=f"## {sec//60:02}:{sec%60:02} · {m['title']}\n\n"+'\n\n'.join(m['blocks'])+'\n\n'
(ROOT/'dist/podcast-transkript.txt').write_text(transcript)
print('Podcast fertig',flush=True)
