# Six-PR server reconciliation, 2026-12-26

This source integration reconciles CWO4PapaBear/azerothcore-wotlk-coa PRs #139 through #144. It preserves each original head as an ancestor and uses the retained deployed Thunderpaw source as the native-code reference. It does not activate a server release or change Development installations, shared-client files, player databases, tester certifications or pending Development packages.

## Source preservation and repairs

- Public main baseline: `48b4da4c4aa4b64f4f55734252278a416845facf`.
- Original heads: #139 `a6d7a273fb8d0a4c5fb62f91b1bc0708f9a72ec8`, #140 `e9e16798552045695b8c05f0b53ddcf2926d1be5`, #141 `5168282e7e7a9004848c42f00444d62accea1ddd`, #142 `9739372f0349118695237555cd3c9ae179530227`, #143 `e1d0baecad401733888c9d5dde9d9a5b604c6618`, #144 `e31cd908d0e69090e0f3206209f9f1bf23f9dc52`.
- Compared 3,030 `src`, 587 `deps` and 1,895 `modules` native files with the retained deployed candidate. Restored two case-rename merge artifacts. Subsequent native changes are confined to seven explicit UnitScript registration arguments, equivalent creature predicates, the auction fixture lookup repair, and formatting/comment-policy changes. Token-and-literal comparison records no other native changes.
- Restored the normal pinned GoogleTest downloader so an empty build directory works without a cached private source tree. The UnitScript calls now use the current `(name, addToScripts, enabledHooks)` API explicitly.
- Preserved both seller-name and numeric auction fixture lookups and restored existing wallet fixture actions/diagnostics alongside the newer protocol.
- Retained historical SQL exactly. The published SQL manifest and inherited-SQL checker pin original commit/blob identities; complete CI checkout history makes those provenance checks reproducible. No historical migration was rewritten or executed live.
- Retained original feature assertions while updating fixture API models, native enum extraction and captured-input lineage. DBC string comparisons resolve string pools and account for verification labels. Native teaching tests retain retired parent records and verify zero-cost legacy child nodes and actual passive grants rather than obsolete free-text wording.

## Qualification scope

Every executed server test goes through `python3 -B tools/verify_all.py`. Style checks use the repository C++/SQL linters. The retained selection contains 417 harnesses: Thunderpaw interactions, Dawnkeeper/Pet AI, Shadowseer/demon families, Wardrobe and core/client/native-grant integration guards. Four SQL suites run on the offline host because they create labeled, network-isolated temporary MySQL fixtures; the other 413 run in the builder container. Original captures and installed clients remain unchanged.

Private input sets are read-only captured feature contexts. Bloodlust uses its original Storm Giant capture rather than the later expanded Thunderpaw support context. The current Cloud CharacterAdvancement catalog was read and hash-checked for catalog/teaching compatibility. No live gameplay result is claimed. Under the owner's 2026-12-26 clarification, missing gameplay configuration must be reported as unavailable and does not replace or block completed engineering Verification.

Final qualification results and exact tested revision are recorded in the integration PR and retained qualification receipt. Build products are qualification artifacts only; no promotion, restart, live SQL, launcher publication or Discord announcement is part of this merge.
