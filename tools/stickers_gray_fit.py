# fit each cutout to its sticker's old proportions, at up to twice the old size
from PIL import Image, ImageFilter
import os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../assets/stickers/')
M=dict(skull='skull',ribs='ribcage',spine='spine',pelvis='pelvis',humerus='humerus',forearm='forearm',hand='hand-bones',femur='femur',shin='shin',foot='foot',brain='brain',eye='eyeball',tongue='tongue',larynx='larynx',lungs='lungs',heart='heart',liver='liver',spleen='spleen',stomach='stomach',kidneys='kidneys',guts='guts',uterus='uterus')
old={'skull':(164,166),'ribcage':(160,179),'spine':(89,185),'hand-bones':(113,183),'pelvis':(262,214),'humerus':(69,267),'forearm':(78,269),'femur':(91,270),'shin':(91,275),'foot':(116,272),'tongue':(212,368),'larynx':(176,408),'spleen':(202,303),'guts':(304,402),'brain':(196,166),'eyeball':(200,128),'heart':(148,189),'lungs':(180,188),'liver':(200,135),'stomach':(158,151),'kidneys':(195,164),'uterus':(200,137)}
for k,f in M.items():
    i=Image.open(f'/tmp/gray-cut/cut_{k}.png').convert('RGBA'); W,H=old[f]; s=min(2.2,440/max(W,H)) if max(W,H)<250 else 1.6
    if max(W,H)>350: s=1.1
    W2,H2=round(W*s),round(H*s)
    z=min(W2/i.width,H2/i.height); w,h=max(1,round(i.width*z)),max(1,round(i.height*z))
    if f in('humerus','forearm','femur','shin','foot','hand-bones','ribcage'):   # long bones meet their neighbours: fill the frame, a little stretch allowed
        w=min(W2,round(w*1.12)); h=min(H2,round(h*1.12))
    i=i.resize((w,h),Image.LANCZOS)
    o=Image.new('RGBA',(W2,H2)); o.paste(i,((W2-w)//2,(H2-h)//2)); o.save(R+f+'.png')
    print(f,(W2,H2),(w,h),os.path.getsize(R+f+'.png')//1024,'KB')
