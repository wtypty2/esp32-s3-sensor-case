from pathlib import Path
import numpy as np,json
from collections import defaultdict
root=Path(__file__).resolve().parents[1]
d=root/'docs'
records=[]
pages=[]
def label(x,y,s,size=16,color='#153451',anchor='start'):
 return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}">{s}</text>'
for n,row in enumerate((d/'parts.txt').read_text('utf-8-sig').splitlines()):
 key,name,body,source=row.split('|')
 if n%4==0:
  svg='<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="1120" viewBox="0 0 1440 1120" font-family="Microsoft YaHei, sans-serif"><rect width="1440" height="1120" fill="#f4f8fb"/>'
  svg+=label(32,45,'S3    /    机械装配参考     +     FULL     /     '+str(n//4+1).zfill(2),28)+label(1400,44,'mm   ·   正投影含背面边线   /   尺寸线含插头及走线净空',19,'#087673','end')
 tri=np.fromfile(root/'assembly/full'/(key+'.stl'),dtype='3f4,(3,3)f4,u2',offset=84)['f1'].astype(float)
 low=tri.min((0,1));high=tri.max((0,1));span=high-low
 records.append(dict(id=key,name=name,body_mm=body,source=source,min_mm=low.round(3).tolist(),max_mm=high.round(3).tolist(),envelope_xyz_mm=span.round(3).tolist(),option='pulse' if key=='pulse' else 'leak' if key in ('leak','LM393','leak-lead') else 'core'))
 edges=defaultdict(list)
 for a,b,c in tri:
  normal=np.cross(b-a,c-a);normal/=np.linalg.norm(normal)
  for e,f in [(a,b),(b,c),(c,a)]:edges[tuple(sorted([tuple(e),tuple(f)]))].append(normal)
 E=np.array([e for e,v in edges.items() if len(v)!=2 or v[0]@v[1]<.9999])
 svg+=f'<g transform="translate({24+n%2*708} {74+n%4//2*519})"><rect width="686" height="498" fill="white" stroke="#c6d6df"/>'
 svg+=label(20,35,f'{n+1:02}   {name}',22)+label(666,35,key,15,'#087673','end')+label(20,65,body+'  ·  '+source,16,'#087673')
 scale=min(272/max(span[0],span[1]),142/max(span))
 for i,j,cx,cy,title in [(0,1,183,183,'俯视 XY'),(0,2,183,389,'前视 XZ'),(1,2,521,389,'右视 YZ')]:
  pts=(E[:,:,[i,j]]-(low+high)[[i,j]]/2)*[scale,-scale]+[cx,cy]
  lines=set()
  for (a,b),(c,e) in pts:
   if abs(a-c)+abs(b-e)>.05:lines.add(f'M{a:.1f} {b:.1f}L{c:.1f} {e:.1f}')
  svg+='<path fill="none" stroke="#193852" stroke-width="1.25" d="'+''.join(sorted(lines))+'"/>'
  w,h=span[[i,j]]*scale/2
  svg+=f'<path fill="none" stroke="#148984" d="M{cx-w} {cy+h+5}v12m0 -6h{2*w}m0 -6v12 M{cx+w+5} {cy-h}h12m-6 0v{2*h}m-6 0h12"/>'
  svg+=label(cx,cy+h+31,f'{span[i]:.2f}',14,'#087673','middle')+label(cx+w+19,cy+6,f'{span[j]:.2f}',13,'#087673')+label(cx-152,cy-83,title,14)
 svg+=label(395,142,'XYZ  /  总占位尺寸',17,'#087673')+label(395,176,' × '.join(f'{v:.2f}' for v in span),18)+label(395,213,'简化轮廓，非 PCB 制造图',16)+label(395,240,'各零件比例独立，请勿量屏取数',15)+'</g>'
 if n%4==3:
  pages.append(svg+'</svg>');(d/f'view-{len(pages)}.svg').write_text(pages[-1],encoding='utf8')
(d/'parts.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf8')
(d/'atlas.html').write_text('<!doctype html><meta charset="utf-8"><title>S3 装配图册</title><style>svg{display:block;width:100%;height:auto;break-after:page;margin-bottom:1em}@page{size:A4 landscape;margin:6mm}</style>'+''.join(pages),encoding='utf8')
