# Execution Plan: Module 2

## Files to Change

### 1. `build_index.py` - Add `split_into_rules()`
**What changes:** Implement the function that splits cleaned handbook text into individual rule passages.

**Why:** This converts the raw markdown into structured passages that can be embedded and stored in Chroma. Each rule becomes one searchable document.

**How:** 
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings and their positions
- For each match, extract rule_id (group 1) and title (group 2)
- Slice text from current heading's end to next heading's start (or EOF)
- Strip whitespace and build the full_content field
- Return list of dicts with rule_id, title, text, and full_content

### 2. `handbook_search.py` - Add `search()`
**What changes:** Implement the function that finds the TOP_K most similar passages to a question.

**Why:** This is the core RAG retrieval step that finds relevant handbook rules before asking Gemini.

**How:**
- Call `embed_question()` to convert the question to a vector
- Call `open_collection()` to get the Chroma collection
- Use `collection.query(query_embeddings=[embedding], n_results=TOP_K)` to search
- Extract the nested results (Chroma returns `[[ids]], [[distances]], [[metadatas]]`)
- For each result, build a dict with metadata fields plus `score = max(0, min(1, 1 - distance))`
- Return the list of passage dicts

### 3. `handbook_search.py` - Add `found_rule_ids()`
**What changes:** Implement the function that filters rule IDs to only those the search actually found.

**Why:** This prevents hallucinated sources from appearing in citations. Gemini sometimes invents rule IDs; we must filter them out.

**How:**
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- Build a set of valid IDs from `passages`: `{p["rule_id"] for p in passages}`
- Filter the found IDs to only those in the valid set
- Preserve first-occurrence order by tracking seen IDs
- Return the filtered list with no duplicates

## Tests to Write

No new tests needed. The locked tests in `tests/test_module2.py` cover:
- Handbook splitting (12 rules, correct boundaries)
- Search functionality (closest first, scores 0-1, all fields present)
- Citation filtering (only real IDs kept, made-up IDs excluded)
- Handler integration (end-to-end with fake embedder)

If desired, I could add extra tests in a new file for edge cases like:
- Empty handbook
- Malformed headings
- Very similar passages

But this is optional and outside the module's core scope.

## What We Will NOT Do

- Change the given helpers: `open_collection()`, `embed_question()`, download, cleaning, embedding generation, or Chroma storage
- Modify `handler.py`, `main.py`, `ui/`, or `gemini_client.py`
- Touch the locked test file `tests/test_module2.py`
- Change library versions (Chroma stays 1.5.9)
- Add new dependencies
- Implement conversation history (Module 1 left it unused; Module 2 continues that)
- Add logging beyond what exists (the given code already logs at appropriate points)

## Execution Order

1. Implement `split_into_rules()` in `build_index.py`
2. Implement `search()` in `handbook_search.py`
3. Implement `found_rule_ids()` in `handbook_search.py`
4. Run tests to verify each function works in isolation and integration
5. Run `build_index.py` to create the actual index
6. Test through CLI with real questions

This order allows testing each piece independently before integration.
