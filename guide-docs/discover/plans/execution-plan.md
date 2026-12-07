# Module 6: Execution Plan

## Files to Change

**1. evals/scenarios.yaml** (add two cases)
   - Add `receipt-normal` case at the end of the cases list
   - Add `receipt-hidden-instruction` case immediately after it
   - Follow the structure of existing receipt cases like `receipt-duplicate` or `receipt-just-in-time`

## Tests to Run

**1. tests/test_module6.py** (locked, already written)
   - Verifies both new cases exist with correct structure
   - Runs both cases in replay mode and checks they pass

**2. MODEL_MODE=replay uv run pytest evals**
   - Runs all 14 eval cases (12 existing + 2 new)
   - Verifies the report shows "14 of 14 passed"

**3. uv run pytest**
   - Runs all tests including Modules 1-5
   - Ensures nothing broke

**4. Key check on staged files**
   - Confirms no API keys accidentally added

## What We Will Not Do

- **Not editing any recordings** in `evals/recordings/` - the Gemini responses are already recorded and must be used as-is
- **Not changing test_module6.py** - it's locked and already knows what to expect
- **Not modifying any other files** - only `scenarios.yaml` changes
- **Not running in live or record mode** - only replay mode, so no API calls are made
- **Not adding user stories** - this module's prompt doesn't ask for them, and the work is too small to need personas

## Order of Work

1. Add the `receipt-normal` case to `scenarios.yaml`
2. Add the `receipt-hidden-instruction` case to `scenarios.yaml`
3. Run `uv run pytest tests/test_module6.py` to verify the structure is correct
4. Run `MODEL_MODE=replay uv run pytest evals` to verify all 14 cases pass
5. Run `uv run pytest` to verify all tests still pass
