import sys,unittest
sys.path.insert(0,'/mnt/c/Users/danie/Documents/Codex/2026-10-13/i-want-to-review-every-ability/client-source/tests')
suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in ("test_development_server_dbc","test_development_client_activation","test_development_revision_recovery_execution"))
assert unittest.TextTestRunner(verbosity=1).run(suite).wasSuccessful()
