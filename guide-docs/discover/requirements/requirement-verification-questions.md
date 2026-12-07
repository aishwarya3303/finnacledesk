# Requirements Verification Questions: Module 5

## Question 1: Token parsing strictness
When `check_token()` encounters a malformed token (wrong number of parts, non-numeric expiry, non-hex signature), should it:

**A. Return ("invalid", "", "") immediately without checking the signature (recommended)**
   - Faster, simpler logic
   - Invalid tokens are rejected before signature comparison
   
B. Try to extract what it can and check the signature anyway
   - More computation for invalid input
   
C. Raise an exception
   - Caller would need try/except blocks
   
D. Other (please describe)

**Recommendation:** A — validate the token's form first, then check the signature only if the form is correct. This matches the docstring's order (form checks, then signature check, then expiry check) and avoids wasting time on obviously broken input.

[Answer]: A

---

## Question 2: Claim ID pattern validation
The docstring says claim IDs "look like EXP-0035". Should `check_token()` enforce this pattern?

A. Yes, reject tokens where the claim_id doesn't match the pattern EXP-[digits]
   - Stricter validation
   - Protects against obviously wrong IDs
   
**B. No, accept any claim_id that doesn't contain a dot (recommended)**
   - The token format only requires that the claim_id doesn't break the dot-separated structure
   - The database lookup in `approvals.py` will catch IDs that don't exist
   
C. Other (please describe)

**Recommendation:** B — the docstring says claim IDs "look like" that pattern, giving an example rather than a strict rule. The token parser only needs to ensure the four-part dot-separated structure is intact. The database will reject IDs that don't exist.

[Answer]: A

---

## Question 3: Expiry boundary condition
When the current time exactly equals the expiry timestamp, should the token be:

**A. Treated as expired (recommended)**
   - The docstring says "now is at or after the expiry"
   - Clearer boundary: expired means >= expiry
   
B. Treated as still valid
   - Gives one extra second of validity
   
C. Other (please describe)

**Recommendation:** A — the docstring explicitly says "at or after", so `now >= expires_at` means expired.

[Answer]: A

---

## Question 4: Empty string handling
If `check_token()` receives an empty string or None, should it:

**A. Return ("invalid", "", "") (recommended)**
   - Treats it as a malformed token
   - Consistent with other validation failures
   
B. Raise an exception
   - Forces caller to validate before calling
   
C. Other (please describe)

**Recommendation:** A — an empty or missing token is just another form of invalid input.

[Answer]: A

---

## Question 5: Database error handling in record_decision()
If the UPDATE in `record_decision()` fails (e.g., foreign key violation, constraint error), should the function:

A. Catch the exception and return False
   - Treats errors as "not first click"
   - Might hide real problems
   
**B. Let the exception propagate (recommended)**
   - Caller (`approvals.py`) already has transaction handling
   - Database errors are exceptional, not part of normal "already decided" flow
   
C. Other (please describe)

**Recommendation:** B — the docstring doesn't mention error handling, so we follow Python's principle of letting exceptions propagate. The caller's transaction block (in `approvals.py`) will catch them, roll back, and re-raise.

[Answer]: A

---

## Question 6: Signature comparison timing
The requirement says to use `hmac.compare_digest()` to prevent timing attacks. Should this apply to:

**A. Only the signature comparison (recommended)**
   - The main security concern
   - Other comparisons (string parsing, expiry check) don't leak secret information
   
B. All string comparisons in check_token()
   - Would require compare_digest for decision name, claim_id, etc.
   - Unnecessary: those fields aren't secret
   
C. Other (please describe)

**Recommendation:** A — timing attacks matter when comparing secret-derived values (the signature). Comparing public fields like "approve" vs "reject" or checking numeric ranges doesn't need constant-time comparison.

[Answer]: A

---

## Assumptions

1. **The key is always 32 bytes:** The tests use `KEY = b"k" * 32`, and `approvals.py` creates a 32-byte key. We assume all keys are this length and don't validate it.

2. **UTF-8 encoding for HMAC input:** The `sign()` docstring says to encode the payload "as UTF-8" for HMAC. We'll use `payload.encode('utf-8')`.

3. **Lowercase hexadecimal:** The signature is "64 lower-case hexadecimal characters". We'll use `.hexdigest()` which returns lowercase by default.

4. **Token format is exactly four dot-separated parts:** `claim_id.decision.expiry.signature`. We reject tokens with fewer or more parts.

5. **Decision must be "approve" or "reject":** These are the only two values used in `approvals.py` and tested in `test_module5.py`.

6. **The expiry is a Unix timestamp (seconds since 1970):** The tests use values like `1_800_000_000`, which is a standard Unix timestamp.

7. **We don't validate that claim_id exists in the database:** That's `approvals.py`'s job (it checks the stored expiry matches). `check_token()` only validates the token's structure and signature.

8. **record_decision() assumes the connection has foreign keys enabled:** The schema references claims(claim_id), so the connection must have `PRAGMA foreign_keys = ON` (which `approvals.py` sets).
