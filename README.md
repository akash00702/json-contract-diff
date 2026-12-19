# JSON Contract Diff

Compare two saved JSON responses before changing an API. The CLI reports added
and removed fields, changed JSON types, and positional changes in arrays. It
does **not** report changes to scalar values when their type is unchanged.

Requires Python 3.9+; no external dependencies.

```sh
python contract_diff.py before.json after.json
python -m unittest -v
```

Try comparing `{"id": 1, "active": true}` with
`{"id": "1", "active": true, "tags": []}`. The report includes a type change
at `/id` and the addition of `/tags`.

Output rows are `[change, JSON Pointer, old type, new type]`, with JSON null
for an absent side. The root pointer is the empty string. Arrays are compared
by index, so reordering heterogeneous arrays can report changes. Integers and
numbers with a decimal or exponent are intentionally distinguished. Files
must be UTF-8 JSON up to 1 MiB. This compares two examples; it does not infer
a schema or decide if a change is backward compatible.

Exit codes: `0` same shape, `1` changes found, `2` invalid input or a usage error.
All processing is local. Built with AI assistance using synthetic examples.
