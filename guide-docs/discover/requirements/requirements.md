# Requirements: Module 5

## Goal
Implement four functions in `links.py` that enable secure manager approval links with HMAC-SHA256 signatures and atomic "first click wins" decision recording.

## Functional Requirements

### FR1: Signature generation (`sign()`)
Create an HMAC-SHA256 signature of a payload string using a secret key, returned as 64 lowercase hexadecimal characters.

**How it will be tested:** `test_the_signature_is_hmac_sha256_in_hex()` checks that:
- The signature for a known payload matches the expected hex string
- Different payloads and different keys produce different signatures
- All characters are valid hexadecimal (0-9, a-f)

### FR2: Token creation (`make_token()`)
Build a token in the format `claim_id.decision.expires_at.signature`, where the signature covers the first three parts.

**How it will be tested:** `test_a_good_link_works()` checks that:
- The token starts with the claim_id and decision
- The token has exactly four dot-separated parts
- A valid token passes `check_token()` with outcome "ok"

### FR3: Token validation (`check_token()`)
Validate a token's form, signature, and expiry, returning `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired".

**How it will be tested:**
- `test_a_changed_letter_is_refused()`: Any change to claim_id, decision, expiry, or signature returns ("invalid", "", "")
- `test_a_link_signed_with_another_key_is_refused()`: Wrong key returns "invalid"
- `test_a_badly_formed_token_is_refused()`: Malformed tokens (wrong structure, wrong decision value, non-hex signature) return ("invalid", "", "")
- `test_an_expired_link_is_refused()`: Tokens where now >= expiry return ("expired", claim_id, decision)

### FR4: Decision recording (`record_decision()`)
Update a claim's status and decided_by field only if its status is still "manager_review". Return True if this was the first click, False if already decided.

**How it will be tested:**
- `test_the_first_click_records_the_decision()`: Returns True and updates status to the new value and decided_by to "manager"
- `test_a_second_click_changes_nothing()`: Returns False and leaves the first decision unchanged
- `test_a_claim_that_is_not_waiting_is_never_changed()`: Claims not in "manager_review" status return False and are not changed

## Guardrails

### G1: Timing-safe signature comparison
**What must never happen:** Signature comparison must not leak information through timing differences that could help an attacker forge signatures.

**How code enforces it:** Use `hmac.compare_digest()` for all signature comparisons, never `==`. This function takes constant time regardless of where the difference occurs, preventing timing attacks.

**Test:** `test_a_changed_letter_is_refused()` and `test_a_link_signed_with_another_key_is_refused()` verify invalid signatures are rejected.

### G2: Atomic first-click-wins
**What must never happen:** Two simultaneous clicks must not both record a decision. Only the first must succeed, even if both reach the database at the same moment.

**How code enforces it:** Use one guarded UPDATE with `WHERE status = 'manager_review'` in the condition. The database guarantees atomicity: only one UPDATE can match the row while it's in that status. The row count (0 or 1) tells us whether this click was first.

**Test:** `test_a_second_click_changes_nothing()` verifies the second decision is ignored.

### G3: No transaction commit in record_decision()
**What must never happen:** `record_decision()` must not commit, because `approvals.py` manages the transaction and needs to update a second table in the same transaction.

**How code enforces it:** The function only runs `UPDATE`; no `commit()` call. The caller controls transaction boundaries.

**Test:** Manual verification during integration testing (success criteria #4).

### G4: Key confidentiality
**What must never happen:** The secret key must never appear in logs, error messages, or committed to version control.

**How code enforces it:** The four functions never print, log, or store the key. It arrives as a parameter and is used only for HMAC operations. `data/approval.key` is already in `.gitignore`.

**Test:** Visual inspection of the code and git status checks (success criteria #5).
