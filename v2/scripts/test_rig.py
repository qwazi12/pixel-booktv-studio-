import sys; sys.path.insert(0, sys.argv[1])
from PIL import Image
from rig import *
tiles=[]
for f in range(8): tiles.append(side_char('seldon', walk_pose(f/8))[0])
for f in range(8): tiles.append(side_char('settler1', walk_pose(f/8, carry=True), carry=True)[0])
for f in range(8): tiles.append(front_walk('day', f/8, cape_dx=2*math.sin(f/8*6.28))[0])
tiles += [front_char('dawn')[0], front_char('dusk')[0], front_char('off1', point=60)[0], front_char('off2')[0], front_char('off3', blink=True)[0], side_char('seldon', idle_pose(0))[0], side_char('settler2', walk_pose(0.25))[0], front_char('day', seated=True)[0]]
cw=max(t.width for t in tiles); ch=max(t.height for t in tiles)
sheet=Image.new('RGBA',(8*cw,4*ch),(70,80,100,255))
for i,t in enumerate(tiles): sheet.alpha_composite(t,((i%8)*cw,(i//8)*ch))
sheet=sheet.resize((sheet.width*3,sheet.height*3),Image.NEAREST); sheet.save(sys.argv[2]); print(sheet.size)
