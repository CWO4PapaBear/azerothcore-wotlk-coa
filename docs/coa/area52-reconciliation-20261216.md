# Area 52 December reconciliation

Cloud release area52-reconciliation-20261216-r1. The integration preserves upstream history and Area 52 gameplay changes. Shared login compatibility uses the existing client. The host enables matching-record and Vanity filtering. No diagnostic logging or delayed spell queue is included in this candidate.

The server build used the phase 7 tree 35ba3c921a1591d2ca8346bdaa1f99b63db479d3 with the Carnage and login overlays reflected here. Playerbots used the separate featured-defias-module-20261125 input with local Playerbots.cpp and TravelMgr.cpp overlays. Keep operational bundles outside Git.

## Verification

The linked suite passed 6,903 tests. An isolated Development copy exercised migration and restoration. The Cloud cutover passed migration ledger, price catalog and service readiness checks. The launcher accepted the live manifest and the Featured catalog worker resumed. This does not establish in-game acceptance. The remaining world-entry pause and the upstream Eternal Curse low-level reset case are unresolved.

[Tester client revision](https://github.com/CWO4PapaBear/Area52-FreePick-Client/commit/92c9d4e3ce32f8634eea974abde39b321aba82dd) · [Release notes](https://github.com/CWO4PapaBear/Bear-Cave-Launcher/blob/main/docs/publication/area52-reconciliation-20261216-r1/notes.md)

## Ordered migrations and artifact SHA-256 values

The first four entries are in execution order. Host-specific build data and database snapshots stay outside source control.

- gameplay.sql 56aaf0f2fe65580710bae8ae06486ca5eaf4557405e700d907a3766bed62ece4
- incoming-auth.sql 0cc880c25601e54353ce85757eec89344f4ec7137a741b374c09645ce4f37af5
- incoming-characters.sql a05678b93ba27646724eef8f63d12c658984349ae4c05931952b15db845348a0
- incoming-world.sql 588473928740eae4ceebe650448e6b504d0aec15d0429540c84038c6358966c6
- worldserver aaeeb088e2b24b12e4195cd9fde8a6522adff96950216be44654b0b81198893f
- authserver b72818e2d4c10b131dfe535d7e179f1cad5f68f02a5c44e39c630360d68ef67e
- catalog.bin 81983cdb36a28cae8688cc503e56cb76387378a84ad386ce78c1f907c085d217
- verified-access.json 1d71b1995c224bc8b9f2912957fc5cf56c8361e64624fec8abe1e54def1a6e38
- phase4/candidate.cpp 1b3d80facec154fe4cb5884ce436a7294f41d7f8efb3591060df46aaeab15b04
- phase4/TravelMgr.cpp 19c3b55bf1bfc0e88b897998ccca35579bc255d529d1ff981174738b5130ee02
- cloud-release-1216/tester/manifest.json 9f50c722b6da5e08afa857f3abea8cb526e5cbb28cd293eb255f544169002d16
