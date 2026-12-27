# December integration candidate

Playerbots remains an external optional module. To reproduce this build, start at
dee80f00f06205a9dcfa2b1d04357cdd469efbba with the November Featured Defias inputs.
Keep the Wind Rager profile and generic context changes. Overlay
../area52-bot-travel-20261204/playerbots-overlay/ on the module root. Apply
playerbots-database-hooks.patch with git apply from that root before configuration.

The adapter uses the shared module database lifecycle. It reports the Playerbots
revision in the module map without replacing other modules' entries. No realm
settings, player data or bot policies change. Reverse the adapter with git apply -R
when returning to the earlier database hook interface.

Expected SHA-256 after applying the overlays

- src/Script/Playerbots.cpp 1b3d80facec154fe4cb5884ce436a7294f41d7f8efb3591060df46aaeab15b04
- src/Mgr/Travel/TravelMgr.cpp 19c3b55bf1bfc0e88b897998ccca35579bc255d529d1ff981174738b5130ee02

No deployment authorization is implied. The offline migration rehearsal starts from
a reconstructed installation. A clean bootstrap and an upgrade from an actual
installation require their own checks, including module assets and client data.
