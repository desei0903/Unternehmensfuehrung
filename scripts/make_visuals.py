import json,html,textwrap,subprocess,re
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];ASSET=ROOT/'dist/assets';WORK=ROOT/'.media-work'
c=json.loads((ROOT/'content/course.json').read_text());m=json.loads((ROOT/'dist/audio-meta.json').read_text());factor=sum(a['rawDuration'] for a in m)/1800
INK='#182627'; GREEN='#def48b'; PURPLE='#ddd5fa';BLUE='#d4e8f7'
def svg_text(x,y,t,size=20,color=INK,anchor='middle',bold=False):
 return f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{600 if bold else 400}">{html.escape(t)}</text>'
def box(x,y,w,h,title,detail,fill=GREEN):
 s=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="17" fill="{fill}"/>'
 lines=textwrap.wrap(title, max(10,int(w/12)))
 for n,l in enumerate(lines):s+=svg_text(x+w/2,y+34+n*25,l,20,bold=True)
 lines=textwrap.wrap(detail,max(12,int(w/10)))
 for n,l in enumerate(lines):s+=svg_text(x+w/2,y+65+(len(textwrap.wrap(title,max(10,int(w/12))))-1)*25+n*22,l,16)
 return s
for i,ch in enumerate(c):
 d=ch['diagram'];typ=d['type'];labels=d['labels'];details=d['details'];s=f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="380" viewBox="0 0 900 380" role="img" aria-label="{html.escape(ch["short"])}"><rect width="900" height="380" rx="22" fill="{INK}"/>'
 if typ=='compare':
  for j in range(2):s+=box(35+j*440,80,390,170,labels[j],details[j],[GREEN,PURPLE][j])
  s+=svg_text(450,310,ch['remember'],19,'#ffffff')
 elif typ=='columns':
  for j in range(3):s+=box(25+j*292,60,265,215,labels[j],details[j],[GREEN,PURPLE,BLUE][j])
  s+=svg_text(450,330,'Was tut die Person? An wen richtet sich die Handlung?',21,'#ffffff')
 elif typ=='pyramid':
  for j in range(3):
   w=280+j*190;s+=box((900-w)/2,25+j*110,w,95,labels[j],details[j],[GREEN,PURPLE,BLUE][j])
 elif typ=='iceberg':
  s+='<path d="M450 30 L310 160 L590 160 Z" fill="#def48b"/><path d="M310 175 L590 175 L660 250 L490 345 L250 260 Z" fill="#ddd5fa"/><path d="M40 166 H860" stroke="#d4e8f7" stroke-width="3"/>'
  s+=svg_text(450,115,'Sichtbare Orientierung',22,bold=True)+svg_text(450,230,'Gelebte Kultur',26,bold=True)+svg_text(450,267,'Normen · Gewohnheiten',20)+svg_text(450,297,'Grundannahmen',20)
  s+=svg_text(155,135,'Leitbild / Symbole',18,'#ffffff')+svg_text(740,225,'Handeln im Alltag',18,'#ffffff')
 elif typ=='ellipses':
  pts=[(235,85),(665,85),(235,290),(665,290),(450,185)]
  for j,(x,y) in enumerate(pts):
   if j<4:s+=f'<path d="M450 185 L{x} {y}" stroke="#6e8275" stroke-width="2"/>'
  for j,(x,y) in enumerate(pts):
   s+=f'<ellipse cx="{x}" cy="{y}" rx="175" ry="57" fill="{GREEN if j==4 else PURPLE if j%2==0 else BLUE}"/>'
   s+=svg_text(x,y-5,labels[j],21,bold=True)+svg_text(x,y+25,details[j],17)
 elif typ=='triangle':
  s+='<path d="M450 75 L175 295 L725 295 Z" fill="none" stroke="#728577" stroke-width="3"/>'
  for j,(x,y) in enumerate([(55,235),(560,235),(285,20)]):s+=box(x,y,285 if j!=2 else 330,100,labels[j],details[j],[GREEN,PURPLE,BLUE][j])
  s+=svg_text(450,202,'Unklare Mitte?',20,'#ffffff')
 elif typ=='ladder':
  for j in range(4):s+=box(25+j*219,65+j*22,195,170,labels[j],details[j],[GREEN,BLUE,PURPLE,GREEN][j])
  s+=svg_text(450,335,'Vermutete Wirkungskette – Zusammenhänge überprüfen',19,'#ffffff')
 else:
  for j in range(5):s+=box(20+j*177,105,155,150,labels[j],details[j],[GREEN,PURPLE,BLUE,GREEN,PURPLE][j])
  s+=svg_text(450,320,'Rückkopplung: Erkenntnisse fließen in neue Entscheidungen',20,'#ffffff')
 s+='</svg>';(ASSET/f'diagram-{i}.svg').write_text(s)
(ASSET/'icon.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="17" fill="{INK}"/><text x="12" y="46" fill="{GREEN}" font-family="Arial" font-weight="700" font-size="44">u.</text></svg>')
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';boldpath='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def font(n,bold=False):return ImageFont.truetype(boldpath if bold else fontpath,n)
def wrap_px(text,f,width):
 out=[];line=''
 for word in text.split():
  cand=(line+' '+word).strip()
  if f.getlength(cand)>width and line:out.append(line);line=word
  else:line=cand
 if line:out.append(line)
 return out

def slide(path,chapter,kicker,title,body,diagram=None):
 im=Image.new('RGB',(1280,720),INK);dr=ImageDraw.Draw(im)
 dr.ellipse((970,-280,1500,250),outline='#43594b',width=2)
 dr.text((60,44),'DEIN LERN-SPRINT  /  UNTERNEHMENSFÜHRUNG',font=font(19),fill='#b5c7bb')
 dr.text((60,103),kicker.upper(),font=font(20,True),fill=GREEN)
 titlelines=wrap_px(title,font(42,True),1120)
 y=152
 for l in titlelines[:3]:dr.text((60,y),l,font=font(42,True),fill='white');y+=57
 y+=30
 lines=wrap_px(body,font(27),1100)
 f=font(27);lh=41
 if y+len(lines)*lh>650:
  f=font(23);lh=35;lines=wrap_px(body,f,1100)
 for l in lines:
  dr.text((60,y),l,font=f,fill='#dce6df');y+=lh
 dr.line((60,663,1220,663),fill='#45584b',width=1)
 dr.text((60,681),f'Kapitel {chapter+1:02} / 10  ·  {c[chapter]["short"]}',font=font(16),fill='#b5c7bb')
 dr.text((1000,681),'VERSTEHEN & MERKEN',font=font(14),fill=GREEN)
 im.save(path,quality=88)

for i,ch in enumerate(c):
 timing=json.loads((WORK/f'timing-{i:02}.json').read_text());paths=[]
 for j,t in enumerate(timing):
  txt=t['text'];kicker='Verstehen';title=ch['short'];body=''
  if txt.startswith('Willkommen'):kicker='Dein 30-Minuten-Podcast';title='Einmal hören. Nochmal mitdenken.';body='Zehn Kapitel · Beispiele · Eselsbrücken · Denkpausen.\nBasis: deine Klausurzusammenfassung. Im Verkehr nur zuhören.'
  elif txt.startswith('Kapitel '):kicker='Das lernst du';title=ch['title'];body=ch['intro']
  elif txt.startswith('Ein Beispiel.'):kicker='Unser Lernbeispiel';title=ch['example']['title'];body=ch['example']['text']
  elif txt.startswith('Deine Eselsbrücke.'):kicker='So merkst du es dir';title=ch['mnemonic']['title'];body=ch['mnemonic']['text']
  elif txt.startswith('Jetzt bist du dran.'):kicker='Denkpause';title=ch['oral']['q'];body='Erst selbst antworten. Danach folgt die Auflösung. Nenne den Begriff, begründe und gib ein Beispiel.'
  elif txt.startswith('Eine mögliche Antwort'):kicker='Auflösung';title='So kannst du argumentieren.';body=ch['oral']['answer']
  elif txt.startswith('Noch eine kurze'):kicker='Kurz prüfen';title=ch['quiz'][i%3]['q'];body='Rufe die Antwort aktiv ab. Kannst du sie auch begründen?'
  elif txt.startswith('Die Antwort:'):kicker='Auflösung';title=ch['quiz'][i%3]['a'][ch['quiz'][i%3]['correct']];body=ch['quiz'][i%3]['why']
  elif txt.startswith('Zum Mitnehmen:'):kicker='Dein Merksatz';title='Das bleibt hängen.';body=ch['remember']
  elif txt.startswith('Damit hast du'):kicker='Bereit für die nächste Runde';title='Begriff. Begründung. Beispiel.';body='Wiederhole Rollen, Ebenen, fünf Ellipsen und vier BSC-Perspektiven. Beim zweiten Durchgang antwortest du vor der Auflösung.'
  else:
   matched=next((sec for sec in ch['sections'] if txt.startswith(sec['title']+'. ')),None)
   if matched:title=matched['title'];body=matched['text']
   else:kicker='Klausur-Tipp';title='Vom Wissen zur guten Antwort.';body=ch['remember']+' '+ch['oral']['q']
  p=WORK/f'slide-{i:02}-{j:02}.jpg';slide(p,i,kicker,title,body);paths.append(p)
  if (i==0 and j==1)or(i!=0 and j==0):Image.open(p).save(ASSET/f'poster-{i:02}.jpg',quality=90)
 concat=[]
 for j,p in enumerate(paths):
  end=timing[j+1]['start'] if j+1<len(timing) else m[i]['rawDuration']
  duration=(end-timing[j]['start'])/factor
  concat.extend([f"file '{p}'",f'duration {duration:.6f}'])
 concat.append(f"file '{paths[-1]}'")
 f=WORK/f'video-list-{i:02}.txt';f.write_text('\n'.join(concat))
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(f),'-i',str(WORK/f'chapter-{i:02}.wav'),'-vf','fps=8,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','29','-tune','stillimage','-c:a','aac','-b:a','64k','-movflags','+faststart','-shortest','-t',str(m[i]['duration']),str(ASSET/f'video-{i:02}.mp4')],check=True)
 print(f'Video {i+1}/10 fertig',flush=True)
(ROOT/'dist/course.js').write_text('window.COURSE='+json.dumps(c,ensure_ascii=False)+';\nwindow.AUDIO_META='+json.dumps(m,ensure_ascii=False)+';')
print('Schaubilder, Videos und Website-Daten fertig',flush=True)
