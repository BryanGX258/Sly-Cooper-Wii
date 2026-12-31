namespace {
namespace wi = ps2wii::input;

enum class Kind { Remote, Nunchuk, Classic, GameCube };
struct SelectChord { bool down=false, used=false; };
static SelectChord modifiers[8];
static bool wiiStarted;
static bool homeRequested;

// Only these actors read JOYID_Left for driving and JOYID_Right for
// aiming independently. A map can switch actors during play, so inspect
// the current one on each poll. FCanDrawBinoc also excludes wipes, the
// active prompt and the world map, even if UIS_Playing is still set.
static bool WiiTwinStickActive()
{
#ifdef CANE_PAD_TEST
    return false;
#else
    if(!g_psw || g_ui.uis!=UIS_Playing || !FCanDrawBinoc())return false;
    const PO* player=PpoCur();
    if(!player || !player->pvtlo)return false;
    switch(player->pvtlo->cid){
        case CID_ROV:
        case CID_MGV:
        case CID_TANK:return true;
        default:return false;
    }
#endif
}

static void BuildGamepad(const wi::ControllerState& input, Kind kind, SelectChord& chord,
                         GLFWgamepadstate& out)
{
    InitializeGamepadState(&out);
    auto mask=input.buttons;
    auto x=input.left_x, y=input.left_y, rx=input.right_x, ry=input.right_y;
    float l2=input.l2_analog, r2=input.r2_analog;
    const bool shift=(mask & wi::Select)!=0;
    const bool classic=kind==Kind::Classic, gc=kind==Kind::GameCube;
    const bool nun=kind==Kind::Nunchuk;
    constexpr unsigned directions=wi::DpadLeft|wi::DpadRight|wi::DpadUp|wi::DpadDown;
    mask &= ~wi::Select;
    if(nun){
        // The C and Z buttons are L1 and L2 upstream. Use Z as R1.
        if(mask & wi::L2){mask &= ~wi::L2;mask |= wi::R1;}
        l2=r2=0;
        if(WiiTwinStickActive()){
            if(!shift){
                // The drive stick must stay neutral while aiming alone.
                rx=x;ry=y;
                x=int(bool(mask&wi::DpadRight))-int(bool(mask&wi::DpadLeft));
                y=int(bool(mask&wi::DpadUp))-int(bool(mask&wi::DpadDown));
                mask &= ~directions;
            }else if(x*x+y*y>g_controllerDeadzone*g_controllerDeadzone){
                // Minus reverses the layout, including when driving alone.
                // Avoid opening the map on release of a used modifier.
                chord.used=true;
            }
        }
    }
    if(gc){
        // Never perform two PS2 actions from one GameCube shoulder click.
        mask &= ~(wi::L2|wi::R2);
        if(!shift){
            if(l2>.45f)mask |= wi::L1;
            if(r2>.45f)mask |= wi::R1;
            l2=r2=0;
        }
    }
    if(classic){
        // Classic shoulder travel belongs to L/R, not ZL/ZR.
        l2=r2=0;
    }
    if(shift){
        auto remap=[&](unsigned src,unsigned dst){
            if(mask&src){mask=(mask&~src)|dst;chord.used=true;}
        };
        if(gc||classic){
            remap(wi::DpadLeft,wi::L3);
            remap(wi::DpadRight,wi::R3);
            if(gc){
                remap(wi::L1,wi::L2); remap(wi::R1,wi::R2);
                if(l2>.10f||r2>.10f)chord.used=true;
            }
        }else{
            if(mask&directions){
                rx=int(bool(mask&wi::DpadRight))-int(bool(mask&wi::DpadLeft));
                ry=int(bool(mask&wi::DpadUp))-int(bool(mask&wi::DpadDown));
                mask &= ~directions;
                chord.used=true;
            }
            if(nun){
                remap(wi::L1,wi::L2); remap(wi::R1,wi::R2);
                remap(wi::Square,wi::L3); remap(wi::Triangle,wi::R3);
            }else{
                if((mask&(wi::Cross|wi::Circle))==(wi::Cross|wi::Circle)){
                    mask&=~(wi::Cross|wi::Circle);mask|=wi::L3;chord.used=true;
                }
                if((mask&(wi::Square|wi::Triangle))==(wi::Square|wi::Triangle)){
                    mask&=~(wi::Square|wi::Triangle);mask|=wi::R3;chord.used=true;
                }
                remap(wi::Cross,wi::L1);remap(wi::Circle,wi::R1);
                remap(wi::Square,wi::L2);remap(wi::Triangle,wi::R2);
            }
        }
    }else if(chord.down){
        if(!chord.used)mask |= wi::Select;
        chord.used=false;
    }
    chord.down=shift;

    constexpr std::array<unsigned, GLFW_GAMEPAD_BUTTON_LAST+1> bitForButton = {
        wi::Cross,wi::Circle,wi::Square,wi::Triangle,wi::L1,wi::R1,wi::Select,wi::Start,
        0,wi::L3,wi::R3,wi::DpadUp,wi::DpadRight,wi::DpadDown,wi::DpadLeft
    };
    for(size_t k=0;k<bitForButton.size();k++)
        out.buttons[k]=(mask&bitForButton[k]) ? GLFW_PRESS : GLFW_RELEASE;
    auto axis=[](float v){return std::isfinite(v)?std::clamp(v,-1.f,1.f):0.f;};
    out.axes[GLFW_GAMEPAD_AXIS_LEFT_X]=axis(x);
    out.axes[GLFW_GAMEPAD_AXIS_LEFT_Y]=-axis(y);
    out.axes[GLFW_GAMEPAD_AXIS_RIGHT_X]=axis(rx);
    out.axes[GLFW_GAMEPAD_AXIS_RIGHT_Y]=-axis(ry);
    out.axes[GLFW_GAMEPAD_AXIS_LEFT_TRIGGER]=(mask&wi::L2)?1.f:axis(2*l2-1);
    out.axes[GLFW_GAMEPAD_AXIS_RIGHT_TRIGGER]=(mask&wi::R2)?1.f:axis(2*r2-1);
}
static void Motor(int id,bool enabled)
{
    if(!wiiStarted||id<0||id>=8)return;
    if(id<4)WPAD_Rumble(id,enabled);
    else PAD_ControlMotor(id-4,enabled?PAD_MOTOR_RUMBLE:PAD_MOTOR_STOP);
}
static void SetWiiRumble(const JOY* joy,uint8_t high,uint8_t low)
{
    if(joy)Motor(joy->joystickId,high||low);
}
static Kind ControllerKind(int slot)
{
    if(slot>=4)return Kind::GameCube;
    auto* p=WPAD_Data(slot);
    if(p&&p->exp.type==WPAD_EXP_CLASSIC)return Kind::Classic;
    if(p&&p->exp.type==WPAD_EXP_NUNCHUK)return Kind::Nunchuk;
    return Kind::Remote;
}
static const wi::ControllerState& Device(int id)
{
    return id<4?wi::remote(id):wi::gamecube(id-4);
}
}
bool StartupControllerInput()
{
    if(!wiiStarted){
        ps2wii::input::Config options;
        options.enable_ir=false;
        wiiStarted=ps2wii::input::initialize(options);
        homeRequested=false;
    }
    return wiiStarted;
}
void ShutdownControllerInput()
{
    StopJoyRumble(&g_joy);
    if(!wiiStarted)return;
    for(int i=0;i<8;i++){
        if(Device(i).connected)Motor(i,false);
        modifiers[i]={};
    }
    WPAD_Shutdown();
    wiiStarted=false;
}
bool FControllerInputAvailable()
{
    if(!wiiStarted)return false;
    for(int i=0;i<8;i++)if(Device(i).connected)return true;
    return false;
}
bool WiiHomeRequested(){return homeRequested;}
const char* PchzKeyboardKeyName(int){return "";}

