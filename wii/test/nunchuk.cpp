// Native input regression test. Compile as C++17 or later.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdio>
#include <limits>
#include "../pad/nunchuk.inc"

static float sample(float sx,float sy,float deadzone){
    float x,y,m;
    NunchukDeflection(sx,sy,deadzone,x,y,m);
    assert(m>=0 && m<=1 && std::isfinite(x) && std::isfinite(y));
    assert(std::abs(std::sqrt(x*x+y*y)-m)<1e-5f);
    if(m>0){
        assert(x*sx+y*sy>0);
        assert(std::abs(x*sy-y*sx)<1e-5f);
    }
    return m;
}
int main(){
    for(float dz:{0.f,.05f,.35f,.5f}){
        assert(sample(0,0,dz)==0);
        for(float dx:{-1.f,0.f,1.f})for(float dy:{-1.f,0.f,1.f}){
            if(dx==0 && dy==0)continue;
            // Full digital input immediately followed by physical input.
            assert(sample(dx,dy,dz)==1);
            const float r=std::sqrt(dx*dx+dy*dy);
            assert(sample(dx/r,dy/r,dz)>.99999f);
            if(dx&&dy)assert(sample(dx*.5f,dy*.5f,dz)==1);
            float last=0;
            for(int i=0;i<=1000;i++){
                float radius=i*.001f;
                float m=sample(dx/r*radius,dy/r*radius,dz);
                assert(m>=last);
                if(radius>=.70f)assert(m==1);
                if(radius<=dz)assert(m==0);
                if(radius<dz+.095f)assert(std::abs(m-std::clamp(2.f*(radius-dz),0.f,1.f))<1e-5f);
                last=m;
            }
            assert(sample(0,0,dz)==0);
        }
    }
    assert(sample(std::numeric_limits<float>::quiet_NaN(),0,.35f)==0);
    assert(sample(1,std::numeric_limits<float>::infinity(),.35f)==0);
    std::puts("Nunchuk OK: 4 deadzones x 8 directions x 1001 radii, digital diagonals, centre and invalid inputs");
}
