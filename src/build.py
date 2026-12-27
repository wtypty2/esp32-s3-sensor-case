from pathlib import Path
from itertools import combinations
import struct
import manifold3d as m
M=m.Manifold
root=Path(__file__).resolve().parents[1]
import argparse
cli=argparse.ArgumentParser()
cli.add_argument('--pulse',action='store_true')
cli.add_argument('--leak',action='store_true')
opt=cli.parse_args()
variant={(False,False):'basic',(True,True):'full',(True,False):'pulse-only',(False,True):'leak-only'}[opt.pulse,opt.leak]
out=root/'print'/variant
assets=root/'assembly'/variant
for folder in (out,assets): folder.mkdir(exist_ok=True,parents=True)
def B(x,y,z,w,d,h):
    return M.cube((w,d,h)).translate((x,y,z))
def C(x,y,z,d,h,axis='z'):
    return M.cylinder(h,d/2,quality=40).rotate({'z':(0,0,0),'x':(0,90,0),'y':(-90,0,0)}[axis]).translate((x,y,z))
def rounded(t,z,h):
    return M.batch_hull([C(x,y,z,10-2*t,h) for x in (5,93) for y in (5,93)])
def U(*args): return M.batch_boolean(list(args),m.OpType.Add)
def write(path,obj):
    assert obj.status()==m.Error.NoError
    mesh=obj.to_mesh()
    with path.open('wb') as f:
        f.write(bytes(80)+struct.pack('<I',len(mesh.tri_verts)))
        for a,b,c in mesh.tri_verts:
            import math
            A,D,E=[tuple(map(float,mesh.vert_properties[k])) for k in (a,b,c)]
            u=[x-y for x,y in zip(D,A)]
            v=[x-y for x,y in zip(E,A)]
            w=[u[j-2]*v[j-1]-u[j-1]*v[j-2] for j in range(3)]
            f.write(struct.pack('<12fH',*(x/math.hypot(*w) for x in w),*mesh.vert_properties[a],*mesh.vert_properties[b],*mesh.vert_properties[c],0))
parts={}
def put(name,*solids): parts[name]=U(*solids)
H=62
t=1.35
Z=H-t
base=rounded(0,0,Z)-rounded(t,t,H)
lid=rounded(0,Z,t)
board=B(7.95,7.95,11,82.1,82.1,1.6)
# Wrap each corner through matching lid and front/rear wall slots.
for x in (12,86):
 for y in (4,94):
    lid-=B(x-2,y-1,-1,4,2,70)
    base-=B(x-2,-1 if y==4 else 95,54,4,4,2)
# Forked standoffs: cable tie passes horizontally below the PCB hole.
for x in (10.9,87.1):
 for y in (10.9,87.1):
    base+=B(x-3.2,y-3.2,1,6.4,6.4,10)
    base-=B(x-1.6,y-4,6,3.2,8,2)
    base-=B(x-1.6,y-1.6,7,3.2,3.2,5)
    board-=C(x,y,10,3,4)
for y in ((16,42,56,72) if opt.leak else (16,42)):base+=B(22,y,1,46,1.3,3)
base-=M.batch_hull([C(x,-1,z,4,5,'y') for x in (36,62) for z in (17,35)])
base-=C(-1,65,39,10.8,5,'x')
if opt.leak: base-=C(-1,14,47,8,5,'x')
for y in (26,30,34,38):base-=B(95,y,30,5,2,11)
for x in (32,35,38,41,44):base-=C(x,95,33.5,2,5,'y')
put('S3-base',board,B(15,11,12.6,4,76,10),B(79,11,12.6,4,76,10),B(21,9,12.6,9,80,11),B(68,9,12.6,9,80,11),B(64,9,12.6,10,12,11))
put('ESP32-S3',B(35,21,22,28,71,1.6),B(36,25,12.6,3,60,9.4),B(59,25,12.6,3,60,9.4),B(39,66,23.6,20,21,3),B(38,20,23.6,9,8,3),B(51,20,23.6,9,8,3))
put('USB-C',B(48.5,-8,21,14,28,8))
put('TF',B(22,17.7,1.7,46,24,5.5),B(6,24,2,16,15,4))
if opt.leak: put('LM393',B(26,57.6,1.7,32,14,6),B(10,60,2,16,9,4),B(58,61,2,14,6,4))
put('GY271',B(73,55,1.7,14.8,13.5,5),B(74,40,2,11,15,4))
put('headers',B(20,14,23.6,9,70,11),B(69,14,23.6,8,70,11))
put('wire-looms',B(22,17,34.6,5,39,6),B(70,18,34.6,6,59,6),B(27,47,35,43,5,5))
# Local guides and holes in the lid
def hole(x,y,d):return C(x,y,54,d,12)
lcd=B(31.25,57.2,57.45,35.5,33.6,1.2)
for x in (33.75,64.25):
 for y in (59.7,88.3):
    lid+=C(x,y,58.65,5,2.5)
lid-=B(33,65.5,59,32,17,5)
put('OLED',lcd,B(31.75,62.5,58.65,34.5,23,1.4),B(43,86,41,12,4,16.45))
for x in (16,82):
    lid-=hole(x,82,3)
    for dx in (-9,7.5):
        lid+=B(x+dx,78,57.4,1.5,8,4)
    for y in (73.5,89.5):lid+=B(x-3,y,58,6,1,3)
    put('MIC-'+str(x),C(x,82,58,14,2.1),B(x-6,77,42,3,10,16),B(x+3,77,42,3,10,16))
lid-=hole(83,53,8.5)
put('HW040',B(71,40,45,24,26,2),B(76,46,47,14,14,11),C(83,53,58,7,7),C(83,53,65,16,15),B(75,23,45,13,17,4))
# IR: connector toward +X, optical offset follows board rotation
lid-=hole(10,20,11)
ir=B(3,10,54,20,20,1.6)
for x in (5.4,20.6):
 for y in (12.4,27.6):
    lid+=C(x,y,55.6,4.8,6)
put('IR940',ir,C(10,20,55.6,9,7),B(23,16,54,17,8,4))
# sensor and six-pin plug both face +Z
lid-=B(3.8,44,59,14.4,15,5)
ap=B(3.5,36,35,15,21,1.6)
plug=B(3.5,36,36.6,15,3.5,17)
bend=B(3.5,34,53.6,15,6,6)
put('APDS9960',ap,B(8,46,36.6,6,6,2),plug,bend)
for x in (2,18.8):
 for y in (36,52):lid+=B(x,y,35,1.2,5,26)
# Keep both PCB holes unobstructed. Cross slots for one strap.
for x in (2,18.8):
 lid-=B(x-.2,53,38,1.6,3,2)
 lid+=B(3 if x==2 else 17.4,52,36.9,1.6,1,24)

if opt.pulse:
 lid-=hole(85,19,12)
 put('pulse',C(85,19,58.8,16,1.6),C(85,19,60.4,8,1.6),B(81,27,55,8,17,4))
# Rear wall, antenna faces +Y. Edge stops and upper cable exit.
put('LD2402',B(66,93,34,20,3,20),B(70,91,54,12,4,5))
for x in (64,86.5): base+=B(x,91,33,1.5,6,22)
for x in (66,83): base+=B(x,91,32,3,6,1.5)
put('PIR',C(-6,65,39,10,9,'x'),B(3,60,38,25,10,2),B(28,61,37,17,8,4))
put('AHT20-BMP280',B(94,25,28,1.6,15,15),B(90,28,31,4,8,8),B(79,26,30,11,3,11))
put('buzzer',B(30,85,26.9,32.3,1.6,13.2),C(37,86.6,33.5,12,9.5,'y'),B(62.3,85,29,16,4,8))
if opt.leak:
 put('leak',B(24,8,62.5,50,40,1.6),B(46,1,62.5,6,7,2))
 put('leak-lead',B(47,-6,62.5,4,7,2),B(-6,-6,62.5,53,3,2),B(-6,-5,36,3,3,26.5),B(-6,-2,36,3,17,3),B(-6,12,39,3,4,9),B(-3,12,46,18,4,2))
 # water curb and front drip lip
 for x in (22.9,74.4): lid+=B(x,0,61.6,1,49.5,3.2)
 lid+=B(22.9,48.5,61.6,52.5,1,3.2)
 lid+=B(23,-1.8,60.65,52,2,1.35)
 # divert runoff away from front connector
 lid+=B(31,0.5,61.6,44,1.2,3.2)-B(45,0,62,8,2,4)
# lower modules: split rails and end stops, cable exits open
for x,y,w,d in [(22,17.7,46,24),(26,57.6,32,14),(73,55,14.8,13.5)]:
 if x==26 and not opt.leak: continue
 for b in (y-1.5,y+d+.5):
    if x==73 and b<55:continue
    for a in (x+1,x+w-6):base+=B(a,b,1,5,1,3)
base+=B(88.3,58,1,1,8,3)
base+=B(71.5,56,1,1,4,3)
for x in (20.5,68.5):base+=B(x,18,1,1,5,3)
for x in ((24.5,58.5) if opt.leak else ()):base+=B(x,58,1,1,2,3)
# PIR slide rails and tie
for y in (58.5,70.5):base+=B(1,y,36,6,1,6)
for z in (36.5,40.5):base+=B(3.6,59,z,3.6,12,1)

# pressure board, buzzer rear spacers
for z in (26.5,43.5):base+=B(93,25,z,4,15,1)
for x in (29.5,43.5):base+=B(x,92.6,30,1.5,5,7)
for z in (26,40):base+=B(33,92.6,z,8,5,1.2)
# wire tie bridges, outer lanes below board
def bridge(x,y,z):
 return U(B(x,y,z,3,7,1.3),B(x,y,z,3,1.3,4.5),B(x,y+5.7,z,3,1.3,4.5))
for x,y in [(31,45),(63,73),(16,48)]:
 base+=bridge(x,y,1).rotate((180,0,0)).translate((0,2*y+7,6.5))
# lid underside


if opt.pulse:
 for x in (75.5,93.5):lid+=B(x,16,58,1,6,3)
 lid+=B(82,9.5,58,6,1,3)
for x in (72,92):
 for y in (42,60):lid+=B(x,y,47.5,2,4,14)
for x in (69.5,95.5):lid+=B(x,47,45,1,12,16)

# Two internal tie anchors alongside the buzzer board.
for x in (24,65):
    base+=bridge(x,27,0).rotate((90,0,0)).translate((0,97,0))
# Tie anchors beside the display, bonded pads replace drillings.
for x in (26,69):
    lid+=bridge(x,68,56.6)
# Four TF slots, straps across board clear of the card entry.
for x in (45,57):
 for y in (14,45): base-=B(x-1.8,y-1,-1,3.6,2,4)
# Pass a strap around the encoder backer and through both side guides.
for x in (69.5,95.5): lid-=B(x-.2,51,49,1.4,4,2)
for x in (64,86.5): base-=B(x-.2,91.8,41,2,2,4)
# Separate HW040 backer, glue only on insulated edge pads.
pad=B(69.5,47,41,27,12,1.8)
for x in (69.5,95): pad+=B(x,47,42.5,1.5,12,2.5)
for x in (73,93): pad-=B(x-1,51,40,2,4,4)
put('HW040-pad',pad)
write(out/'HW040-pad.stl',pad.translate((-69.5,-47,-41)))
assert len(base.decompose())==len(lid.decompose())==1
parts['bottom']=base
parts['top']=lid
for a,b in combinations(parts,2):
    v=(parts[a]^parts[b]).volume()
    assert v<0.0001,(a,b,v)
for name,obj in parts.items():
    write(assets/(name+'.stl'),obj)
print('volumes',base.volume()/1000,lid.volume()/1000,(base.volume()+lid.volume())/1000)
print('shell components',len(base.decompose()),len(lid.decompose()))
write(out/'bottom.stl',base)
write(out/'top.stl',lid.rotate((180,0,0)).translate((0,98,64.8)))








