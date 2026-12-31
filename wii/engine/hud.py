"""Lower ProjectCane HUD primitives to GX. Apply after the video and window patches."""
import re,hashlib
from pathlib import Path
here=Path(__file__).resolve().parent
def setup(write):
 write('Sly1-Release/hud.hpp',(here/'hud.hpp').read_bytes())
# Numbered edits are tied to known copies of the upstream files, not to HEAD.
# Refuse to transform an unknown revision rather than cutting across game logic.
expected={
 'binoc':'b556d37c14126f','keyhole':'290e139db51b66','lgn':'26d4a4e3736e3d',
 'tv':'aed9b037b912ba','wm':'dcadf5a724ac1c','screen':'a090fb5b7f3274',
 'fmv':'188894e74f4f03','totals':'edd434574a4b47','ui':'96f3468e350a7b',
 'wipe':'78d6f6318603b3'
}
def apply(filename,buf):
 if filename=='font.cpp':
  return b'#include "hud.hpp"\n'+buf.replace(b'cane_gui_triangles(texture,nearest,vertices.data()',b'hud::triangles(texture,nearest,vertices.data()')
 f=filename.removesuffix('.cpp')
 if f not in expected:return buf
 src=buf.decode('utf-8-sig').replace('\r\n','\n')
 key=hashlib.sha256(src.encode()).hexdigest()[:14]
 if key!=expected[f]:raise ValueError(f'HUD source changed: {filename} ({key})')
 rows=src.splitlines()
 def span(a,b,body=''):
  rows[a-1:b]=[body]+['']*(b-a)
 def line(n,body=''):span(n,n,body)
 if f=='wipe':
  span(100,104)
  span(110,112)
 if f=='ui':
  span(489,491,'    cane_gui_scissor(0,0,640,480);')
  span(521,531)
 if f=='totals':
  line(291);line(313)
 if f=='fmv':
  span(756,759,'        wii_gui::quad(model,glm::vec4(s0,t0,s1,t1),color);')
 if f=='screen':
  span(58,103,'    hud::line({x1,y1},{x2,y2},color,depthTest);')
 if f=='lgn':
  span(596,630,'    hud::bright(texture,model,glm::clamp(plgnr->uAlpha,0.f,1.f));')
 if f=='wm':
  span(814,824)
  span(864,881)
  span(1198,1240,'''    hud::List fan;
    fan.reserve((vertices.size()-2)*3);
    for(size_t i=2;i<vertices.size();i++)
        for(auto j:{size_t(0),i-1,i})
            fan.push_back(hud::vertex(vertices[j].pos,vertices[j].rgba));
    hud::draw(fan,(grfds&1)!=0);''')
 if f=='keyhole':
  span(5,13,'''KEYHOLEGL::~KEYHOLEGL()=default;
static void KeyholeTriangles(const KEYHOLE* k,const KS& ks,const glm::mat4& m,glm::vec4 rgba){
    hud::List batch;batch.reserve(384);
    for(const TRI& face:ks.atri){
        for(int i=0;i<3;i++){
            auto pos=k->apos.at(face.aipos[i]);
            pos.z=0.f;
            batch.push_back(hud::vertex(glm::vec2(m*pos),rgba));
        }
        if(batch.size()>=384){hud::plain(batch);batch.clear();}
    }
    hud::plain(batch);
}''')
  span(71,100);line(103)
  span(136,148,'    hud::begin();')
  for i in [154,248]:line(i,'        if(ks.ctri<=0)')
  for i in [160,251]:span(i,i+3,'        KeyholeTriangles(pkeyhole,ks,model,color);')
  line(166,'    hud::end();')
  span(210,223,'    hud::begin();')
  line(257,'    hud::end();')
 if f=='binoc':
  # Measure the same labels DrawBinocCompass draws. Treating the array
  # slot itself as a string made the width depend on linker addresses.
  bad='DxFromPchz((char*)&g_aachzPoints[i])'
  assert src.count(bad)==1
  src,n=re.subn(r'\(char\*\)&?g_aachzPoints\[([^\]]+)\]',r'(char*)WiiCompassLabel(\1)',src)
  assert n==8
  rows=src.splitlines()
  span(13,92,'''    std::vector<glm::vec2> bgBand, outlineBand;
    // PAL uses the eight PLOC entries immediately preceding Move and Zoom.
    // Resolve each label from the loaded level, never retain the pointers.
    static const char* WiiCompassLabel(unsigned i){
        const char* name=FLocalizedText()?ContentLocalizedText(71+i):nullptr;
        return name&&*name?name:g_aachzPoints[i];
    }''')
  line(144,'''    void DrawBinocMaskGeometry(const std::vector<glm::vec2>& pos,
        const std::vector<uint16_t>& indices,const std::vector<glm::vec4>* colors)''')
  line(154)
  span(158,160,'''        hud::List batch;batch.reserve(indices.size());
        for(auto i:indices){
            const glm::vec2 xy=glm::vec2(model*glm::vec4(pos.at(i),0,1));
            batch.push_back(hud::vertex(xy,colors?colors->at(i):RGBA_Overlay));
        }
        hud::plain(batch);''')
  span(249,310)
  span(933,941);span(1069,1079)
  span(1046,1064,'    bgBand.clear();for(const auto& v:vertices)bgBand.push_back(v.pos);')
  span(1157,1182,'    outlineBand.clear();for(const auto& v:vertices)outlineBand.push_back(v.pos);')
  span(1268,1282)
  span(1398,1403,'''        hud::List triangles;triangles.reserve(reticleVertices.size());
        for(const auto& v:reticleVertices)
            triangles.push_back(hud::vertex({v.x,v.y},{v.r,v.g,v.b,v.a}));
        hud::draw(triangles);''')
  span(1406,1409)
  span(1414,1444,'''    hud::begin();hud_depth(2);
    DrawBinocMaskGeometry(bgBand,pbinoc->backGroundBinocIndices,nullptr);
    BindBlotTexture(0);''')
  line(1455);line(1459)
  span(1462,1470,'    hud_depth(0);hud::end();')
  span(1481,1487)
  span(1505,1534,'    hud::Compass compassClip(pos,size);')
  span(1545,1547)
  span(1571,1581,'    hud::packed(tickVertices,glm::mat4(1));')
  span(1654,1656)
  span(1663,1672)
  span(1720,1731,'    hud::packed(zoomVertices,model);')
  span(1800,1804);span(1817,1822)
  span(1848,1859,'''    hud::begin();
    DrawBinocMaskGeometry(outlineBand,pbinoc->outlineIndices,&colors);
    hud::end();''')
  span(2061,2065)
  span(2073,2090,'        hud::line(lineStart,lineEnd,lineColor);')
  span(2101,2103);line(2125);span(2132,2141)
  span(2181,2193,'    hud::packed(filterVertices,model);')
  line(2203)
  span(2433,2509,'''    pbinoc->outlineIndices.clear();pbinoc->backGroundBinocIndices.clear();
    std::vector<glm::vec2>().swap(bgBand);std::vector<glm::vec2>().swap(outlineBand);''')
 if f=='tv':
  span(7,19,'extern "C" void cane_tv_dots(const void*,unsigned,float);\nstatic int tvPreviousClip[4]={0,0,640,480};')
  span(663,683,'''    cane_gui_scissor(tvPreviousClip[0],tvPreviousClip[1],tvPreviousClip[2],tvPreviousClip[3]);''')
  span(690,691,'        UpdateCmMat4(g_pcm);')
  span(750,812,'''    cane_gui_clip(tvPreviousClip);
    cane_gui_scissor(scissorX,scissorY,scissorWidth,scissorHeight);
    hud::begin();hud_tv_plane(0);hud_tv_plane(1);
    DrawTvArea(ptv);
    hud_tv_plane(2);hud::end();''')
  span(815,861)
  span(899,932,'''    hud::begin();hud_tv_seal();hud::end();''')
  span(940,942,'        hud::begin();')
  span(947,948,'        hud::end();')
  span(1003,1017)
  span(1089,1108,'    hud::strip(vertices,vertexCount,glm::vec4(1));')
  span(1124,1141);span(1156,1167);line(1190)
  line(1170,'''    // Batch strips in the same blend order and preserve the random calls.
    static hud::V tvBands[6*32];unsigned used=0;
    auto flushBands=[&](){
        if(used)cane_gui_triangles(0,0,tvBands,used);
        used=0;
    };''')
  span(1197,1198,'''        for(unsigned index:{0u,1u,2u,1u,2u,3u})
            tvBands[used++]=hud::vertex(verts[index].pos,color);
        if(used==6*32)flushBands();''')
  line(1200,'    flushBands();')
  span(1233,1245,'''        static_assert(sizeof(TvBandVertex)==4*sizeof(float)&&offsetof(TvBandVertex,pos)==0);
        wii_gui::texture=0;wii_gui::point=false;
        cane_tv_dots(distortionPoints,distortionPointCount,std::max(1.f,TvUiScale()));''')
  line(1248);span(1265,1282)
  span(1363,1380,'    hud::strip(verts,count,color);')
  span(1385,1402,'''    if(s_fTvCameraSaved)RestoreTvContextState(true);
    g_ptvDrawContext=nullptr;''')
 s='\n'.join(rows)
 if re.search(r'\bgl[A-Z]\w+\(',s):raise ValueError(f'Unconverted GL call in {filename}')
 return ('#include "hud.hpp"\n'+re.sub('\\n{3,}','\n\n',s)+'\n').encode()

