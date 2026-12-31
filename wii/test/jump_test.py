"""QA jump fixture. Coordinates are collision coordinates. Input after spawn is by JOY only."""
import argparse,struct,subprocess,re
from check_levels import out,here,program
p=argparse.ArgumentParser()
p.add_argument("name")
p.add_argument("args",nargs=7,type=int,metavar="x/y/z/angle_rad_x10000/runup_frames/boost_ms/warp")
p.add_argument("--frames",type=int,default=92)
p.add_argument("--level",type=int,default=257)
p.add_argument('--at-y',type=int,default=0,help='First jump when the running actor crosses this Y, independent of the frame rate.')
p.add_argument('--clean',action='store_true')
p.add_argument('--turn',type=int,nargs=2,default=(0,0))
a=p.parse_args()
assert re.fullmatch('[A-Za-z0-9_-]+',a.name)
raw=program([a.level],a.frames,0x1242)
off=raw.index(bytes.fromhex('71616c76526f75746573776969000102'))+9*4
dol=out/(a.name+'-qa.dol')
with dol.open('xb') as f:f.write(raw[:off]+struct.pack('>12i',*a.args,0,int(a.clean),*a.turn,a.at_y)+raw[off+48:])
subprocess.run(['pwsh','-NoProfile','-File',str(here/'run.ps1'),'-Name',a.name,'-InputFile',str(dol),'-OnlyXFB','-Seconds','58','-MaxFrames',str(a.frames-2),'-Fast','-AllowSave','-IdleSeconds','7'],check=True)
