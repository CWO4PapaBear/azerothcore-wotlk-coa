# Area 52 combined Cloud release

Source reconciliation for the deployed Locust Ranger, Featured pets, Runeforging, Dominate Undead, pet cleanup, Manastorm and Camping release. Existing Area 52 mechanics and Cloud bot repair remain in place. Exorcist prerequisites are included where main still lacks PR #131.

Native build/unit and focused offline mechanics passed on the exact deployed source. The SQL apply/rollback fixture used captured Cloud schemas and scoped rows. No gameplay certification is claimed. The Cloud binary and launcher delivery, catalog handoff and Discord receipt were verified independently.

New SQL is in pending_db_world. Do not automatically replay the migration files on an already deployed realm; reconcile their final rows first. The deployment used an ordered, guarded transaction rather than replaying historical migrations. Automatic failure rollback retains additive Manastorm cache definitions so earned rewards remain represented. Pending new-ID deliveries require the repaired binary to resume. Pet cleanup performed by normal unlearning is permanent.

Playerbots retains its existing pinned source and Cloud TravelMgr correction; no bot population change. Binaries, private configuration, character/account data and credentials are excluded from this PR.
