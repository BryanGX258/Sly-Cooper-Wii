"""Decode every video to a null sink. Never transcode or overwrite source media."""
import json,sys,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
here=Path(__file__).resolve().parent
videos=sorted((here/'runtime/Cutscenes').glob('*.m2v'))
def run(p):
 cmd=[sys.argv[1],'-nostdin','-v','error','-xerror','-threads','2','-i',str(p),'-progress','pipe:1','-nostats','-f','null','-']
 r=subprocess.run(cmd,capture_output=True,text=True)
 vals=dict(line.split('=',1) for line in r.stdout.splitlines() if '=' in line)
 return dict(name=p.name,decoded=int(vals.get('frame',0)),result=r.returncode,detail=r.stderr[:255])
with ThreadPoolExecutor(3) as jobs:result=list(jobs.map(run,videos))
(here/'mpeg-tests.json').write_text(json.dumps(result,indent=2))
print(len(result),sum(v['decoded'] for v in result),'frames',[(v['name'],v['detail'][:115]) for v in result if v['result']])

