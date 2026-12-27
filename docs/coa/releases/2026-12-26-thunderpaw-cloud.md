# Cloud source reconciliation and Thunderpaw

This branch captures the deployed Cloud runtime source plus the Thunderpaw engineering repairs and regression fixtures. It includes accepted Cloud changes that were absent from the owner fork, including Featured enchant layout validation and Bound Qiraji mount corrections. Repository-only files are retained; no historical database migrations are replayed by this source branch.

Cloud activation uses binary SHA256 e9ad1e5ff783e9014d16c6e061626860f22cad525d8f6df2ce571d0f9f834f57. All78Thunderpaw entries passed engineering Verification; the combined82harness run and focused layout/status/wire/SQL/client archive gates pass. Source/style, native build and unit checks pass. Gameplay testing follows activation and is not an engineering prerequisite. The full runner reports INCOMPLETE only for unavailable gameplay configuration/modules; no gameplay validation or tester certification is claimed.

The four new world migrations are the Thunderpaw coefficient/proc/script changes. Build-specific metadata wire edits, binaries, proprietary client archives, runtime configuration, private captures, credentials and player databases are excluded from this branch. Offline GoogleTest bootstrap/cache edits are also excluded. Existing accepted Cloud source and pending Development/shared-client work are preserved.

This is a review branch, not a claim that the full reconciled tree has passed qualification against the older public-main baseline. Cloud source/artifact qualification is retained privately. Merge follows the established owner acceptance/integration policy.
