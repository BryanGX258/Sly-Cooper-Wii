#pragma once
#include <chrono>
#include <mutex>
#include <unistd.h>
#include <cstdlib>
#include <cstdint>
#define s8 OGC_int8
#define s64 OGC_int64
#define u64 OGC_uint64
#define BOOL OGC_BOOL
#include <ogc/lwp.h>
#include <ogc/mutex.h>
#include <ogc/cond.h>
#include <ogc/audio.h>
#include <ogc/cache.h>
#include <ogc/semaphore.h>
#undef s8
#undef s64
#undef u64
#undef BOOL
namespace wii {
template<bool recursive> class Lock {
 public:
 mutex_t handle{};
 Lock(){if(LWP_MutexInit(&handle,recursive)!=0)std::abort();}
 Lock(const Lock&)=delete;
 ~Lock(){LWP_MutexDestroy(handle);}
 void lock(){LWP_MutexLock(handle);}
 void unlock(){LWP_MutexUnlock(handle);}
 bool try_lock(){return LWP_MutexTryLock(handle)==0;}
};
using mutex=Lock<false>;
using recursive_mutex=Lock<true>;
class condition_variable {
 cond_t cv{};
 public:
 condition_variable(){if(LWP_CondInit(&cv))std::abort();}
 ~condition_variable(){LWP_CondDestroy(cv);}
 template<class L,class F> void wait(L& lock,F f){while(!f())LWP_CondWait(cv,lock.mutex()->handle);}
 void notify_one(){LWP_CondSignal(cv);}
};
class thread {
 lwp_t id=LWP_THREAD_NULL;
 static void* run(void* arg){reinterpret_cast<void(*)()>(arg)();return nullptr;}
 public:
 thread()=default;
 thread(const thread&)=delete;
 thread& operator=(thread&& obj){if(joinable())std::abort();id=obj.id;obj.id=LWP_THREAD_NULL;return *this;}
 explicit thread(void(*fn)()){
  if(LWP_CreateThread(&id,run,reinterpret_cast<void*>(fn),nullptr,65536,75))std::abort();
 }
 bool joinable() const {return id!=LWP_THREAD_NULL;}
 void join(){if(joinable()){LWP_JoinThread(id,nullptr);id=LWP_THREAD_NULL;}}
};
template<class D>void sleep_for(D dt){
 auto us=std::chrono::duration_cast<std::chrono::microseconds>(dt).count();
 if(us>0)usleep(us);
}
template<typename T>void le(T& value,const void *data){
 auto bytes=reinterpret_cast<const uint8_t*>(data);
 auto p=reinterpret_cast<uint8_t*>(&value);
 for(unsigned i=0;i<sizeof(T);i++)p[sizeof(T)-i-1]=bytes[i];
}
}
