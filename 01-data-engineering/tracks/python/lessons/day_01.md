# Day 1 — references, mutation, and safe deduplication

**Target:** Explain how Python names refer to objects, then transform records without changing the caller's data.

## Prerequisites and business context

You need basic familiarity with variables, lists, dictionaries, loops, and function calls. A dictionary stores key/value pairs; a list stores an ordered sequence. A pipeline might pass the same customer record to validation and auditing. If validation changes that record in place, auditing may see a changed value rather than the original. Today's topic explains that behavior and how to choose a copying contract.

Read the worked examples first if these ideas are new. Use the timed sections for the live session and revisit the examples afterward.

## Worked example: assignment versus copying

Run these lines in a Python REPL or a separate scratch file:

```python
source = {"id": 10, "status": "raw"}
alias = source
alias["status"] = "checked"
print(source["status"])  # checked

independent = source.copy()
independent["status"] = "published"
print(source["status"])       # checked
print(independent["status"])  # published
print(alias is source)        # True
print(independent is source)  # False
```

Step 1 creates one dictionary. Step 2 binds a second name to that same dictionary. Step 3 replaces a value in the shared dictionary, so reading through either name sees `checked`. The copy creates a second dictionary. Replacing a scalar field in that second dictionary does not replace the corresponding field in the first.

Equality and identity answer different questions:

```python
a = [1, 2]
b = [1, 2]
print(a == b)  # True: equal contents
print(a is b)  # False: different list objects
```

## Worked example: nested values

```python
import copy

source = {"tags": ["raw"]}
shallow = source.copy()
deep = copy.deepcopy(source)
shallow["tags"].append("checked")
print(source["tags"])  # ['raw', 'checked']
print(deep["tags"])    # ['raw']
```

The shallow copy creates a new dictionary but shares the nested list. `append` changes that shared list. For this ordinary nested structure, the deep copy creates a separate nested list, so it retains its original contents. Copy only as deeply as the ownership contract requires; copying a large object graph can add substantial work and memory use.

The baseline example below prints `1` and `['raw', 'validated']`: its outer lists differ, but the first dictionary and its nested list remain shared. A tuple similarly fixes its references, rather than freezing the objects they refer to: `items = ([1],)` permits `items[0].append(2)`, while replacing `items[0]` is disallowed.

## Step-by-step exercise workflow

1. Open a terminal at `I:\Learning\ai_engineering`.
2. Run `python --version`. The exercise annotations require Python 3.9 or newer. If `python` is unavailable, check whether `py` is your installed launcher and use it consistently.
3. Open `01-data-engineering/tracks/python/exercises/day_01.py` and read the function contract and checks.
4. Replace only the function's `NotImplementedError` with your implementation. Keep the checks available for feedback.
5. Run `python 01-data-engineering/tracks/python/exercises/day_01.py` from the repository root.
6. Initially, `NotImplementedError` is expected. After implementing, an assertion identifies a contract that is not satisfied. Read its message and the corresponding input before changing code.
7. Success prints `Day 1 checks passed. Now explain complexity and copy behavior.` Passing these fixture checks is a starting point; also inspect the implementation for unintended mutation.
8. Record your answers and feedback in `01-data-engineering/tracks/python/PROGRESS.md`.

## Interview reasoning example

Question: "Is a shallow copy enough to isolate pipeline records?"

Answer: "It depends on the ownership contract. A shallow dictionary copy isolates replacement of its top-level fields. Nested mutable objects remain shared, so mutating a nested list can still affect the source. I would identify which fields the downstream step may mutate, then choose explicit reconstruction, selective copying, or deep copying where appropriate."

For deduplication, reason about `n` input records, `u` distinct IDs, and record width. A set-based approach uses expected constant-time membership for ordinary well-behaved keys. Copying dictionaries adds work proportional to copied fields, so do not describe the whole function as simply O(n) without stating a bounded-width assumption. Tracking distinct IDs still grows with `u`, even if records arrive through a generator.

## Minutes 0–5: baseline

Before running anything, predict both outputs and explain why:

```python
original = [{"id": 1, "tags": ["raw"]}]
copied = original.copy()
copied.append({"id": 2, "tags": []})
copied[0]["tags"].append("validated")
print(len(original))
print(original[0]["tags"])
```

Also answer: Why can a tuple contain an object whose contents can change?

## Minutes 5–12: concept

Assignment binds a name to an object; it does not copy that object. A list is mutable. `list.copy()` creates a new outer list whose elements still refer to the original objects. Appending to the copied outer list does not append to the original list. Mutating a shared nested object is visible through both lists.

`==` compares values according to the type's equality behavior; `is` compares object identity. Use `is None` for the singleton `None`, and use `==` for ordinary value comparisons.

A shallow copy duplicates one container level. `copy.deepcopy()` recursively copies supported nested objects, but may be expensive and is not a universal strategy for resources such as open connections. Choose copy depth from the ownership contract.

Production connection: mutating a record shared by multiple pipeline steps can make results depend on execution order. Explicit ownership and small transformations make this easier to reason about.

## Minutes 12–25: exercise

Implement `deduplicate_records` in `../exercises/day_01.py`.

Contract:

- Input: a list of dictionaries with a required integer `id`; other fields are scalar values for this exercise.
- Keep the first occurrence of each ID, preserving encounter order.
- Return a new list containing new top-level dictionaries.
- Do not modify the input list or its dictionaries.
- Empty input returns an empty list. Missing `id` raises `KeyError`.
- Assume IDs satisfy the integer contract; no coercion or extra validation is required today.

Example: IDs `[3, 1, 3, 2]` become `[3, 1, 2]`, keeping the first record for ID 3.

Try without hints first. If stuck, consider how a set can track IDs already encountered. Run the exercise checks after implementing it.

## Minutes 25–30: explain and reflect

1. Why is copying only the output list insufficient here?
2. What time and extra-space complexity does your solution have? Include output storage and assumptions about hash lookups.
3. If records contained nested lists, what would your copy contract guarantee?
4. What changes if the input cannot fit in memory? Would a generator alone bound the memory needed to track every distinct ID?
5. What changes if the business asks to keep the latest event per ID? Clarify event time, ties, ordering, and late arrivals before proposing code.

Record what you could explain unaided in `../PROGRESS.md`. Bring your code and answers to the mentoring session; we will review them before Day 2.

## Explained interview and review answers

Attempt the questions aloud first, then compare with these answers. These explanations are available for independent study; you do not need to wait for a mentoring session.

### Baseline: what does the copying example print, and why?

**Interview answer:** It prints `1` and `['raw', 'validated']`. The outer lists are different, but their first element refers to the same dictionary and nested list.

**Reasoning:** First, `original.copy()` creates a second list and copies element references into it. Appending a second dictionary changes only that second list, leaving `len(original)` at one. Next, indexing `copied[0]` reaches the original shared dictionary. Appending to its `tags` list changes the nested object seen through both names.

**Example:** `copied is original` is false, while `copied[0] is original[0]` is true. A common mistake is assuming that a new outer container implies that every nested object is new.

### Baseline: why can a tuple contain an object whose contents can change?

**Interview answer:** Tuple immutability prevents changing its element references; it does not recursively make referenced objects immutable.

**Reasoning:** In `items = ([1],)`, the tuple holds a reference to a list. `items[0].append(2)` mutates that list without replacing the tuple element. By contrast, `items[0] = [3]` attempts to replace the reference and raises `TypeError`.

**Example:** After the append, printing `items` gives `([1, 2],)`. Do not assume a tuple is always hashable either: a tuple containing a list cannot be used as a dictionary key because that list is unhashable.

### Interview reasoning: is a shallow copy enough to isolate pipeline records?

**Interview answer:** It isolates top-level field replacement, but nested mutable values remain shared. The required copy depth depends on what downstream code may change.

**Reasoning:** Identify which objects are shared, identify the planned mutations, then copy the required levels. `record.copy()` is enough for replacing scalar fields under today's contract. If code appends to a nested `tags` list, copy that list too or use another deliberate reconstruction strategy.

**Example:** `new = {**record, "tags": record["tags"].copy()}` separates that particular nested list, but objects inside it could still be shared. Deep copying everything can be expensive and may not suit external resources; define ownership before choosing a strategy.

### Review 1: why is copying only the output list insufficient?

**Interview answer:** The contract requires new record dictionaries as well as a new list. Reusing dictionary objects would let output edits modify the input.

**Reasoning:** Container identity and element identity are separate. A new result list can still contain `records[0]` itself. The caller can then change a field through that shared reference.

**Example:** `output = [records[0]]; output[0]["name"] = "changed"` also changes the original record. Creating a shallow dictionary copy for each retained record is sufficient for today's scalar-valued fields; copying just the list is not.

### Review 2: what are the time and extra-space costs?

**Interview answer:** For a set-based implementation with bounded-width records and ordinary expected hash lookup behavior, time is O(n), and extra space including the output is O(u), where `n` is input count and `u` is distinct ID count.

**Reasoning:** Each of the `n` records needs an ID lookup and membership check. Only the first `u` records for distinct IDs are copied. More precisely, if `C` is the total number of dictionary entries copied into output, expected time is O(n + C) and extra space is O(u + C). With a bounded record width, `C` is O(u), and `u` cannot exceed `n`.

**Example:** One million inputs with ten distinct IDs still require scanning one million records, but retain only ten IDs and ten copied dictionaries. If dictionaries have many fields, copy cost matters. Set membership is expected constant time, not a universal worst-case guarantee, and the bound assumes the set-based approach rather than a repeated linear list search.

### Review 3: what does the copy contract guarantee for nested lists?

**Interview answer:** New top-level dictionaries isolate field reassignment, but shallow copying alone does not isolate changes inside nested lists.

**Reasoning:** Copying a dictionary copies its values' references. Assigning a new list to an output field changes only the copied dictionary; appending to the existing shared list changes the nested object visible through both dictionaries.

**Example:** With `out = source.copy()`, `out["tags"] = ["new"]` leaves the source field intact, whereas `out["tags"].append("new")` affects the shared list. Today's exercise assumes scalar fields; if that changes, explicitly renegotiate the mutation contract rather than silently promise deep independence.

### Review 4: what if the input cannot fit in memory? Is a generator enough?

**Interview answer:** Streaming input and output can avoid retaining every record, but exact deduplication across all previously seen IDs still needs growing state or an external strategy.

**Reasoning:** An iterator reads records incrementally. A generator can emit retained records incrementally. However, to reject an ID seen arbitrarily far back, the process must remember it. An in-memory set therefore grows with the number of distinct IDs even when records are streamed.

**Example:** With a billion unique IDs, yielding records one at a time does not stop the seen-ID set from growing. Alternatives include an indexed external store, external sorting, or hash partitioning with bounded processing per partition. Windowed deduplication bounds history only if the business accepts its time boundary; approximate structures can reject valid records through false positives.

### Review 5: what changes when keeping the latest event per ID?

**Interview answer:** Define "latest" and deterministic tie handling first. Then retain the best event under that ordering rather than retaining the first occurrence.

**Reasoning:** Agree whether latest means event time, ingestion time, or source version. Normalize timestamp interpretation, define how equal values are resolved, and specify output ordering. Maintain the current winner per ID and replace it when a greater agreed ordering key arrives. Do not assume arrival order equals business event order.

**Example:** An event for ID 7 at 10:05 can arrive before one at 10:00. Last-arrival-wins would incorrectly choose 10:00 under an event-time rule. In streaming processing, late events may require updates to already published results; bounded state requires a lateness or retention policy. A dictionary of winners still grows with the number of distinct IDs.
