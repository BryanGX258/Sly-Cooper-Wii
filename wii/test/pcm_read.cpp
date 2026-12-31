// Host regression for every extracted file. Run from wii/engine/out.
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <vector>
#include <algorithm>
#include <cassert>
namespace wii {
 template<class T>void le(T& x,const void* p){std::memcpy(&x,p,sizeof x);}
}
struct SoundWaveFormat{
 uint16_t formatTag=1,channels=0;
 uint32_t samplesPerSec=0,avgBytesPerSec=0;
 uint16_t blockAlign=0,bitsPerSample=0;
};
constexpr unsigned XAUDIO2_MAX_AUDIO_CHANNELS=64,XAUDIO2_MIN_SAMPLE_RATE=1000,XAUDIO2_MAX_SAMPLE_RATE=200000;
#include "../engine/pcm.inc"
int main(){
 size_t files=0,odd=0;uint64_t amount=0;
 std::vector<uint8_t> data;
 for(auto& f:std::filesystem::recursive_directory_iterator("../../disc/runtime")){
  if(f.path().extension()!=".wav")continue;
  std::ifstream in(f.path(),std::ios::binary);
  SoundWaveFormat format;
  int r=WiiReadPcm16(in,format,data);
  assert(r==1&&data.size()+44==f.file_size());
  assert(format.bitsPerSample==16&&format.formatTag==1);
  in.clear();in.seekg(44);
  unsigned char buf[8192];size_t off=0;
  while(off<data.size()){
   const size_t size=std::min(sizeof buf,data.size()-off);
   in.read(reinterpret_cast<char*>(buf),size);
   assert(in.gcount()==size);
   for(size_t i=0;i<size;i++)assert(buf[i]==data[off+(i^1)]);
   off+=size;
  }
  ++files;odd+=data.size()%4!=0;amount+=off;
 }
 assert(files>0);
 std::printf("%zu PCM files, %zu odd sample counts, %llu bytes compared\n",files,odd,(unsigned long long)amount);
}
