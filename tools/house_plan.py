# The plan of Pickman House to scale. Corrected 1 Jan 2027 (the stairs chat's draft, tools/plan_draft.py; Marie: "That's perfect then"). Writes assets/house-plan/plan.json.
# After a change: python3 tools/plan_draft_check.py assets/house-plan/plan.json, then the backstage plan (backstage-7q2x.html) and the keys (assets/keyring.js); a test compares them.
import json, os
OUT=os.environ.get('PEC_PLAN_OUT','assets/house-plan/plan.json'); os.makedirs(os.path.dirname(OUT),exist_ok=True)
R=[]; 
def r(fl,id,n,x0,x1,y0,y1,kind,doors='',wins='',stuff=(),go=None,h=1.25):
    d=[]
    for t in doors.split():
        s,p,w=t.split(':')[:3]; d.append([s,float(p),float(w)]+t.split(':')[3:])
    w=[[t.split(':')[0],float(t.split(':')[1]),float(t.split(':')[2])] for t in wins.split()]
    R.append(dict(floor=fl,id=id,name=n,box=[x0,y0,x1,y1],kind=kind,doors=d,windows=w,things=[list(s) for s in stuff],go=go or ''))
# things: x, y, width (east-west), depth (north-south), height, colour key
g='ground'
r(g,'hall','The hall',-1.9,1.9,-4.5,4.5,'room','N:0:1.15 W:1.45:.95 W:0:1.5 W:-1.55:.95 W:-3:.95:baize E:2.9:.95 E:0:.8:secret E:-2.9:.95 S:1.15:.8 S:-.75:1.7:open','',[(-1.55,2.55,.45,.5,1.2,'wood'),(1.55,1.3,.5,1.2,.9,'wood')],'./?room=hall')
r(g,'parlor','The front parlor',-8.1,-3.1,.85,6.25,'room','E:3.2:.95','N:-5.6:1.6',[(-7.75,3.55,.55,2.0,1.2,'brick'),(-5.6,1.25,1.7,.65,1.2,'wood'),(-7.2,5.7,1.6,.8,.5,'red'),(-5.6,3.55,2.6,1.9,.03,'rug'),(-4.6,4.7,.8,.8,.9,'red'),(-6.3,4.9,.8,.8,.9,'red'),(-5.4,3.6,.7,.7,.65,'wood')],'lab/house.html?room=parlor')
r(g,'lobby1','',-3.1,-1.9,.85,3.9,'way','E:1.45:.95 W:3.2:.95')
r(g,'libway','',-10.5,-1.9,-.75,.75,'way','E:0:1.5 W:0:1.5')
r(g,'dining','The dining room',-9.3,-3.3,-6.15,-.95,'room','E:-1.55:.95 S:-4.2:.85','S:-8.2:1.3',[(-6.2,-3.55,3.3,1.14,.75,'wood'),(-6.65,-1.25,2.2,.6,1.9,'wood'),(-9.15,-3.55,.34,1.9,1.2,'green')],'./?room=dining')
r(g,'lobby2','',-3.3,-1.9,-2.2,-.95,'way','E:-1.55:.95 W:-1.55:.95')
r(g,'backhall','The back passage',-3.1,-1.9,-7.7,-2.4,'room','E:-3:.95:baize S:-2.5:.95 E:-7.35:.65','',[(-2.2,-5.4,.6,3.6,1.7,'stair')])
r(g,'library','The library',-16.9,-10.5,-3.7,2.3,'room','E:0:1.5 E:-2.45:1.2:secret S:-14.95:1.0:secret','S:-12.4:1.3',[(-13.7,2.05,5.8,.35,1.2,'wood'),(-16.6,-.7,.35,3.6,1.2,'wood'),(-13.6,-.6,1.5,1.0,.75,'wood'),(-12.0,.9,.8,.8,.9,'red')],'./?room=library')
r(g,'secretstair','',-10.4,-9.4,-6.15,-.95,'stairs','W:-2.45:1:secret')
r(g,'kitchen','The kitchen',-6.8,-1.6,-12.9,-7.7,'room','N:-2.5:.95:baize W:-8.4:1 N:-6.1:.85 E:-8.5:.85','E:-10.5:1.15',[(-4.2,-10.3,2.2,1.1,.75,'wood'),(-4.2,-12.5,1.9,.7,1.1,'iron')],'./?room=kitchen')
r(g,'pantry','The pantry',-6.8,-3.3,-7.7,-6.15,'room','S:-6.1:.85 N:-4.2:.85','',[(-5.3,-6.35,2.6,.3,1.2,'wood')],'./?room=pantry')
r(g,'glass','The glasshouse',-11.5,-6.9,-11.15,-6.15,'glass','E:-8.4:.9 W:-9.65:.9','S:-9.2:4.4 W:-7.6:2.6',[(-9.4,-10.8,2.6,.6,.8,'green'),(-11.15,-8.0,.5,1.8,.8,'green'),(-8.95,-7.15,.55,.55,.7,'iron'),(-10.9,-6.7,.85,.85,.65,'green')],'./?room=glass')
r(g,'stair','Stairs',-1.6,1.7,-5.9,-4.5,'stairs','N:-.75:1.7:open N:1.15:.8')
r(g,'wc','The water closet',-1.6,0,-6.98,-5.9,'room','S:-.5:.6','',[(-.5,-6.2,.5,.55,.45,'marble'),(-1.35,-6.75,.4,.35,.8,'marble')])
r(g,'understair','',-1.6,0,-7.9,-6.98,'way','W:-7.35:.65 N:-.5:.6 E:-7.45:.7')
r(g,'cellarhead','',0,1.7,-7.9,-5.9,'stairs','W:-7.45:.7','S:.85:1.1')
r(g,'receiver','Garbage receiver',-1.3,-.7,-9.7,-9.1,'planned')
r(g,'music','The music room',2.1,6.9,-5.3,-.5,'room','W:-2.9:.95','',[(6.5,-2.9,.6,1.5,1.2,'wood'),(4.5,-5.0,1.0,.5,1.1,'wood'),(2.8,-1.1,.6,.8,1.2,'brass')],'./?room=music')
r(g,'map','The map room',2.1,7.1,.4,5.4,'room','W:2.9:.95','',[(4.6,2.9,1.0,1.0,1.0,'brass'),(6.8,2.9,.35,3.4,1.1,'wood')],'./?room=map')
r(g,'waiting','The doctor’s waiting room',13.2,16.0,-1.0,5.5,'room','W:3:.9 E:1:.95','N:14.6:1.15',[],'./?room=waiting')
r(g,'surgery','The doctor’s surgery',7.3,13.0,.5,5.5,'room','E:3:.9','N:9.8:1.25',[],'./?room=surgery')
r(g,'socway','',1.9,13.1,-.42,.32,'hidden','W:0:.7:secret S:10.1:1')
r(g,'society','The Society room',7.1,13.1,-8.6,-.6,'members','N:10.1:1 E:-3.7:.95:secret','',[(10.1,-4.9,2.2,.9,.85,'marble'),(8.4,-7.9,.5,.5,1.2,'wood'),(11.8,-7.9,.5,.5,1.2,'wood')],'./?room=society')
r(g,'private','Petunia’s rooms',13.3,20.5,-6.3,-1.1,'private','W:-3.7:1','N:16.9:1.2',[(18.8,-3.7,2.1,1.7,.7,'red'),(16.4,-5.95,2.0,.5,1.2,'wood')],'./?room=private')
u='upstairs'
r(u,'land','The landing',-2.3,2.3,-4.5,.1,'room','S:.8:1.6:open S:-2.0:.6:secret N:-.5:1.05 N:1.45:.9 W:-3.6:.95 E:-.8:1.1:open E:-3.2:1.1:secret','W:-1.25:1.3',[(-1.98,-1.25,.5,1.5,.5,'red')],'./?room=land')
r(u,'stair2','Stairs',-1.6,1.7,-7.9,-4.5,'stairs','N:.8:1.6:open','S:.6:1.1')
r(u,'study','The study',-2.3,1.3,1.4,4.5,'room','S:-.5:1.05','E:3.45:1.2',[(-.5,4.0,1.6,.7,.78,'wood'),(-2.05,2.9,.35,1.8,1.2,'wood')],'./?room=study')
r(u,'crossway','',-6.4,1.9,.3,1.2,'way','S:-.5:1.05 S:1.45:.9 N:-5.9:.9 N:-.5:1.05')
r(u,'bath','The bathroom',-8.1,-3.7,1.4,5.8,'room','S:-5.9:.9','W:3.6:.6',[(-4.5,4.0,.8,1.8,.6,'marble')],'./?room=bath')
r(u,'penelope','Penelope’s room',-7.5,-2.5,-6.6,-2.0,'soon','E:-3.6:.95','S:-5:1.1',[(-6.8,-4.3,1.0,2.0,.5,'red'),(-4.6,-2.4,1.4,.6,.78,'wood')],'./?room=penelope')
r(u,'wingway','',2.3,7.6,-1.4,-.2,'way','W:-.8:1.1:open E:-.8:1.1:open')
r(u,'wing','The Lodger Wing',7.6,12.6,-3.3,1.7,'room','W:-.8:1.1:open E:-.8:1.2:open N:8.85:.95 N:11.6:.8 S:8.85:.95 S:11.6:.8','',[(10.1,-3.0,1.0,.35,.85,'wood')],'./?room=wing')
r(u,'wingon','',12.6,15.2,-1.4,-.2,'way','W:-.8:1.1:open')
r(u,'mine','Marie',7.6,10.95,1.9,5.5,'private','S:8.85:.95','',[(9.4,4.4,1.5,1.9,.55,'red')],'./?room=mine')
r(u,'max','Max',11.15,15.0,1.9,5.5,'room','S:11.6:.8','',[(13.2,4.4,1.5,1.9,.55,'red')],'./?room=peek-max')
r(u,'cassidy','Cassidy',7.6,10.95,-7.1,-3.5,'room','N:8.85:.95','',[(9.4,-6.0,1.5,1.9,.55,'red')],'./?room=peek-cassidy')
r(u,'spare','A lodger’s door (shut)',11.15,13.2,-7.1,-3.5,'room','N:11.6:.8')
r(u,'secretstair2','',-10.4,-9.4,-6.15,-.95,'stairs','W:-2.65:.9:secret W:-1.45:.95')
r(u,'seance','The séance parlor',-15.5,-10.5,-3.75,1.25,'room','E:-2.65:.9:secret E:-1.45:.95','',[(-13.0,-1.25,1.4,1.4,.75,'red'),(-13.0,-3.45,1.7,.45,1.1,'marble')],'./?room=parlor')
r(u,'backwell','',-2.45,-1.7,-7.2,-4.5,'stairs','N:-2.0:.6:secret')
r(u,'backland','The back landing',-3.1,-1.7,-9.5,-7.2,'room','','W:-7.65:.6',[(-2.4,-8.8,1.3,1.3,1.6,'iron')])
r('roof','roof','The roof walk',-14.9,-10.5,-3.15,1.25,'out','E:-2.7:.8','',[(-12.7,.55,.45,.45,1.3,'brass'),(-14.3,-2.6,1.2,.4,.45,'wood'),(-11.1,.7,.8,.8,1.2,'brick')],'./?room=roof')
r('roof','towerhead','',-10.4,-9.4,-4.05,-2.2,'stairs','W:-2.7:.8')
r('roof','ridge','',-9.4,-1.0,-.75,.15,'out','','',[(-1.45,-.3,.8,.8,.1,'dark')])
a='attic'
r(a,'attic','The attic',-2.5,2.5,-4.6,.4,'room','S:-2.1:.7','N:0:.8',[(0,-.1,2.2,.6,1.2,'marble'),(-1.45,-4.1,.9,.7,.04,'dark'),(1.8,-3.6,.9,.6,.5,'wood')],'./?room=attic')
r(a,'astro','Celandine’s astrology room',-14.9,-10.5,-3.15,1.25,'secret','S:-12.7:1','N:-12.7:1.3 E:.2:.95',[(-10.95,-1.4,.76,1.36,.78,'wood'),(-14.5,-.2,.72,1.24,.9,'wood')],'./?room=astro')
r(a,'towerstair','',-10.4,-9.4,-6.15,-2.2,'stairs','W:-3.6:.8')
r(a,'towerway','',-13.2,-10.4,-4.05,-3.15,'way','E:-3.6:.8 N:-12.7:1')
r(a,'backtop','',-3.1,-1.7,-9.5,-8.1,'stairs','N:-2.1:.7','',[(-2.4,-8.8,1.3,1.3,1.0,'iron')])
r(a,'atticway','',-2.5,-1.7,-8.1,-4.6,'way','S:-2.1:.7 N:-2.1:.7')
c='cellar'
r(c,'lab','The laboratory',-3.6,2.4,-5.5,.5,'members','S:-2.7:1.0:chain','',[(-.6,-2.2,2.0,.8,.85,'marble'),(-3.2,-2.2,.6,2.6,.9,'wood'),(1.0,-4.95,2.4,.8,.9,'stair')],'./?room=lab')
r(c,'steps','',-3.3,-2.1,-7.0,-5.5,'stairs','N:-2.7:1 S:-2.7:1')
r(c,'tunnels','Atticus’s tunnels',-10.4,-5.4,-10.0,-5.0,'soon','E:-7.5:1 W:-7.5:1.4:open','',[(-7.9,-5.4,2.8,.7,.85,'wood'),(-7.9,-9.6,1.9,.7,.5,'red')],'./?room=tunnels')
r(c,'vaultway','',-5.3,-2.1,-8.0,-7.0,'way','N:-2.7:1 W:-7.5:1')
r(c,'dark','',-11.8,-10.5,-17.5,-6.8,'way','E:-7.5:1.3:open')
r(c,'refuge','Archway Street office',10,13.8,3.5,7.9,'private','','',[(11.9,5.7,1.4,.7,.78,'wood')],'./?room=refuge')
r(c,'dungeon','The dungeon',-16.9,-10.9,-3.7,2.3,'idea')
r(c,'dstair','',-15.5,-10.9,2.5,3.6,'idea')
r(c,'servfoot','',0,1.7,-7.9,-5.9,'stairs','S:.85:.8 E:-6.8:.8')
r(c,'wash','The washroom',0,5.0,-11.6,-8.1,'planned','N:.85:.8 W:-9.8:.8')
r(c,'canning','The canning kitchen',-5.2,-.2,-12.0,-8.15,'planned','E:-9.8:.8')
r(c,'rootcellar','The root cellar',1.9,4.2,-7.9,-5.7,'planned','W:-6.8:.8')
r(c,'occult','Behind the chained case',-17.2,-12.6,-8.5,-3.9,'secret','N:-14.95:1.0:secret','',[(-14.9,-8.1,1.8,.6,1.0,'wood')],'./?room=occult')
json.dump({'note':'The whole house to scale, in metres: x runs east, y runs north, the street is to the north. Room sizes and door places are the ones the rooms are built to (tools/room3d_<room>.py, parlor_bake.py, hall_bake.py); the passages between them are worked out here. Read by assets/house-plan/plan.js.',
 'floors':[['cellar','Below'],['ground','Ground floor'],['upstairs','Upstairs'],['attic','Attic and tower'],['roof','Roof']],'rooms':R},open(OUT,'w'),ensure_ascii=False,separators=(',',':'))
# overlaps
for i,p in enumerate(R):
    for q in R[i+1:]:
        if p['floor']==q['floor']:
            a_,b_=p['box'],q['box']; ox=min(a_[2],b_[2])-max(a_[0],b_[0]); oy=min(a_[3],b_[3])-max(a_[1],b_[1])
            if ox>.01 and oy>.01: print('OVERLAP',p['id'],q['id'],round(ox,2),round(oy,2))
