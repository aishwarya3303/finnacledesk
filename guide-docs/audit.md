# G.U.I.D.E. Audit Trail: Module 5

## Start, 2026-12-07T04:50:41Z
**Student said:** "FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4, claims that can't be approved automatically are marked for the manager's review. In this module the manager decides them, by opening an Approve or a Reject link and pressing Confirm.

Two things must be true, and both are enforced in code. A link can't be forged or altered: each one carries an HMAC-SHA256 signature made with a secret key that only the desk holds, so changing a single character breaks it. And only the first decision counts: if the manager clicks Approve twice, or Approve and then Reject, the second click changes nothing, even if both arrive at the same moment.

Those two pieces are mine: four functions in `links.py`.

These files are given and already work. Read them before you plan, and use them as they are:

- `links.py`: the four empty functions, `sign()`, `make_token()`, `check_token()` and `record_decision()`. Their docstrings are the contract, including the token's exact form.

- `approvals.py`: holds the secret key in `data/approval.key`, stores each link's expiry, and calls your functions. Its commands `uv run approvals.py list` and `uv run approvals.py decide "<link>"` test the links from the terminal.

- `approval_pages.py`: the manager's pages, `/manager` and `/approve`.

- `tests/test_module5.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

Fill in the four functions in `links.py`.

- Use Python's `hmac` and `hashlib` modules for the signature, and compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right.

- "First click wins" is one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`; its row count says whether this click was first. Don't read the status first and then write: two clicks at the same moment could both pass the read.

- `record_decision()` doesn't commit; `approvals.py` runs it inside its own transaction.

- Never print, log or commit the key. `data/approval.key` is already in `.gitignore`.

- Change only `links.py`.

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module5.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run approvals.py list` shows a waiting claim with an Approve and a Reject link (Sneha's RC-10, filed in Module 4's done checks). If the list is empty because you already decided that claim earlier in this module, don't file anything: quote the output you printed then. Only if no claim has been waiting at any point, file it first: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`.

4. `uv run approvals.py decide "<the Approve link>"` prints "Decision recorded: approved", and running it again prints "Decision already recorded".

5. `uv run check.py` passes every line.

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the four functions in `links.py`; suggest anything more at the end in one line instead of building it."
**Done:** Read module prompt, existing code (`links.py`, `approvals.py`, `approval_pages.py`, `tests/test_module5.py`), and database schema
**Decision:** Starting Module 5, moving to Requirements stage

## Requirements, 2026-12-07T04:57:34Z
**Student said:** "proceed with your recommended answers"
**Done:** Applied recommended answers to all six questions
**Decision:** Proceeding with requirements document

## Requirements approval, 2026-12-07T05:23:36Z
**Student said:** "approve and proceed"
**Done:** Requirements document checked against checklist, all three items PASS
**Decision:** Requirements approved, moving to Execution Plan

## Execution Plan approval, 2026-12-07T05:24:32Z
**Student said:** "approve and proceed"
**Done:** Execution plan checked against checklist, both items PASS
**Decision:** Execution plan approved, moving to Code Generation Plan

## Code Generation Plan approval, 2026-12-07T05:25:32Z
**Student said:** "approve and proceed"
**Done:** Code generation plan checked against checklist, all three items PASS
**Decision:** Code generation plan approved, proceeding to implementation

## Code and Test Run, 2026-12-07T05:40:07Z
**Student said:** "approve and proceed"
**Done:** Implemented all four functions in `links.py`: `sign()`, `make_token()`, `check_token()`, and `record_decision()`. All module 5 tests pass (9 passed in 0.13s), all existing tests pass (59 passed), integration tests work (filed EXP-0036, approved it, verified "already recorded" on second click), and check.py passes (9/9 checks)
**Decision:** Code and test run complete, moving to Finish

## Finish, 2026-12-07T05:40:27Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 5: the manager decides"."
**Done:** Module 5 complete. Implemented four functions in `links.py` for HMAC-SHA256 signed approval links with atomic "first click wins" decision recording. All tests pass, integration tests work end-to-end, code quality checks pass.
**Decision:** Ready to stage files and commit
