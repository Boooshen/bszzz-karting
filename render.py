"""bszzz V4 · frame-based lap renderer, CFR input."""
import json, sys, subprocess, argparse
from pathlib import Path
from fractions import Fraction
from PIL import Image, ImageFont, ImageDraw
assets=Path(__file__).resolve().parent/'assets'
glyph={str(i):Image.open(assets/f'{i}.png').convert('L') for i in range(10)}
with Image.open(assets/'bszzz-bz.png') as mark:
 driver_mark=mark.convert('RGBA')
def font(n):
 return ImageFont.truetype(str(assets/'Montserrat_700Bold.ttf'),n)
ap=argparse.ArgumentParser()
ap.add_argument('config')
ap.add_argument('video',nargs='?')
ap.add_argument('output',nargs='?')
ap.add_argument('--preview')
args=ap.parse_args()
cfg=json.loads(Path(args.config).read_text(encoding='utf8'))
fps=Fraction(cfg['fps'])
marks=cfg['frames']
if fps<15 or len(marks)!=4 or any(type(x)!=int or x<0 for x in marks):
 ap.error('请填写帧率与四个从 0 起算的整数帧号')
start,a,b,end=marks
bounds=marks[1:]
spans=[y-x for x,y in zip(marks,marks[1:])]
hold1=round(fps*Fraction(3,2))
hold2=round(2*fps)
if min(spans)<=hold1+fps/4:ap.error('帧号顺序有误或赛段过短')
def fmt(n,d):
 return f'{float(n/fps):0{3+d}.{d}f}'
def cents(s):
 return int(abs(s)*100+Fraction(1,2))
ref=cfg.get('reference')
estimated=bool(ref and ref.get('mode')=='estimate')
if ref:
 if ref.get('mode','measured') not in ('estimate','measured'):ap.error('未知的对比模式')
 if ('target_seconds' in ref)!=estimated:ap.error('请在 estimate 模式中且仅在此模式中填写 target_seconds')
 if 'frames' in ref:
  m=ref['frames']
  if len(m)!=4:ap.error('对手需要四个过点帧号')
  times=[(y-x)/Fraction(ref['fps']) for x,y in zip(m,m[1:])]
 else:times=[Fraction(str(s)) for s in ref['seconds']]
 if len(times)!=3 or min(times)<=0:ap.error('对手需要三个有效的独立分段用时')
 if estimated:
  target=Fraction(str(ref['target_seconds']))
  if target<=0:ap.error('参考整圈用时应大于零')
  raw_total=sum(times)
  times=[v*target/raw_total for v in times]
  assert sum(times)==target
  print("EST.",ref['name'],[round(float(v),6) for v in times],"LAP",float(target))
 diff=[x/fps-y for x,y in zip(spans,times)]
 diff.append(sum(diff))
else:diff=[None]*4
# A running clock has no result. Keep ties at display precision neutral too.
WHITE='#fcfafa'
def result_colors(delta):
 # main digits, labels / gaps, completed sector bar
 if delta is None or cents(delta)==0:
  return WHITE,'#e1e1eb','#c0c0ce'
 if delta<0:
  return '#d269ff','#db75ff','#c854ff'
 return '#51f592','#51f592','#20e477'
colors=[result_colors(delta) for delta in diff]
splits=spans+[end-start]
events=[]
for i,(t,n,delta) in enumerate(zip(bounds+[end+hold1],splits,diff)):
 gap=f'{cents(delta)/100:.2f}' if ref else ''
 if len(gap)>6 or len(fmt(n,2))>6:ap.error('本模板适用小于 1000 秒的圈速与差值')
 events.append((t,n,hold1 if i<3 else hold2,gap))
 print(['S1','S2','S3','LAP'][i],fmt(n,3),(('+' if delta>0 else '-') if ref and cents(delta) else '')+gap)
def number(im,x,y,s,h,color):
 if len(s)>5 and h==31:
  tmp=Image.new('RGBA',(180,44),'#181822')
  number(tmp,2,6,s,30,color)
  im.paste(tmp.crop((0,6,143,36)).resize((123,31),Image.Resampling.LANCZOS),(x,y))
  return
 if len(s)>6 and h==12:h=10
 if len(s)>5 and h==21:h=17
 for c in s:
  if c=='.':
   r=round(.25*h)
   ImageDraw.Draw(im).ellipse((x,y+h-r,x+r,y+h),fill=color)
   x+=round(h*.36)
  else:
   g=glyph[c]
   w=round(h*g.width/g.height)
   slot=round(.93*h)
   im.paste(color,(x+(slot-w)//2,y,x+(slot-w)//2+w,y+h),g.resize((w,h),Image.Resampling.LANCZOS))
   x+=slot
# Antialias the outside edge once, including during the animated sector fills.
panel_mask=Image.new('L',(372*6,128*6))
ImageDraw.Draw(panel_mask).rounded_rectangle((0,0,372*6-1,128*6-1),radius=12*6,fill=255)
native_mask=panel_mask.resize((372,128),Image.Resampling.LANCZOS)
def sector_bar(d,j,progress):
 x=124*j
 left,right=x+10,x+113
 d.rounded_rectangle((left,118,right,120),radius=1,fill='#464656')
 if progress>0:
  end_x=left+round((right-left)*progress)
  d.rounded_rectangle((left,118,end_x,120),radius=1,fill=colors[j][2])
# Both marks share a 16 px cap height. Rasterize once at high resolution
# so the S and its ring stay distinct in both previews and full-size video.
def make_header():
 scale=8
 mid=19*scale
 icon=16*scale
 header=Image.new('RGBA',(372*scale,38*scale),'#14141d')
 header.alpha_composite(driver_mark.resize((24*scale,icon),Image.Resampling.LANCZOS),(15*scale,mid-icon//2))
 pen=ImageDraw.Draw(header)
 def centered(text,face,cx,color):
  l,t,r,b=pen.textbbox((0,0),text,font=face)
  pen.text((round(cx-(l+r)/2),round(mid-(t+b)/2)),text,color,face)
 name=cfg.get('driver','bszzz')
 face=font(20*scale)
 l,_,r,_=pen.textbbox((0,0),name,font=face)
 centered(name,face,47*scale+(l+r)/2,'#fcfafa')
 x=header.width-15*scale-icon
 top=mid-icon//2
 pen.ellipse((x,top,x+icon-1,top+icon-1),outline='#ff263e',width=12)
 centered('S',font(12*scale),x+icon//2,'#ff263e')
 return header.convert('RGB')
header=make_header()
def scaled_header(size):
 return header.resize((size[0],round(38*size[1]/128)),Image.Resampling.LANCZOS)
native_header=scaled_header((372,128))
def base(n):
 im=Image.new('RGBA',(372,128))
 d=ImageDraw.Draw(im)
 d.rectangle((0,0,371,127),'#181822')
 d.rectangle((0,0,371,38),'#14141d')
 d.line((15,39,356,39),'#5789cd',1)
 im.paste(native_header,(0,0))
 for j,(t,v) in enumerate(zip(bounds,[fmt(n,3) for n in spans])):
  x=124*j
  sector_bar(d,j,float(n>=t))
  if n>=t:
   d.text((x+16,105),'S'+str(j+1),colors[j][1],font(13),anchor='lm')
   number(im,x+43,99,v,12,colors[j][1])
  else:d.text((x+62,105),'S'+str(j+1),'#d9d9e1',font(13),anchor='mm')
 if n>=end and estimated:d.text((340,68),'EST.','#d9d9e1',font(10),anchor='mm')
 return im
caption='GAP TO '+ref['name'] if ref else ''
cap_size=14
while cap_size>10 and font(cap_size).getlength(caption)>145:cap_size-=1
if font(cap_size).getlength(caption)>145 or font(20).getlength(cfg.get('driver','bszzz'))>240:ap.error('请缩短车手昵称')
panels=[base(n) for n in [start,a,b,end]]
bg='#181822'
def ease(t):
 t=max(0,min(1,t))
 return 1-(1-t)**3
def smooth(t):
 t=max(0,min(1,t))
 return t*t*(3-2*t)
def digits(t,c=WHITE):
 a=Image.new('RGBA',(135,44),bg)
 number(a,4,9,fmt(t,2),31,c)
 return a
def roll(im,old,new,t):
 h=round(44*smooth(t))
 im.paste(old.crop((0,h,135,44)),(46,42))
 im.paste(new.crop((0,0,135,h)),(46,86-h))
def frame(n):
 idx=sum(n>=v for v in bounds)
 im=panels[idx].copy()
 elapsed=max(0,min(n-start,end-start))
 im.paste(digits(elapsed,colors[3][0] if n>=end+hold1 else WHITE),(46,42))
 for j,(b,split,hold,gap) in enumerate(events):
  raw=n-b
  if raw<0 or (j==2 and raw>=hold):continue
  # Animation time in 59.94 fps ticks. Holds use the actual source frame rate.
  scale=60000/1001/float(fps)
  k=min(raw*scale,16) if raw<hold else hold+(raw-hold)*scale
  if k>=hold+10:continue
  main,c,_=colors[j]
  d=ImageDraw.Draw(im)
  if k<hold:
   if j in (1,2,3) and k<10:
    old=digits(spans[2],colors[2][0]) if j==3 else digits(b-start-1)
    roll(im,old,digits(split,main),(k+1)/10)
   else:
    d.rectangle((35,42,178,86),bg)
    im.paste(digits(split,main),(46-round((8 if not j else 0)*(1-ease((k+1)/12))),42))
  elif j!=3:
   roll(im,digits(split,main),digits(elapsed),(k-hold+1)/10)
  if k<hold+9:
   p=ease((k+1)/15) if k<hold else 1-smooth((k-hold+1)/(7 if j==3 else 10))
   if j==3 and k<hold:p=1
   d.rectangle((179,42,371,91),bg)
   label=Image.new('RGBA',(39,42),bg)
   ImageDraw.Draw(label).text((19,21),'LAP' if j==3 else f'S{j+1}',c,font(14 if j==3 else 17),anchor='mm')
   im.paste(Image.blend(Image.new('RGBA',label.size,bg),label,p),(179,46+round(7*(1-p))))
   if ref:
    height=round(19*min(1,2*p))
    d.line((218,67-height,218,67+height),'#4b4b5c',2)
    side=Image.new('RGBA',(151,50),bg)
    g=ImageDraw.Draw(side)
    g.text((74,12),caption,'#f1f1f7',font(cap_size),anchor='mm')
    if cents(diff[j]):g.rectangle((30,32,42,34),c)
    if diff[j]>0 and cents(diff[j]):g.rectangle((35,27,37,39),c)
    if estimated:g.text((132,34),"EST.","#d9d9e1",font(10),anchor="mm")
    gh={4:21,5:17,6:14}[len(gap)]
    number(side,47,23+(21-gh)//2,gap,gh,c)
    side=Image.blend(Image.new("RGBA",side.size,bg),side,p)
    u=round(20*(1-p))
    im.paste(side.crop((u,0,151,50)),(220,42))
  if j==3 and k>=hold+7 and estimated:
   box=(318,48,370,86)
   im.paste(Image.blend(Image.new("RGBA",(52,38),bg),panels[3].crop(box),smooth((k-hold-6)/3)),box)
  if j==3 and k<10:
   prev=frame(end+hold1-1)
   for x,y,r,bottom in [(179,44,216,89),(236,63,355,90)]:
    h=bottom-y
    dy=round(h*smooth((k+1)/10))
    fresh=im.crop((x,y,r,y+dy))
    im.paste(prev.crop((x,y+dy,r,bottom)),(x,y))
    im.paste(fresh,(x,bottom-dy))
  if k<15 and j<3:
   x=j*124
   box=(x,93,x+122,118)
   im.paste(panels[j].crop(box),box)
   t=ease((k+1)/15)
   d.rectangle((x,93,x+121,117),bg)
   prev=panels[j].crop(box)
   nxt=panels[j+1].crop(box)
   h=round(25*smooth((k+1)/12))
   im.paste(prev.crop((0,h,122,25)),(x,93))
   im.paste(nxt.crop((0,0,122,h)),(x,118-h))
   sector_bar(d,j,t)
 im.putalpha(native_mask)
 return im

if args.preview:
 states=[(start+a)//2,a+hold1//2,(a+hold1+b)//2,b+hold1//2,
         (b+hold1+end)//2,end+hold1//2,end+hold1+hold2//2,end+hold1+hold2+round(fps)]
 sheet=Image.new('RGBA',(372,128*len(states)))
 for i,t in enumerate(states):
  sheet.paste(frame(t),(0,128*i))
 sheet.save(args.preview)
if not args.video and __name__ == '__main__':
 if not args.preview:ap.error('请输入原视频和输出路径，或使用 --preview preview.png')
 sys.exit()
if args.video:
 if not args.output:ap.error('缺少输出路径')
 src=Path(args.video).resolve()
 out=Path(args.output).resolve()
 if out.exists():ap.error('输出已存在，请换一个文件名')
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-of','json',str(src)]))['streams'][0]
 if abs(float(Fraction(info['avg_frame_rate'])-fps))>0.002 or Fraction(info['r_frame_rate'])!=fps:
  ap.error('请检查 fps。可变帧率请先转为固定帧率，再标点')
 if any(s.get('rotation',0) for s in info.get('side_data_list',[])):ap.error('请先把旋转信息应用到视频像素')
 # MP4 edit lists can hide keyframe preroll that nb_frames includes.
 N=int(info.get('nb_frames') or 0)
 if not N or ('duration' in info and abs(Fraction(info['duration'])*fps-N)>1):
  flags=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
   '-show_packets','-show_entries','packet=flags','-of','json',str(src)])
  N=sum('D' not in pkt['flags'] for pkt in json.loads(flags)['packets'])
  print('Visible frames:',N)
 if end>=N:ap.error('冲线帧超出视频范围')
 if N-end<4*fps:print('提示：冲线后素材不足 4 秒，结算可能显示不完整。',file=sys.stderr)
 W,H=info['width'],info['height']
 r=min(W/1440,H/1080)
 def even(v):return round(v*r/2)*2
 x,y=even(150),H-even(176)
 size=(even(372),even(128))
 output_mask=panel_mask.resize(size,Image.Resampling.LANCZOS)
 output_header=scaled_header(size)
 def output_frame(n):
  # Use the same full-resolution matte as the companion telemetry panel.
  im=frame(n).convert('RGB').resize(size,Image.Resampling.LANCZOS)
  im.paste(output_header,(0,0))
  im.putalpha(output_mask)
  return im
 cmd=['ffmpeg','-v','error','-n','-i',str(src),'-f','rawvideo','-pixel_format','rgba','-video_size',f'{size[0]}x{size[1]}','-framerate',str(fps),'-i','-','-filter_complex',f'[0:v][1:v]overlay={x}:{y}:shortest=1[v]','-map','[v]','-map','0:a:0?','-c:a','copy','-c:v','libx264','-preset','veryfast','-crf','16','-threads','8','-pix_fmt','yuv420p','-movflags','+faststart','-map_metadata','-1',str(out)]
 with subprocess.Popen(cmd,stdin=subprocess.PIPE) as child:
  for n in range(N):child.stdin.write(output_frame(n).tobytes())
  child.stdin.close()
  if child.wait():sys.exit('导出失败，请检查 FFmpeg 输出')
