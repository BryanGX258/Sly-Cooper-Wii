// Index-only GX display lists. The vertex pages are bound and flushed by
// cane_indexed just as for the FIFO path. A list contains no array addresses,
// material state or vertex attributes, so a relight does not invalidate it.
#include <stdint.h>
extern void* wii_bake_alloc(unsigned);
extern void wii_free(void*);

enum {
 INDEX_LIST_SLOTS=2048,
 INDEX_LIST_PAGES=10,
 INDEX_LIST_PAGE_BYTES=128*1024,
 INDEX_LIST_BUILD_BYTES=64*1024
};
typedef struct {
 const u16* indices;
 unsigned range;
 u32* commands;
} IndexList;
static IndexList* indexLists;
static u8* indexPages[INDEX_LIST_PAGES];
static unsigned indexPage,indexUsed,indexBudget;
static int indexAllocFailed;

// Call only after the vertex-page fence. Never evict or overwrite an
// individual display list while the GPU might still be consuming it.
void cane_reset_lists(int release){
 indexPage=indexUsed=indexBudget=0;
 indexAllocFailed=0;
 if(release){
  for(unsigned i=0;i<INDEX_LIST_PAGES;i++){
   if(indexPages[i])wii_free(indexPages[i]);
   indexPages[i]=NULL;
  }
  if(indexLists)wii_free(indexLists);
  indexLists=NULL;
 }else if(indexLists)memset(indexLists,0,INDEX_LIST_SLOTS*sizeof(IndexList));
}
static void begin_index_lists(void){
 indexBudget=INDEX_LIST_BUILD_BYTES;
}
static u32* reserve_index_list(unsigned bytes){
 if(indexAllocFailed||bytes>indexBudget)return NULL;
 unsigned page=indexPage,offset=indexUsed;
 if(offset+bytes>INDEX_LIST_PAGE_BYTES){++page;offset=0;}
 if(page>=INDEX_LIST_PAGES)return NULL;
 if(!indexPages[page]){
  indexPages[page]=(u8*)wii_bake_alloc(INDEX_LIST_PAGE_BYTES);
  if(!indexPages[page]){indexAllocFailed=1;return NULL;}
 }
 indexBudget-=bytes;
 indexPage=page;indexUsed=offset+bytes;
 return (u32*)(indexPages[page]+offset);
}

// ReadWiiSubglob validates the indices at load time. They remain unchanged
// until world teardown. Include the offset and count for subranges and for
// shared geometry submitted with different page-relative vertex offsets.
static int emit_index_list(const u16* ix,unsigned start,unsigned n){
 if(!ix||!n||n>(INDEX_LIST_BUILD_BYTES-4)/8||start>65535u)return 0;
 if(!indexLists){
  if(indexAllocFailed||!indexBudget)return 0;
  indexLists=(IndexList*)wii_bake_alloc(INDEX_LIST_SLOTS*sizeof(IndexList));
  if(!indexLists){indexAllocFailed=1;return 0;}
  memset(indexLists,0,INDEX_LIST_SLOTS*sizeof(IndexList));
 }
 const unsigned range=(start<<16)|n;
 unsigned slot=(((u32)(uintptr_t)ix^range)*2654435761u)>>21;
 for(unsigned probe=0;probe<6;probe++,slot++){
  IndexList* item=&indexLists[slot&(INDEX_LIST_SLOTS-1)];
  if(!item->indices){
   // Wait for reuse. A one-off draw only pays for the normal FIFO path.
   item->indices=ix;item->range=range;
   return 0;
  }
  if(item->indices!=ix||item->range!=range)continue;
  const unsigned bytes=(4u+n*8u+31u)&~31u;
  if(!item->commands){
   u32* list=reserve_index_list(bytes);
   if(!list)return 0;
   // Broadway is big endian. One leading GX_NOP aligns the vertex stream
   // after the three-byte primitive header. Trailing NOPs complete 32 bytes.
   u32* dst=list;
   *dst++=((GX_TRIANGLES|2u)<<16)|n;
   for(unsigned i=0;i<n;i++){
    const u32 v=(start+ix[i])*0x10001u;
    *dst++=v;*dst++=v;
   }
   while(dst<list+bytes/4)*dst++=0;
   DCStoreRange(list,bytes);
   item->commands=list;
  }
  GX_CallDispList(item->commands,bytes);
  return 1;
 }
 return 0;
}
