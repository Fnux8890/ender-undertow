use mod_api::{ModEntry, Side, __private::native::BuiltMod};
const ID: &str = "ender_undertow_cinematic";
const BUILT: &[BuiltMod] = &[BuiltMod { id: ID, version: "0.1.0-beta.3-dev", side: Side::Both }];
fn main() {
    horizon_game::run_main(|| {
        std::hint::black_box(&horizon_game::GAME_IDENTITY);
        horizon_game::give_menu_look();
        horizon_game::prepare_main_stack();
        horizon_mod_host::exit_if_compile_child();
        let startup = horizon_client::entry::prepare();
        std::hint::black_box(&horizon_mod_package::holder::CAPABILITY);
        horizon_mod_host::main_with(vec![ModEntry::new(ID, undertow::hooks())], &[], BUILT, startup);
    });
}
