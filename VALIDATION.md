# Validation

Validated on Linux on 2026-10-31 against the exact revisions in
`compatibility.json`:

- Horizon `256a52eb2fd28a1464dea7f4688d04b592367043`
- horizon-mixins `4342a0bfbe71d4d14185528d64e496d6022f16a1`
- mixin plan schema 6; native package schema 1; game `26.3`

| Check | Result |
|---|---|
| `cargo fmt --all --check` | Pass |
| `cargo test --workspace --locked --offline -- --test-threads=1` | 18 passed |
| `python3 tools/horizon.py check --horizon ../horizon` | Pass |
| `python3 tools/horizon.py build --horizon ../horizon` | Pass |
| `python3 tools/horizon.py test --horizon ../horizon` | Pass |
| `python3 tools/package_hnmod.py` | Produced `dist/sexmod-1.1.0.hnmod` |
| Horizon `horizon_mods::index::native::Bundle::read` | Accepted `sexmod` 1.1.0, 19 files |
| Latest launcher `native-build` | Built and selected `native-256a52e-3338b3ac88bc` |
| Latest launcher `play` | Reached the first rendered frame without a panic |

The archive is deterministic and source-only. It contains the native manifest
and Rust/TOML files below `mixins/sexmod/`; it does not contain binaries,
character assets, symlinks, or local paths. Full native checks need Git
checkouts containing both pinned revisions and the pinned dependencies in
Cargo's cache.

The launcher build used the `fast` profile and completed its first full build in
3 min 58 s. On this NixOS host the launcher command was run inside a shell that
provided ALSA and libudev development files. The smoke launch reported that
optional `libflite.so.1` was unavailable, so narration was disabled; rendering
and startup continued normally.
