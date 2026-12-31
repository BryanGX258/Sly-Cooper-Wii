#include <cstdio>
#include <cstdint>
#include <algorithm>
#include <memory>
#include <array>
#include <cstring>
#include <vector>
#include "audio_linux.h"
extern IXAudio2* s_xaudio2;
extern void SetMasterVolume(float);
extern "C" {
#include <mpeg2.h>
int movie_pack(uint32_t*,uint8_t* const*,unsigned,unsigned);
int movie_begin(void);
void movie_end(void);
int movie_draw(uint8_t* const*,unsigned,unsigned);
}
namespace {
struct Source {
 FILE* fp{};
 explicit Source(const char* name):fp(name&&*name?std::fopen(name,"rb"):nullptr){}
 ~Source(){if(fp)std::fclose(fp);}
 Source(const Source&)=delete;
 bool read(void* p,unsigned count){return fp&&std::fread(p,1,count,fp)==count;}
};
uint32_t le32(const uint8_t* p){return p[0]|(p[1]<<8)|(p[2]<<16)|(uint32_t(p[3])<<24);}
struct Track {
 Source wav;
 IXAudio2SourceVoice* voice=nullptr;
 std::array<std::vector<uint8_t>,4> blocks;
 uint32_t left=0,rate=0,next=0;
 bool started=false;
 explicit Track(const char* path):wav(path){
  uint8_t b[16]{};
  if(!s_xaudio2||!wav.read(b,12)||memcmp(b,"RIFF",4)||memcmp(b+8,"WAVE",4))return;
  while(wav.read(b,8)){
   uint32_t size=le32(b+4);
   if(!memcmp(b,"fmt ",4)){
    if(size<16||!wav.read(b,16)||le32(b)!=0x20001||b[14]!=16)return;
    rate=le32(b+4);size-=16;
   }else if(!memcmp(b,"data",4)){left=size;break;}
   if(size>0x7ffffffe||fseek(wav.fp,(size+1)&~1u,SEEK_CUR))return;
  }
  if((rate!=44100&&rate!=48000)||!left||left%4)return;
  WAVEFORMATEX fmt{};
  fmt.wFormatTag=WAVE_FORMAT_PCM;fmt.nChannels=2;fmt.wBitsPerSample=16;
  fmt.nSamplesPerSec=rate;fmt.nBlockAlign=4;fmt.nAvgBytesPerSec=4*rate;
  if(SUCCEEDED(s_xaudio2->CreateSourceVoice(&voice,&fmt)))pump();
 }
 ~Track(){if(voice){voice->Stop();voice->DestroyVoice();}}
 void pump(){
  if(!voice)return;
  XAUDIO2_VOICE_STATE s{};voice->GetState(&s);
  for(unsigned i=s.BuffersQueued;i<blocks.size()&&left;i++){
   auto& b=blocks[next++%blocks.size()];b.resize(std::min(left,32768u));
   if(!wav.read(b.data(),b.size())){left=0;return;}
   for(unsigned j=0;j<b.size();j+=2)std::swap(b[j],b[j+1]);
   left-=b.size();
   XAUDIO2_BUFFER desc{};desc.pAudioData=b.data();desc.AudioBytes=b.size();desc.Flags=left?0:XAUDIO2_END_OF_STREAM;
   if(FAILED(voice->SubmitSourceBuffer(&desc))){left=0;return;}
  }
 }
 void play(){if(voice)started=SUCCEEDED(voice->Start());}
 double time(){
  if(!started)return -1;
  XAUDIO2_VOICE_STATE s{};voice->GetState(&s);
  if(!s.BuffersQueued&&!left)return -1;
  return double(s.SamplesPlayed)/rate;
 }
};
struct Decoder {
 mpeg2dec_t *decoder=mpeg2_init();
 ~Decoder(){if(decoder)mpeg2_close(decoder);}
};
bool valid(const mpeg2_sequence_t* seq){return seq&&seq->width==640&&seq->height==480&&seq->chroma_width==320&&seq->chroma_height==240;}
}
int WiiProbeMovie(uint8_t* start,uint32_t bytes){
 Decoder d;if(!d.decoder)return -1;
 auto *info=mpeg2_info(d.decoder);
 mpeg2_buffer(d.decoder,start,start+bytes);
 int pictures=0;
 std::vector<uint32_t> pixels(640*480/2);
 for(;;){
  auto state=mpeg2_parse(d.decoder);
  if(state==STATE_BUFFER)return pictures;
  if(state==STATE_INVALID)return -2;
  if((state==STATE_SLICE||state==STATE_END)&&info->display_fbuf){
   if(!valid(info->sequence)||!movie_pack(pixels.data(),info->display_fbuf->buf,640,480))return -3;
   if(++pictures>=5)return pictures;
  }
 }
}
bool WiiPlayMovie(const char* video,const char* audio,bool(*skip)(),float volume){
 Source data(video);
 if(!data.fp)return false;
 Decoder d;if(!d.decoder||!movie_begin())return false;
 struct Finish {~Finish(){movie_end();}} finish;
 Track track(audio);auto *info=mpeg2_info(d.decoder);
 std::vector<uint8_t> chunk(65536);
 using Clock=std::chrono::steady_clock;
 auto origin=Clock::now();double target=0;
 bool playing=false,eof=false,stopped=false;
 while(!(stopped=skip())){
  track.pump();
  auto state=mpeg2_parse(d.decoder);
  if(state==STATE_BUFFER){
   if(eof)break;
   auto n=fread(chunk.data(),1,chunk.size(),data.fp);
   if(!n){if(ferror(data.fp))return false;eof=true;chunk[0]=chunk[1]=0;chunk[2]=1;chunk[3]=0xb7;n=4;}
   mpeg2_buffer(d.decoder,chunk.data(),chunk.data()+n);
  }else if(state==STATE_INVALID)return false;
  else if((state==STATE_SLICE||state==STATE_END||state==STATE_INVALID_END)&&info->display_fbuf){
   auto seq=info->sequence;
   if(!valid(seq))return false;
   if(!playing){origin=Clock::now();SetMasterVolume(volume);track.play();playing=true;}
   double dt=seq->frame_period?seq->frame_period/27000000.0:1001./30000.;
   auto now=[&](){double t=track.time();return t>=0?t:std::chrono::duration<double>(Clock::now()-origin).count();};
   while(now()+.001<target){if(skip())return true;track.pump();usleep(1500);}
   if(now()-target<dt*1.5&&!movie_draw(info->display_fbuf->buf,640,480))return false;
   target+=dt;
  }
 }
 while(!stopped&&playing&&!skip()&&track.time()>=0){track.pump();usleep(3000);}
 return playing||stopped;
}
