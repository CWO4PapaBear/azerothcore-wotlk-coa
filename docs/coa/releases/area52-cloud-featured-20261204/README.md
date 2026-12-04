# Featured editing and account outfits release source

Promotes the selected Development features onto the existing Cloud server: explicit READY metadata, shared/race/gender equipment variants, all 56 archetype outfit defaults, preview-only helmet hiding, Hoplite shield validation, and account-wide personal outfits. The 129 CoA trainer introductions use the existing event 195 gate.

The 14 production files match the built candidate byte-for-byte. Other production code matches the current main/Cloud source modulo the normalization already recorded by the December 3 release. Existing Cloud gameplay is preserved; Locust Ranger and Call Pet changes are excluded. No certification or verification labels change.

Apply the account outfit table schema before this binary. Use the generic migration helper on a separately reviewed, bounded snapshot to preserve legacy outfit names, collisions and ownership. Private account rows belong only in the deployment transaction. Retain the character outfit table and account table on rollback; deleting characters must not delete account outfits. The trainer condition migration is independently repeatable.

Verification used the required runner: incremental build and native unit pass; eight feature/preservation harnesses pass; the PR-specific six feature/migration harnesses and five source suites pass. Scoped C++ and SQL style pass. Isolated MySQL checks preserve Unicode, collisions, more than 100 legacy outfits, account isolation and failed transactions. Its readiness gate now waits for final MySQL startup, fixing a test-only temporary-server race. Binary file install/rollback returns the exact Cloud hash. Six-slot cosmetic readers are byte-identical to the existing Cloud reader and pass native compatibility cases.

The independent source review found no actionable issues. Native adapters and offline database fixtures do not establish rendered client behavior or new gameplay certification. Build evidence is reused for the byte-identical production files; the PR adds only tests, generic migrations/helper and this release record afterward. Source publication and Cloud activation are separate operations.
