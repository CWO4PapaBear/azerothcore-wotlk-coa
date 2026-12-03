# Area 52 cumulative release source — December 3, 2026

This source snapshot preserves exact reviewed Development bytes for binary `b6a6b4bbb4060c1c18aaedb606c94e968d72097c7fc7a2140569c13a9094c9f8`. It includes cumulative changes since main bcac2a06 (Wind Rager), including already-deployed Cloud fixes. See provenance.json for exact source hashes, playerbots pin, binary/archive hashes and ordered Cloud migration identities. Production source has 34 differences from the Dec1 Cloud binary source (28 changed, 6 added, no deleted files).

Playerbots is unchanged from Cloud: apply the existing baseline patch and the already-integrated Wind Rager overlay. All 1,716 effective module hashes match the archived Development module. Binaries and private recovery/data exports are deliberately outside Git.

The four Cloud migration inputs are creation auras, aura icon/pricing, combined cosmetic pricing, then Master of Shadows world/progression. Deployment consolidates their net delta into one guarded transaction; provenance.json records the exact apply/rollback hashes. Those generated Cloud-specific SQL files remain in the private activation package. Never replay every pending migration blindly against an existing realm. Rollback preserves immutable revision3 and its adopters; the six-slot reader downgrade gate independently blocks incompatible old binaries after v2 revisions are written. Preserve Cloud player/account data, certifications, configuration and unrelated catalog history.

Verification: fresh tools/verify_all.py --stages source --base origin/main passed all 56 checks. Matching sealed native build/unit and focused harness evidence are retained in the release package. No gameplay was run. The original frozen files produced 70 C++/SQL style diagnostics: 69 inherited from Cloud and one new repeated blank line. The new finding is corrected in the source-only normalization. Remaining inherited style findings are documented; this is not a globally lint-clean claim. Exact deployment checksums remain retained separately.

A source commit is not Cloud activation, client-feed publication or a tester announcement. Those require their own transaction and remote receipts.

## Source-only normalization

The integration source normalizes CRLF, trailing horizontal whitespace and trailing empty lines, plus one newly introduced repeated blank line. This does not replace the frozen deployment archives or artifacts. source-normalization.json maps normalized bytes back to every original frozen hash; the reversible normalization patch is retained with the private release evidence. Ordered migration original deployed hashes remain unchanged in provenance.json. Source commit bytes and deployed artifact snapshot bytes are therefore intentionally distinct. Remaining inherited formatting findings are documented separately.
