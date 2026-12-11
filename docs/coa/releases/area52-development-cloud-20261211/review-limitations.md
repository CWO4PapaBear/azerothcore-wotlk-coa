# Source integration review limits

The Linux source-stage run reports 53 passed, 1 failed. The sole failure is change-boundary detection of seven historical CRLF SQL files. All seven are byte-for-byte equal to main and absent from the staged diff; hashes are in historical-sql-preservation.json. The initial Windows-mounted run timed out in test_verification.py; that test passes in the Linux copy. C++ and SQL lint pass after formatting-only fixes to one existing test and one pending SQL statement.

Native candidate build/unit and exact-core wallet offline evidence pass. A full cross-class conformance run for the complete catch-up PR has not been completed. Keep this PR in draft and do not merge or close the earlier PRs until final source-review/conformance qualification and supersession checks are complete. These limitations do not represent a failed stable activation preflight; that separate preflight passed.
