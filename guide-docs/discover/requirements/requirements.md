# Requirements: Module 2 - RAG over the handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk must find relevant handbook rules, give them to Gemini as context, and show only verified sources — never made-up rule IDs like FIN-099 that the search didn't find.

## Functional Requirements

### FR1: Split handbook into searchable passages
The handbook must be split into 12 individual passages, one per rule. Each passage contains:
- `rule_id`: The rule's identifier (e.g., FIN-001, AUTO-001)
- `title`: The rule's title (e.g., "Meals")
- `text`: The rule's content, from the end of its heading to the start of the next heading
- `full_content`: The embedded text in format `"{rule_id} {title}\n\n{text}"`

**How tested:** `test_the_handbook_splits_into_its_12_rules()` verifies 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 contains "2,500" but not "FIN-003", proving text boundaries are correct.

### FR2: Search by semantic similarity
Given a question, return the TOP_K (5) most relevant passages, ordered by similarity score from best to worst. Each result includes the passage fields plus a `score` from 0 to 1, where 1 means most similar (calculated as `1 - cosine_distance`, clamped to 0-1 range).

**How tested:** `test_the_closest_rule_comes_first()` verifies the fake embedder points to FIN-003 and that rule appears first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` confirms descending order, 0-1 scores, and all required fields present.

### FR3: Filter citations to verified sources only
When Gemini's reply mentions rule IDs, show as sources only the IDs that the search actually found, in the order the reply first names them. Rule IDs the search never found (like FIN-099) must never appear as sources, even if Gemini mentions them.

**How tested:** `test_only_rule_ids_the_search_found_are_kept()` checks a reply mentioning FIN-099 and FIN-001 returns only FIN-001 when search found [FIN-001, FIN-003]. `test_a_made_up_rule_is_never_shown_as_a_source()` confirms handler integration: a reply citing FIN-001 and FIN-099 shows only FIN-001 in citations.

## Guardrails

### G1: No hallucinated sources
**What must never happen:** A rule ID that the search didn't find appearing as a cited source in the response.

**How code enforces it:** `found_rule_ids()` checks each rule ID in the reply against the `passages` list. Only IDs with `passage["rule_id"]` matching are returned. Handler then filters `passages` to only include those with rule_id in the returned list.

**Testing:** Test "made-up rule is never shown as a source" explicitly gives FIN-099 in reply but not in search results, verifying it's excluded from citations.

### G2: Preserve rule boundaries
**What must never happen:** One rule's text including content from the next rule, causing wrong context to be embedded and retrieved.

**How code enforces it:** `split_into_rules()` uses regex to find heading positions, then slices text from the end of one heading to the start of the next. Text is stripped to remove whitespace but never extends past the boundary.

**Testing:** Test "each rule has its id title and text" verifies FIN-001 text contains "2,500" (from FIN-001) but not "FIN-003" (the next rule's ID).

### G3: Score range validity
**What must never happen:** Similarity scores outside 0-1 range, breaking confidence calculations in handler.

**How code enforces it:** Score calculation uses `max(0, min(1, 1 - distance))` to clamp results even if Chroma returns unexpected values.

**Testing:** Test "passages are best first with all their fields" asserts `all(0.0 <= s <= 1.0 for s in scores)`.

## Implementation Boundaries

**What we're building:**
- `split_into_rules()` in `build_index.py`
- `search()` in `handbook_search.py`
- `found_rule_ids()` in `handbook_search.py`

**What we're NOT changing:**
- Given helpers: `open_collection()`, `embed_question()`, download, embedding, storage
- Handler logic, UI, tests
- Chroma version (stays 1.5.9)
- Environment variable handling

## Success Criteria

1. All tests in `tests/test_module2.py` pass (live test skipped)
2. `uv run build_index.py` outputs "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 with no invalid sources
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. `uv run check.py` passes all checks
