# Open server PR review — December 11, 2026

Scope: preserve Area 52 source while reconciling all six open server PRs. No merge, deployment, player-data modification or server restart is authorized by this review.

Reviewed main: `3b411d07f3963c973cb1d5414f55a40183deb89b`.
Reviewed catch-up head: `f0ed1d10d44de6bea3e9e7022e7c21fa9420ecc4`.

## Integration route

| PR | Disposition |
|---|---|
| #123 Dragon Warrior | Historical conflicts; preserve its mechanics and stronger cooldown/SQL checks in #136. Superseded after #136 merges. |
| #125 Crusader and hybrids | Historical conflicts; preserve mechanics and original/proposed progression assertions in #136. Superseded after #136 merges. |
| #128 bot travel guard | Runtime guard retained; restore its omitted source patch receipt. Superseded after #136 merges. |
| #131 Exorcist prerequisites | Retain newer eligibility and portable server tests. Superseded after #136 merges. |
| #132 combined Cloud | Restore 19 omitted Camping module files, exactly matching this PR and deployed runtime source. Superseded after #136 merges. |
| #136 combined catch-up | Sole integration candidate for the owner fork; see verification scope below. |

Do not sequentially merge the five historical branches. Qualify and merge #136 first, then close the five superseded PRs. No PR is closed or merged by this review. Historical conflicting branch tips remain intact; conflict resolution is consolidated into the catch-up candidate rather than choosing stale whole-file versions.

## Repairs and preservation

Restored Camping module and its gitignore exception, bot patch receipt, stronger Dragon Warrior tests, and portable Camping/Manastorm/Exorcist runners. Updated test adapters for currently committed dependencies and configured DBC paths. Existing native assertions remain intact. The original Crusader progression is explicitly a negative regression at levels 45, 47 and 48; the corrected proposal passes all 80 levels. Removed moving-HEAD baseline assumptions, not current behavior assertions. Unrelated helper adapters reject unexpected execution where applicable.

Compared 4,294 runtime/build files against the qualified deployed source snapshot: no semantic differences after newline normalization. Cloud's running binary read-only hash matches `400efb144833dc7aeb5adab0c61bd3aa31a34159a12f3d0f11eaa9f9663d4e78`. External playerbots source remains pinned separately; this review does not alter it.

## Offline evidence

Evidence root: workspace `server-pr-review-20261211/`.

- Source checks: final-r2, 54 passed, zero failed.
- Older PR harness matrix: final-checks 134 passed; sole remaining ward adapter failure repaired and passed in final-r2. Four final-r2 harnesses passed. Four socket/native persistence fixtures passed separately (Dominate pet persistence, Locust SQL, pet cleanup SQL, Featured combat-pet SQL). Synthetic disconnected database only.
- Legacy DBC environment compatibility: env-final, both selected harnesses passed.
- Native recheck: build and native unit stage passed against the exact runtime-equivalent qualified source/build and pinned playerbots overlay.
- Scoped changed C++ lint passed.
- Independent preservation review confirmed restored blobs and no weakened behavior assertions.
- Exorcist runner qualifies server behavior only; it does not rerun historical private-client Lua checks.

## Verification scope and owner clarification

The owner clarified on December 11 that this is consolidation of existing PRs into the CWO4PapaBear fork only, not an upstream submission or new CoA class-certification project. The Area 52 preservation, build/unit, source and scoped regression checks above qualify that consolidation. No new gameplay implementation was introduced by this review.

Full upstream Necromancer/Templar conformance runs were not performed. An attempted generator run found its separate `/srv/coa/server-data/dbc/Spell.dbc` setup absent. This limitation is recorded, not represented as a passing check, and is not expanded into an additional upstream certification project for this owner-scoped catch-up. Any future upstream submission needs its own scoped review and applicable conformance evidence.

No merge is executed: the owner's explicit hold remains in force. Recheck main/head and GitHub mergeability immediately before any later authorized merge.

No gameplay production source was modified by these review repairs. Six checkout-only CRLF artifacts under src are excluded from the commit. No client archives, binaries, credentials, database exports or private player records belong in this PR.
