# Code Generation Plan: Module 5

## Implementation Steps

### Step 1: Import required modules
- [x] Add imports at the top of `links.py`: `import hmac` and `import hashlib`

### Step 2: Implement `sign()` function
- [x] Create HMAC object with `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return the hexadecimal digest (automatically lowercase)
- [x] Remove the `NotImplementedError` placeholder

### Step 3: Implement `make_token()` function
- [x] Build payload string: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to generate signature
- [x] Return full token: `f"{payload}.{signature}"`
- [x] Remove the `NotImplementedError` placeholder

### Step 4: Implement `check_token()` function
- [x] Handle empty/None input: return `("invalid", "", "")`
- [x] Split token by dots: `parts = token.split(".")`
- [x] Verify exactly 4 parts, return invalid if not
- [x] Extract: `claim_id, decision, expiry_str, provided_sig = parts`
- [x] Validate claim_id: non-empty and starts with appropriate pattern (or just non-empty per our decision)
- [x] Validate decision: must be exactly "approve" or "reject"
- [x] Validate expiry_str: all digits, convert to int
- [x] Validate signature: exactly 64 characters, all hex (0-9a-f)
- [x] Reconstruct payload: `f"{claim_id}.{decision}.{expiry_str}"`
- [x] Generate expected signature: `expected_sig = sign(payload, key)`
- [x] Compare using `hmac.compare_digest(provided_sig, expected_sig)`, return invalid if mismatch
- [x] Check expiry: if `now >= expiry`, return `("expired", claim_id, decision)`
- [x] Return `("ok", claim_id, decision)` if all checks pass
- [x] Remove the `NotImplementedError` placeholder

### Step 5: Implement `record_decision()` function
- [x] Execute guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
- [x] Get row count: `rowcount = cursor.rowcount`
- [x] Return `True` if `rowcount == 1` (first click won)
- [x] Return `False` if `rowcount == 0` (already decided or doesn't exist)
- [x] Remove the `NotImplementedError` placeholder

### Step 6: Run Module 5 tests
- [x] Execute `uv run pytest tests/test_module5.py -v`
- [x] Verify all tests pass
- [x] Fix any failures before proceeding

### Step 7: Run full test suite
- [x] Execute `uv run pytest`
- [x] Verify no regressions in earlier modules
- [x] Fix any failures before proceeding

### Step 8: Integration testing
- [x] Run `uv run approvals.py list` to see waiting claims with links
- [x] If no claims waiting, file RC-10: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`
- [x] Copy an Approve link from the output
- [x] Run `uv run approvals.py decide "<approve-link>"` and verify "Decision recorded: approved"
- [x] Run the same command again and verify "Decision already recorded"

### Step 9: Code quality check
- [x] Run `uv run check.py`
- [x] Verify all checks pass
- [x] Fix any issues before proceeding

## Verification Criteria

Each step must be completed and verified before moving to the next. The implementation is complete when:
- All module 5 tests pass
- All existing tests still pass
- Integration tests work end-to-end
- Code quality checks pass
- Only `links.py` has been modified
