from pathlib import Path
src=Path('h/crates/horizon-client-render/fixtures/world_views.rs').read_text()
def between(a,b):
    return src[src.index(a):src.index(b,src.index(a))]
s=between("use client::{","#[path =").replace('sync::{Arc, Mutex}','sync::Arc')
s=s[:s.index('    render_slots::')]+'};\n'+s[s.index('use glam::DVec3;'):]
s=s.replace('TerrainVertex, Vertex','TerrainVertex')
s+=between('const GUI:', '/// The views the mod')
s+=between('fn with_quad(', 'fn fixture(')
s+=r'''
fn fixture(window: Arc<Window>) -> Result<(), Box<dyn std::error::Error>> {
    use horizon_assets::resource_source::{Resource,ResourceSource};
    let args: Vec<_>=std::env::args().collect();
    let out=Path::new(&args[1]);
    let key=&args[2];
    let packed=key!="off";
    let white=[255;16*16*4];
    let atlas=white;
'''+between('    let zero = [0; 4];','    if celestial {\n        celestial_sky::check').replace('(true, false)','(packed, false)').replace('        Default::default(),\n        Default::default(),','        client::gfx::FrameRequest { linear_pack: packed, ..Default::default() },\n        Default::default(),')
s+=r'''
    println!("adapter {:?} output {:?}",renderer.info,renderer.output());
    assert!(renderer.info.name.contains("1660 SUPER"));
    if packed {
        let pack=horizon_shader_api::Pack::read(Path::new(&args[3])).unwrap();
        let report=horizon_shader_api::check(&pack).unwrap();
        let labels=renderer.set_native_shader_pack(Some((report,vec![],vec![],vec![],Default::default()))).unwrap();
        println!("stages {labels:?}");
        assert!(!labels.is_empty());
    }
    let base=ResourceSource::directory(std::env::var("HORIZON_TEST_RESOURCES")?.into());
    let files=["post_effect/focus.json","shaders/post/focus.fsh"].map(|rel|{
        let name=format!("assets/ender_undertow_cinematic/{rel}");
        let bytes=std::fs::read(Path::new(&args[4]).join(&name)).unwrap();
        (name,Resource::bytes(bytes))
    });
    let root=ResourceSource::layered(files.into(),base);
    let size=[320,180];
    renderer.resize(size[0],size[1]);
    renderer.set_world_post(1.,false,false,1.,0.);
    renderer.fullbright=true;
    let mut mesh=SectionMesh::default();
    for x in 0..8 {
        for y in 0..8 {
            let color=match (x+3*y)%6 {0=>0xff42aaff,1=>0xff504031,2=>0xffeeeeff,3=>0xff225882,_=>0xff362920};
            let x=(x*2) as f32;
            let y=(y*2) as f32;
            mesh=with_quad(mesh,[[x,y,12.],[x,y+2.,12.],[x+2.,y+2.,12.],[x+2.,y,12.]],color);
        }
    }
    renderer.upload((0,10,0),&mesh);
    let mut hud=HudBatch::new(size,GUI);
    hud.rect_uv(95.,42.,8.,8.,client::hud::Rect{u0:0.,v0:0.,u1:1.,v1:1.,w:16,h:16},u32::MAX);
    let ids=["ender_undertow_cinematic:focus".to_string()];
    let mut extras=client::post_chain::Extras::default();
    extras.mod_effects.insert(ids[0].clone(),[1.,0.35,12.,0.]);
    for name in ["warm","before","active","dropped"] {
        let mut frame=fixture_frame(&hud);
        if name=="active" {
            frame.post_effects=client::post_chain::Request{ effects:&ids,root:&root,extras:Some(&extras),..client::post_chain::Request::none() };
        }
        let path=out.join(format!("{key}-{name}.png"));
        renderer.screenshot=Some(ScreenshotRequest{path,size:None,scaled:false,background:false});
        let _=renderer.camera_frustum(DVec3::new(8.,104.,0.5),85.,0.,0.,glam::Mat4::IDENTITY,1000.);
        assert!(renderer.render(&frame)?);
        renderer.wait_submissions();
        renderer.screenshot_result.take().expect("frame readback").unwrap().save().unwrap();
        println!("read {name}");
    }
    Ok(())
}
'''+src[src.index('struct App;'):]
s=s.replace('let root=ResourceSource::layered(files.into(),base);','let mut index=std::collections::BTreeMap::from(files); for name in ["assets/minecraft/shaders/core/screenquad.vsh","assets/minecraft/shaders/post/blit.fsh"] {index.insert(name.into(),Resource::bytes(base.read(name).unwrap()));} let root=ResourceSource::layered(index,base);')
s=s.replace('fn main() {','struct Logger;\nimpl log::Log for Logger {\n    fn enabled(&self,_:&log::Metadata)->bool {true}\n    fn log(&self, rec:&log::Record) { if rec.level()<=log::Level::Warn || rec.target().contains("post_chain"){eprintln!("{} {}",rec.target(),rec.args())} }\n    fn flush(&self){}\n}\nfn main() { log::set_logger(&Logger).unwrap(); log::set_max_level(log::LevelFilter::Debug);')
Path('probe.rs').write_text(s)
