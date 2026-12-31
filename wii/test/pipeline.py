"""Independent QA instrumentation. Never compare its elapsed time with --sweep.
Run with --pipeline, optionally --gp-probe, --before-berth, or --lamp-cost.
--lamp-reference uses the saved preLamp rendering sources with the same timers.
"""
from pathlib import Path
import sys,csv,statistics

def once(src,key,replacement):
    if src.count(key)!=1:raise ValueError((key,src.count(key)))
    return src.replace(key,replacement)

def instrument(make,main,src):
    old='--before-berth' in sys.argv
    gp='--gp-probe' in sys.argv
    clock='static inline unsigned ptick(void){unsigned t;asm volatile("mftb %0":"=r"(t)::"memory");return t;}\n'
    header='extern "C" unsigned pt[17];\n'+clock
    main=header+once(main,'s_runningFrame = true;', '''s_runningFrame = true;
    for(unsigned j=0;j<17;j++)if(j!=14)pt[j]=0;
    if(!qa_val[4]&&!qa_val[5])pt[14]=0;''')
    main=once(main,'g_transition.Execute(file);','{unsigned t=ptick();g_transition.Execute(file);pt[14]=ptick()-t;}')
    def code(module):
        return Path('Sly1-Release/'+module+'.cpp').read_text(encoding='utf8')
    update=header+code('update')
    for field,line in [(0,'RecalcSwXpAll(psw, 0);'),(0,'SolveSw(psw, g_clock.dt, 1);'),
                       (0,'RecalcSwXpAll(psw, 1);'),(0,'SolveSw(psw, g_clock.dt, 6);'),
                       (1,'UpdateSwObjects(psw, g_clock.dt);')]:
        update=once(update,line,'{unsigned ti=ptick();'+line+'pt[%d]+=ptick()-ti;}'%field)
    if '--spikes' in sys.argv:
        if gp or '--lamp-cost' in sys.argv:raise ValueError('Choose one diagnostic')
        for field,line in [(15,'UpdateSounds();'),(16,'ProcessSwSpliceScheduledCallbacks(psw, g_clock.dt);'),(16,'ProcessSwCallbacks(psw);')]:
            assert line in update
            update=update.replace(line,'{unsigned ti=ptick();'+line+'pt[%d]+=ptick()-ti;}'%field)
    render=header+code('render')
    baseline='--lamp-reference' in sys.argv
    if '--lit-only' in sys.argv:
        render=once(render,'bool plain=!volume&&mat.shdk!=SHDK_ThreeWay;', 'bool plain=false;')
    if baseline:
        def renderer(root):
            def inc(name):return (root/(name+'.inc')).read_text(encoding='utf8')
            return (inc('draw').replace('// static lighting cache',inc('lighting'))
                    .replace('// paired calculations',inc('pairs05'))
                    .replace('// fast byte stores',(make.here/'colors05.inc').read_text(encoding='utf8'))
                    .replace('// rigid transforms',inc('rigidpairs')+inc('rigid05')))
        render=once(render,renderer(make.here),renderer(Path('preLamp')))
    if '--cache-watch' in sys.argv:
        if gp or any(opt in sys.argv for opt in ('--spikes','--lamp-cost','--lamp-reference')):
            raise ValueError('Choose one diagnostic')
        render=once(render,' if(reset)clearBake();',""" if(reset)clearBake();
 pt[15]=((currentPage?32768+8192*(currentPage-1):0)+nextFree)*28;
 pt[16]=(full?32768u:0u) | ((g_cframe-cacheStart)&32767u);""")
    if '--lamp-cost' in sys.argv:
        # Reuse the last two fields in this mode. Measure the host-side
        # light selection separately from the vertex evaluation loop.
        if gp:raise ValueError('Choose lamp cost or GP counters')
        render=once(render,'bool dynamicOnly=false){','''bool dynamicOnly=false){
 struct LampTime{unsigned t=ptick();~LampTime(){pt[15]+=ptick()-t;}} lampTime;
 pt[16]+=activeLights.numDynamicLights+activeLights.numStaticLights;''')
        if not baseline:render=once(render,' prepareViewLights();',' {unsigned t=ptick();prepareViewLights();pt[15]+=ptick()-t;}')
    render=once(render,'if(state==BatchState::Miss){','if(state==BatchState::Ready)pt[5]+=s.vertices.size();\n if(state==BatchState::Miss){')
    render=once(render,'if(lit&&!s.cibnd&&!activePoses&&!o.warpType){','unsigned qaX=ptick();\n if(lit&&!s.cibnd&&!activePoses&&!o.warpType){')
    render=once(render,' if(lit){\n  if(saved&&outsideView',' pt[s.cibnd?2:3]+=ptick()-qaX;\n if(lit){\n  if(saved&&outsideView')
    render=once(render,'  lightMesh(output,','  qaX=ptick();lightMesh(output,')
    end='s.unSelfIllum,o,atmosphere!=0'+('' if baseline else ',flat,lanes')+');'
    render=once(render,end,end+'pt[4]+=ptick()-qaX;')
    raster='extern unsigned pt[17];\n'+(make.here/'raster.c').read_text(encoding='utf8')
    for key,repl in [('lastTex[slot]=id;','pt[7]++;lastTex[slot]=id;'),
                     ('lastMix=key;','pt[8]++;lastMix=key;'),
                     ('DCStoreRange(page+start,','pt[11]+=dirty*sizeof(RasterPoint);DCStoreRange(page+start,'),
                     ('GX_Begin(prim,2,count);','pt[6]++;pt[9]+=3+count*28;GX_Begin(prim,2,count);'),
                     ('GX_Begin(GX_TRIANGLES,2,count);','pt[6]++;pt[9]+=3+count*8;GX_Begin(GX_TRIANGLES,2,count);'),
                     ('if(emit_index_list(ix,start,n))return;', '' if old else
                      'if(emit_index_list(ix,start,n)){pt[6]++;pt[10]+=(4+n*8+31)&~31u;pt[9]+=9;return;}')]:
        raster=once(raster,key,repl)
    for n,data in [('render',render),('update',update),('raster',raster)]:
        name='qa_pt_'+n
        path=Path(name+'.c' if n=='raster' else 'Sly1-Release/'+name+'.cpp')
        path.write_text(data,encoding='utf8')
        opts=['-x','c','-iquote',str(make.here)] if n=='raster' else ['-include','pch.h']
        if make.use(opts+['-O3','-fno-math-errno','-fno-trapping-math','-c',str(path),'-o','objects/'+name+'.o'],name).returncode:
            raise RuntimeError(Path('logs/'+name+'.log').read_text()[-1100:])
    # The existing XFB fence is preserved. Count time spent blocked, not GPU time.
    src=clock+'unsigned pt[17];\n'+src
    src=once(src,'void cane_sync(void){GX_DrawDone();}','void cane_sync(void){unsigned t=ptick();GX_DrawDone();pt[12]+=ptick()-t;}')
    pos=src.index('void cane_flip(')
    h,s=src[:pos],src[pos:]
    s=once(s,' awaitPage();',' unsigned tw=ptick();awaitPage();pt[13]=ptick()-tw;')
    post='''
    unsigned tcopy=ptick();
    GX_CopyDisp(dst,1);GX_DrawDone();
    pt[12]+=ptick()-tcopy;
    '''
    if gp:
        h=once(h,'GX_Init(MEM_K0_TO_K1(gx_fifo),sizeof(gx_fifo));',
               'GX_Init(MEM_K0_TO_K1(gx_fifo),sizeof(gx_fifo)); GX_SetGPMetric(GX_PERF0_CLOCKS,GX_PERF1_VC_MISS_REQ);GX_ClearGPMetric();')
        post+=' GX_ReadGPMetric(&pt[15],&pt[16]);GX_ClearGPMetric();\n'
    post+='''
    qa_val[18]=qa_val[19]=119;
    for(unsigned j=0;j<17;j++){
      unsigned v=pt[j];
      if(j<=4||j==12||j==13)v=(unsigned)(((unsigned long long)v*1000u)/60750u);
      if(j>=9&&j<=11)v/=1024;
      if(j==14)v/=6075;
      if(j==15)v/=1024;
      if(v>65535)v=65535;
      qa_val[20+2*j]=v>>8;qa_val[21+2*j]=v;
    }'''
    if '--lamp-cost' in sys.argv:
        post=post.replace('if(j==15)v/=1024;', 'if(j==15)v=(unsigned)(((unsigned long long)v*1000u)/60750u);')
    if '--spikes' in sys.argv:
        post=post.replace('if(j==15)v/=1024;', 'if(j>=15)v=(unsigned)(((unsigned long long)v*1000u)/60750u);')
    return main,h+once(s,' GX_CopyDisp(dst,1);GX_DrawDone();',post)

def samples(tag):
    from check_levels import folder,read
    rows={}
    for file in sorted(folder(tag).glob('framedump_*.png')):
        hd=read(file)
        if not hd or hd[1]<18:continue
        pt=read(file,True)
        if not pt or pt[0]!=0x7777:continue
        rows.setdefault(hd[0],{})[hd[1]]=[x&65535 for x in pt[1:]]
    if not rows:raise ValueError('No measurements')
    return rows

def compare_lights(first,second):
    """Report common stage/frame numbers. Take the median after adding both
    phases per frame. The game runs on its own clock in both passes."""
    from check_levels import out,names
    a,b=map(samples,(first,second))
    if a.keys()!=b.keys():raise ValueError('Mismatched scenes')
    labels=names()
    with (out/(second+'-lights.csv')).open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('id name n gather_old_us gather_us vertex_old_us vertex_us total_old_us total_us saved_pct'.split())
        for k in sorted(a):
            frames=sorted(a[k].keys()&b[k].keys())
            if not frames:raise ValueError(('No common frames',hex(k)))
            def med(source,indices):
                return statistics.median(sum(source[k][j][i] for i in indices) for j in frames)
            values=[med(source,indices) for indices in ((15,),(4,),(4,15)) for source in (a,b)]
            gain=round(100*(1-values[5]/values[4]),2) if values[4] else ''
            w.writerow([k,labels[k],len(frames),*values,gain])
            print(f'{k:03X}',len(frames),*values,gain)

def report(tag):
    from check_levels import out
    rows=samples(tag)
    fields='phys_us objects_us skin_us other_xform_us lit_us reuse_vtx calls binds tev fifo_KiB lists_KiB stores_KiB waitGX_us waitVI_us transition_tenth_ms gp_clocks_div1024 gp_miss'.split()
    if '--lamp-cost' in sys.argv:fields[-2:]=['gather_us','candidate_upper_bound']
    if '--cache-watch' in sys.argv:fields[-2:]=['vertex_KiB','age_and_full_bit15']
    if '--spikes' in sys.argv:fields[-2:]=['sfx_us','callbacks_us']
    with (out/(tag+'-pipeline.csv')).open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['id','n']+fields)
        print('id n',' '.join(fields))
        for k,r in rows.items():
            sample=[statistics.median(v)for v in zip(*r.values())]
            w.writerow([k,len(r),*sample]);print(hex(k),len(r),*sample)
if __name__=='__main__':
    if sys.argv[1]=='--compare-lamps':compare_lights(*sys.argv[2:])
    else:report(sys.argv[1])
