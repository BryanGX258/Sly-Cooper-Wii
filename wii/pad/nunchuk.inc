// libogc already measures each axis from the Nunchuk's calibrated centre.
// Both sticks can receive D-pad diagonals of (+/-1,+/-1). Learning an
// outer gate from those samples would shrink later physical diagonals.
static void NunchukDeflection(float sx,float sy,float setting,
                             float& x,float& y,float& magnitude)
{
    const float deadzone=std::clamp(setting,0.f,.50f);
    const float radius2=sx*sx+sy*sy;
    if(!(radius2>deadzone*deadzone)||!std::isfinite(radius2)){
        x=y=magnitude=0.f;
        return;
    }
    const float radius=std::sqrt(radius2);
    // Preserve fine aim and the configured dead zone. Some octagonal gates
    // stop near (+/-0.5,+/-0.5). End the outer ramp at 0.70 or earlier,
    // leaving the first half of ProjectCane's response curve unchanged.
    const float full=std::min(.70f,deadzone+.50f);
    const float knee=deadzone+.5f*(full-deadzone);
    if(radius>=full)magnitude=1;
    else if(radius<=knee)magnitude=(radius-deadzone)*2.f;
    else {
        const float atKnee=(knee-deadzone)*2.f;
        magnitude=atKnee+(radius-knee)*((1.f-atKnee)/(full-knee));
    }
    const float scale=magnitude/radius;
    x=sx*scale;
    y=sy*scale;
}
