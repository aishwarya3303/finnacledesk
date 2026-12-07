# G.U.I.D.E. State: Module 5

**Current stage:** Finish
**Completed stages:** Requirements, Execution Plan, Code Generation Plan, Code and Test Run

## Module 5: Signed approval links and "first click wins"

This module fills in four functions in `links.py`:
- `sign()`: HMAC-SHA256 signature
- `make_token()`: build a signed token
- `check_token()`: validate token form, signature, and expiry
- `record_decision()`: atomic "first click wins" database update
