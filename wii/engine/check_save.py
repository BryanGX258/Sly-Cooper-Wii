"""Exercise only save publication and recovery in a disposable Windows directory."""
from pathlib import Path
import os, subprocess, tempfile
here=Path(__file__).resolve().parent
src=(here/'out/Sly1-Release/save.cpp').read_text(encoding='utf-8-sig')
zig=Path(os.environ['ZIG']).resolve()
def piece(start,stop):
 a=src.index(start)
 return src[a:src.index(stop,a)+len(stop)]+'\n'
code='''#include <cstdint>
#include <filesystem>
#include <vector>
#include <fstream>
#include <cassert>
#include <cstring>
#include <iostream>
'''
code+=piece('constexpr char kSaveMagic','kSettingsVersion = 15;')+piece('struct SaveFileHeader','};')+piece('struct SettingsFileHeader','};')
code+=piece('uint32_t SaveChecksum(','\n}')+piece('namespace wii_save {','\n}\n}')
code+=r'''
using namespace wii_save;
void emit(const fs::path& f, bool settings, int n){
 SaveFileHeader h{};
 std::memcpy(h.magic,settings?kSettingsMagic:kSaveMagic,8);
 h.version=settings?kSettingsVersion:kSaveVersion;
 h.payloadSize=sizeof n;h.checksum=SaveChecksum(&n,sizeof n);
 std::ofstream out(f,std::ios::binary);
 out.write((const char*)&h,sizeof h).write((const char*)&n,sizeof n);
 assert(out.good());
}
int get(const fs::path& f){
 int value=-1;
 std::ifstream in(f,std::ios::binary);
 in.seekg(sizeof(SaveFileHeader));in.read((char*)&value,sizeof value);
 assert(in.good());return value;
}
int main(){
 for(bool settings : {false,true}){
  fs::path p="test.dat",tmp="test.tmp",b=backup(p);
  for(int i=1;i<=3;i++){
   emit(tmp,settings,i);assert(publish(tmp,p,settings));
   assert(verified(p,settings)&&get(p)==i);
   if(i>1)assert(verified(b,settings)&&get(b)==i-1);
  }
  emit(tmp,!settings,99);
  assert(!publish(tmp,p,settings)&&get(p)==3);
  std::ofstream(tmp,std::ios::binary)<<"partial";
  assert(!publish(tmp,p,settings)&&get(p)==3);
  fs::remove(p);assert(get(readable(p,settings))==2 && fs::exists(p));
  emit(tmp,settings,4);assert(publish(tmp,p,settings));
  std::ofstream(p,std::ios::binary)<<"damaged";
  assert(readable(p,settings)==b&&get(b)==2);
  assert(eraseSlot(p)&&!fs::exists(b)&&!fs::exists(p));
 }
 std::cout<<"OK: both headers, 3 updates, invalid temporary files, recovery, erase\n";
}
'''
env=os.environ.copy()
env['ZIG_GLOBAL_CACHE_DIR']=str(here.parent/'disc/build/cache')
with tempfile.TemporaryDirectory(prefix='save-test-',dir=here/'out') as td:
 t=Path(td)
 (t/'verify.cpp').write_text(code)
 subprocess.run([zig,'c++','-std=c++20','-O0','-UNDEBUG','verify.cpp','-o','verify.exe'],cwd=t,env=env,check=True)
 subprocess.run([t/'verify.exe'],cwd=t,check=True)

