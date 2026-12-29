from pathlib import Path
import json
root=Path(__file__).resolve().parent
phases=[]
for block in (root/'stages.txt').read_text(encoding='utf8').strip().split('\n\n'):
 lines=block.splitlines()
 h,title,lead=lines[0].split('|')
 sections=[line.split('|') for line in lines[2:]]
 assert all(len(s)==2 for s in sections)
 phases.append([int(h),0,'',title,lead,sections,lines[1]])
for i,p in enumerate(phases):
 end=phases[i+1][0] if i+1<len(phases) else 168
 assert end>p[0]
 p[1]=end
 p[2]=f'{p[0]}–{end} hours'
html=(root/'app.html').read_text(encoding='utf8').replace('/*DATA*/',json.dumps(phases,ensure_ascii=False))
(root/'assets').mkdir(exist_ok=True)
(root/'assets/index.html').write_text(html,encoding='utf8')
