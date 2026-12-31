from make import *
import collections
ldflags=['-mrvl','-mcpu=750','-meabi','-mhard-float','-Wl,--gc-sections','-L'+str(sdk/'libogc/lib/wii')]
lib=['-lwiiuse','-lbte','-logc','-lm']
def link(objects,name):
 output=name+'.elf'
 cmd=[cc,*ldflags,'-Wl,-Map='+name+'.map',*objects,*lib,'-o',output]
 r=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 msg=r.stdout.decode('utf8','replace')
 Path(name+'.log').write_text(msg,encoding='utf8')
 if r.returncode:
  missing=set(re.findall(r"undefined reference to [`'](.+?)'",msg))
  Path(name+'.unresolved').write_text('\n'.join(sorted(missing)))
  refs=collections.defaultdict(set)
  for fn,symbol in re.findall(r"([\w.]+\.cpp):[^\n]*undefined reference to [`'](.+?)'",msg):
   refs[fn].add(symbol)
  Path(name+'.json').write_text(json.dumps(dict(linked=False,objects=len(objects),symbols=sorted(missing),
   sources={k:sorted(v) for k,v in sorted(refs.items())}),indent=2))
  print('unresolved',len(missing))
  print('\n'.join(sorted(missing)[:17]))
  print('\n'.join(msg.splitlines()[:3]))
  print('\n'.join(msg.splitlines()[-3:]))
  sys.exit(1)
 Path(name+'.unresolved').write_text('')
 subprocess.run([sdk/'devkitPPC/bin/powerpc-eabi-size.exe',output],check=True)
 subprocess.run([sdk/'tools/bin/elf2dol.exe',output,name+'.dol'],check=True)
 Path(name+'.json').write_text(json.dumps(dict(linked=True,objects=len(objects),bytes=Path(name+'.dol').stat().st_size),indent=2))
if __name__=='__main__':link(sorted('objects/'+s+'.o' for s in all_names()),'game')
