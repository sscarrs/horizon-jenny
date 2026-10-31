# Progress

## Done

- Audited the HUD port (`../horizon-port`, 37 simulation tests, `target/horizon-mod/sexmod.hmod`) and left it in place.
- Retargeted the bundle to Horizon `256a52eb2fd28a1464dea7f4688d04b592367043` and horizon-mixins `4342a0bfbe71d4d14185528d64e496d6022f16a1` (schema 6). Staging uses `git archive`; the Horizon checkout is not edited.
- Added schema-1 `horizon-native.json` and deterministic `.hnmod` packaging. Horizon's own `Bundle::read` accepts the generated archive.
- Created `horizon-native-port` from the native template (`sexmod-native`). The injected module is the GeckoLib interpreter plus actor state: bone hierarchy, pivots, Z/Y/X rotation, scale, easing, the small Molang subset, clip fallback, and 0.05 s tick steps with partial-tick sampling.
- Replaced HUD projection with entity vertices. The old 1,024-shape cap is not applied (`MIN_CUBE_VOLUME = 0`).
- Hooked `/sexmod` (spawn, play, nude, dress, pay, stop), the player-body tick, end-crystal entity submission, and atlas build. Payment uses the real inventory and the one-stack rule.
- Standalone tests cover parsing, hierarchy, pivots, interpolation, easing, UVs, downsampling, missing files, two actors, idle fallback, camera-relative positions, and a linear rotation midpoint.

## Validation

| Command | Result |
| --- | --- |
| `cargo fmt --all --check` | passed |
| `cargo clippy --workspace --all-targets --offline -- -D warnings` | passed |
| `cargo test --workspace --locked --offline -- --test-threads=1` | 18 passed |
| `python3 tools/horizon.py check --horizon ../horizon` | passed on the latest pinned main revision. |
| `python3 tools/horizon.py test --horizon ../horizon` | passed inside the latest pinned Horizon binary. |
| `python3 tools/package_hnmod.py` | produced `dist/sexmod-1.1.0.hnmod`; Horizon's schema-1 reader accepted 19 files. |
| `cargo test -p sexmod-sim --offline` in `../horizon-port` | 37 passed |
| `python3 tools/horizon.py build --horizon ../horizon` | passed on the new pin. Binary: `target/horizon-cargo/fast/horizon-client`. |
| Latest launcher `native-build` | built and selected `native-256a52e-3338b3ac88bc`. |
| Latest launcher `play` | reached the first frame without a panic. |

## Not done

- Default-feature audio and a real sound-event map.
- Server entities.
- The rest of the scene machine beyond undress, the cum bar, thrust, and the cum clip. Bed and dialogue are not played. Player scenes use the animated `Head2` eye, nudged 0.3 blocks forward and stabilised; yaw and pitch stay on the mouse after the first aim. Steve quads sample the local player's atlas skin. Breast cards use GeckoLib's face UVs and cardinal normals.
