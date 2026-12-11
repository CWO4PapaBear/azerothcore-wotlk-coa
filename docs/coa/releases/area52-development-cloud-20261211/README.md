# Activated Development to Cloud source reconciliation

This candidate reconciles the activated Development account wallet, Mystic Enchant bulk removal/reordering, build activation confirmations and Dark Arrows changes with Cloud's current Locust Ranger and Featured editor repairs. Cloud's playerbots travel-map guard is retained through the pinned external module overlay; player databases and certifications are not copied from Development.

Cloud runtime before: `8ad8f5db306fff3beb72ab6248aa5a5f6e4a76c2ba73fef37b0b9c14770f7504`.
Reviewed Cloud candidate: `400efb144833dc7aeb5adab0c61bd3aa31a34159a12f3d0f11eaa9f9663d4e78`.
Development runtime: `715324b9148c9af2af29d832456df89dba97472cdf8f006f567482b83dc4be13`.
Fork base: `3b411d07f3963c973cb1d5414f55a40183deb89b`.
Playerbots base: `dee80f00f06205a9dcfa2b1d04357cdd469efbba`; preserve `../area52-bot-travel-20261204/playerbots-overlay` on the existing Featured Defias overlay. The Cloud candidate was rebuilt using the exact deployed Cloud module tree.

The deployment applies only the three wallet character-schema migrations. Historical world repairs in this source reconciliation are already deployed and must not be blindly replayed. The tested activation payload retains additive wallet tables on rollback and refuses restoration of a pre-wallet binary after balances or migration records exist; compatible recovery is required after migration begins.

Verification: native candidate build and unit checks passed. Reused exact wallet core evidence covers 52 native/SQL components, two Lua components and 17 real-clock native login/spending scenarios. Integrated Cloud server/launcher/catalog/notes CheckOnly passed without activation. Current Cloud catalog members and all unchanged launcher components are preserved. See client PR #9 in Area52-FreePick-Client for UI/tooling source.

Older server PRs #123, #125, #128, #131 and #132 remain open pending full supersession review. Their unique test templates, source overlays and release records are retained here. This source review does not merge main, activate either realm or publish client assets. Broader source and class-conformance qualification is separate from the activated-candidate package checks.
