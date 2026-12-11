# Wallet snapshot UI regression

Run through `tools/verify_all.py --stages harness --harness area52_account_wallet_snapshot_disabled_ui`.
The selected Python environment needs `lupa.lua51`, matching the existing repository Lua UI harness convention.
No Lua runtime is installed or downloaded by this test.

The checked-in fixtures contain the exact candidate CurrencyPanel and VanityStore Lua plus their retained TOC/SharedXML dependencies.
Every input is checked against its raw-byte SHA-256 before execution. To test the external candidate directly, set
`AREA52_WALLET_CLIENT_DIR` and `AREA52_WALLET_CLIENT_DEPENDENCIES`; the same hashes remain required.
Full prior assertions, including load order, uint64 precision, sender/token isolation, native fallback, realm reset,
retry behavior, disabled-state clearing and re-enabling, are preserved.
