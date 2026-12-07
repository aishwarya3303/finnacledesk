# Execution Plan: Module 5

## Files to Change

### `links.py` (modify)
Implement the four empty functions:

1. **`sign(payload: str, key: bytes) -> str`**
   - Use `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
   - Return `.hexdigest()` to get 64 lowercase hex characters

2. **`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`**
   - Build payload as `f"{claim_id}.{decision}.{expires_at}"`
   - Call `sign(payload, key)` to get signature
   - Return `f"{payload}.{signature}"`

3. **`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`**
   - Split token by dots, verify it has exactly 4 parts
   - Validate claim_id (non-empty, no dots), decision (must be "approve" or "reject"), expiry (all digits), signature (64 hex chars)
   - Reconstruct payload from first three parts and verify signature using `hmac.compare_digest()`
   - Check if `now >= int(expiry)` for expired status
   - Return appropriate tuple based on validation outcome

4. **`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`**
   - Execute one UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
   - Use cursor's `rowcount` to check if exactly one row was updated
   - Return `True` if rowcount == 1 (first click), `False` if rowcount == 0 (already decided)
   - Don't commit

## Tests to Write

No new tests. The locked test file `tests/test_module5.py` already covers all requirements:
- Signature generation correctness
- Token creation format
- Valid token acceptance
- Invalid token rejection (changed characters, wrong key, bad form)
- Expired token handling
- First click records decision
- Second click changes nothing
- Non-waiting claims unchanged

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module5.py` — verify all module 5 tests pass
2. `uv run pytest` — verify no regression in earlier modules
3. `uv run approvals.py list` — verify integration with approval system
4. `uv run approvals.py decide "<link>"` — verify end-to-end decision flow
5. `uv run check.py` — verify code quality

## What We Will Not Do

- Change any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Add logging or error messages to the four functions (they return error states, not exceptions)
- Validate the key length (assumed to be 32 bytes)
- Check if claim_id exists in the database (that's `approvals.py`'s responsibility)
- Add a web interface or CLI commands (already exist in given files)
- Implement token refresh or revocation (out of scope)

## Order of Implementation

1. `sign()` — foundation for all other functions
2. `make_token()` — depends on `sign()`
3. `check_token()` — depends on `sign()` for verification
4. `record_decision()` — independent, can be done in any order

This is one unit of work: four small, focused functions in a single file, implementable in one session.
