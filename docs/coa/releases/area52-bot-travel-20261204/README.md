# Cloud bot-travel crash repair

Three December 4 disconnects shared an invalid map-table read in WorldPosition::getMap().
The deployed playerbots source called Instanceable() without checking the map entry.
The repair rejects missing entries, returns INVALID_HEIGHT for absent maps, and guards travel/object callers.
Valid continent and instance lookup behavior is preserved; no fallback map or teleport is introduced.

Apply playerbots.patch to the previous released module, or overlay the included exact TravelMgr.cpp.
The previous file SHA-256 is 626f31eb806b926524c59eae9cbef0ac1e09f41b6ca486c59641e9fe33fcf9a0.
Provenance pins the resulting source, module archive and deployed executable. Other module files and server
production files were unchanged from the December 4 Cloud release. No SQL migrations or client update are needed.

Run tools/verify_all.py --stages harness --harness area52_bot_map_guard to exercise the extracted production
map and height functions with UBSan. It covers unset/unknown maps, valid continents/instances and unloaded maps.
This adapter does not reproduce live bot movement, concurrent map lifetime or every guarded object caller.
The optimized deployed executable was inspected for bounds and null branches at the original crash location.
The first build reused a stale object and was rejected; the subsequent actual recompilation passed build/unit.
Rollback and stable preflight passed before Cloud activation. Previous container retained for rollback.

Cloud activation completed December 4; database and auth services were not restarted. Crash capture recognizes
the replacement worldserver. Sustained bot-load monitoring remains separate; this is not a claim that every
possible restart cause is eliminated. Pending Locust Ranger/Featured Call Pet changes are excluded.
