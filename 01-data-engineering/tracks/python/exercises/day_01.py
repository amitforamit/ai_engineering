"""Day 1 practice. Implement the function, then run this file."""


def deduplicate_records(records: list[dict]) -> list[dict]:
    """Keep the first record per ID, in order, using new top-level dicts.

    Do not mutate records. Required IDs are integers; missing IDs raise KeyError.
    Other fields contain scalar values for this exercise.
    """
    raise NotImplementedError("Your turn: implement the Day 1 contract.")


def check_solution() -> None:
    records = [
        {"id": 3, "name": "first"},
        {"id": 1, "name": "one"},
        {"id": 3, "name": "duplicate"},
        {"id": 2, "name": "two"},
    ]
    before = [record.copy() for record in records]
    result = deduplicate_records(records)
    assert result == [before[0], before[1], before[3]], "Keep first, in order"
    assert records == before, "Input must remain unchanged"
    assert result is not records, "Return a new list"
    assert all(
        output is not source for output in result for source in records
    ), "Return new top-level dictionaries"
    result[0]["name"] = "changed"
    assert records == before, "Output edits must not change input scalar fields"
    assert deduplicate_records([]) == [], "Handle empty input"
    assert deduplicate_records([{"id": 0}, {"id": 0}]) == [{"id": 0}]
    try:
        deduplicate_records([{"name": "missing id"}])
    except KeyError:
        pass
    else:
        raise AssertionError("A missing ID must raise KeyError")
    print("Day 1 checks passed. Now explain complexity and copy behavior.")


if __name__ == "__main__":
    check_solution()
