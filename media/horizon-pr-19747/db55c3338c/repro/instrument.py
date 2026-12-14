from pathlib import Path
import shutil,subprocess
root=Path(__file__).resolve().parent
src=root/'eu/horizon/native'
mod=root/'bin/horizon-native-mods/ender_undertow_cinematic'
shutil.copytree(src,mod,dirs_exist_ok=True)
manifest=mod/'horizon-mod.toml'
sha=subprocess.check_output(['git','-C',root/'h','rev-parse','HEAD'],text=True).strip()
assert sha=='db55c3338c789b38074a2e07e90150678281d9b6'
manifest.write_text(manifest.read_text().replace('052f5b0a57be99cbb37052bfabd6f8a44d57a86f',sha))
lib=mod/'src/lib.rs'
s=lib.read_text()
a='if let Some(params) = state.scene.focus_params(event.distortion_scale, time) {'
assert s.count(a)==1
s=s.replace(a,'''let cue = state.scene.focus_params(event.distortion_scale, time);
        let stamp = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).unwrap().as_micros();
        eprintln!("EU_HOOK {} {} {} {:?}", stamp, state.clock, cue.is_some() as u8, cue.unwrap_or_default());
        if let Some(params) = cue {''')
s=s.replace('match signal {','''eprintln!("EU_SIGNAL {} {}", std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).unwrap().as_micros(), signal);
        match signal {''')
lib.write_text(s)

