"""Copies the mod into the Horizon fork's `video_screen` example, a game of its own.

The launcher builds native mods from GitHub's Horizon, which lacks the fork's video
helpers (docs/native-libraries.md), so the mod is tried through the fork's example:

    python tools/sync_example.py [path/to/horizon]
    cd ../horizon && cargo build --profile fast -p horizon-client --example video_screen

The example is a folder, `crates/horizon-client/examples/video_screen/`: every file of
`api/src` is copied there as it is, `lib.rs` becoming `main.rs` with `main` added, and
the crate's `[[example]]` is pointed at it.
"""

import pathlib
import re
import shutil
import sys

MAIN = '''

// ---------------------------------------------------------------------------
// The example: the horizon-video mod (its api/src, copied by tools/sync_example.py)
// as a game of its own. Change the mod, then sync it again.

fn main() {
    // The game's video backend, as horizon-official registers it for the game.
    if let Err(e) = horizon_hooks::register(&horizon_mpv::hooks::HOOKS) {
        eprintln!("video backend: {e}");
    }
    horizon_client::entry::main_with(vec![hooks()].into());
}
'''


def main() -> None:
    mod_root = pathlib.Path(__file__).resolve().parent.parent
    horizon = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else mod_root.parent / "horizon"
    client = horizon / "crates" / "horizon-client"
    cargo = client / "Cargo.toml"
    if not cargo.is_file():
        sys.exit(f"no Horizon checkout at {horizon}")

    dest = client / "examples" / "video_screen"
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(mod_root / "api" / "src", dest)
    lib = dest / "lib.rs"
    (dest / "main.rs").write_text(lib.read_text(encoding="utf-8") + MAIN, encoding="utf-8")
    lib.unlink()

    # The old one-file example would be a second `video_screen`.
    old = client / "examples" / "video_screen.rs"
    if old.exists():
        old.unlink()
    text = cargo.read_text(encoding="utf-8")
    text = re.sub(
        r'(name = "video_screen"\s*\npath = )"examples/video_screen\.rs"',
        r'\1"examples/video_screen/main.rs"',
        text,
    )
    cargo.write_text(text, encoding="utf-8")
    print(f"synced {mod_root / 'api' / 'src'} -> {dest}")


if __name__ == "__main__":
    main()
