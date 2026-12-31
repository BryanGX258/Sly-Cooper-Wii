#include <cstddef>
#include <cstdlib>
#include <new>
extern "C" void* wii_alloc(size_t);
extern "C" void wii_free(void*);
void* operator new(size_t n){if(void* p=wii_alloc(n))return p;throw std::bad_alloc();}
void* operator new[](size_t n){return ::operator new(n);}
void operator delete(void* p) noexcept{wii_free(p);}
void operator delete[](void* p) noexcept{wii_free(p);}
void operator delete(void* p,size_t) noexcept{wii_free(p);}
void operator delete[](void* p,size_t) noexcept{wii_free(p);}
void* operator new(size_t n,const std::nothrow_t&) noexcept{return wii_alloc(n);}
void* operator new[](size_t n,const std::nothrow_t&) noexcept{return wii_alloc(n);}
void operator delete(void* p,const std::nothrow_t&) noexcept{wii_free(p);}
void operator delete[](void* p,const std::nothrow_t&) noexcept{wii_free(p);}

