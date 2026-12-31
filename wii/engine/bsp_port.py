"""PPC collision storage fixes, after the normal world and boot patches.

ReadGeom and ReadBspc already use the little-endian PCBRX reader.  These
changes concern pointers created after decoding, never bytes on disk.
"""


def apply(name, buf):
    if name not in ('mark.cpp', 'so.cpp'):
        return buf
    src = buf.decode('utf-8-sig').replace('\r\n', '\n')
    if name == 'mark.cpp':
        # All game physics runs in RunGameFrame on the main thread. The
        # devkitPPC link map places the TLS guard, TLS vector, and start
        # of .sbss at the same address. Use ordinary BSS for the vector.
        old = 'thread_local std::vector<BSP> abspPruned;'
        assert src.count(old) == 1
        src = src.replace(old, 'static std::vector<BSP> abspPruned;')
    else:
        # A GEOM copy duplicates its vectors but its edge chains still
        # point into the local mesh. CloneGeom also fixes those links.
        for geom in ('geom', 'geomCamera'):
            clone = f'CloneGeom(&pso->{geom}Local, nullptr, &pso->{geom}World);'
            old = ('if (!pso->fFixedPhys)\n\t\t' + clone +
                   f'\n\telse\n\t\tpso->{geom}World = pso->{geom}Local;')
            assert src.count(old) == 1
            src = src.replace(old, clone)
    return src.encode()
