"""Run from a fresh proof workspace on Windows x64, with h/ and eu/ beside this script."""
from pathlib import Path
import json,os,subprocess as sp,sys
def run(*a,**kw):
    return sp.run(a,check=True,**kw)
def rev(repo):
    return sp.check_output(['git','-C',repo,'rev-parse','HEAD'],text=True).strip()
assert rev('h')=='db55c3338c789b38074a2e07e90150678281d9b6'
assert rev('eu')=='7d62f6b7d5b83c93c46a0d3c204b0dfd6ac1abb1'
os.environ.update(RUSTC_BOOTSTRAP='1',RUSTFLAGS='-Zthreads=3',CARGO_PROFILE_DEV_DEBUG='0',CARGO_INCREMENTAL='0',CARGO_BUILD_JOBS='4')
os.environ.setdefault('CARGO_TARGET_DIR',str(Path('target').resolve()))
run(sys.executable,'eu/horizon/build.py')
run(sys.executable,'instrument.py')
run(sys.executable,'makeprobe.py')
outputs=run('cargo','build','--locked','-p','horizon-game','--message-format=json',cwd='h',stdout=sp.PIPE,text=True,encoding='utf8')
dirs=set()
libs={}
native=set()
for line in outputs.stdout.splitlines():
    msg=json.loads(line)
    if msg['reason']=='build-script-executed':
        native.update(msg['linked_paths'])
    if msg['reason']=='compiler-artifact':
        for name in msg['filenames']:
            f=Path(name)
            if f.suffix in ('.rlib','.dll'):
                dirs.add(f.parent)
            if f.suffix=='.rlib':
                libs[msg['target']['name']]=f
def compile_rs(name,src,crates,out,*more):
    args=['--edition=2024','--crate-name',name,'-Cdebuginfo=0','-Zthreads=3','-Clink-arg=/STACK:201326592']
    args+=['-Ldependency='+str(d) for d in sorted(dirs)]
    args+=['-L'+d for d in sorted(native)]
    for lib in crates.split():
        args+=['--extern',lib+'='+str(libs[lib])]
    args+=[*more,src,'-o',out]
    rsp=Path(name+'.rsp')
    rsp.write_text('\n'.join(args)+'\n',encoding='utf8')
    run('rustc','@'+str(rsp))
source='bin/horizon-native-mods/ender_undertow_cinematic/src/lib.rs'
compile_rs('undertow',source,'mod_api','bin/libundertow.rlib','--crate-type=rlib')
compile_rs('encounter','entry.rs','horizon_client horizon_game horizon_mod_host horizon_mod_package mod_api','bin/encounter.exe','--extern','undertow=bin/libundertow.rlib')
compile_rs('probe','probe.rs','horizon_client_render horizon_assets horizon_shader_api glam pollster winit log','bin/probe.exe')
run('cargo','build','--locked','-p','horizon-game','-p','horizon-client-lib','--bin','horizon-ctl',cwd='h')

