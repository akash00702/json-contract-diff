"""Compare the shapes of two JSON documents, not their scalar values."""
import argparse
import json
import sys
from pathlib import Path

LIMIT = 1024 * 1024

def kind(value):
    if value is None:
        return "null"
    return {bool: "boolean", int: "integer", float: "number", str: "string",
            list: "array", dict: "object"}[type(value)]

def pointer(path, key):
    return path + "/" + str(key).replace("~", "~0").replace("/", "~1")

def compare(before, after, path=""):
    old, new = kind(before), kind(after)
    if old != new:
        yield ["type_changed", path, old, new]
    elif old == "object":
        for key in sorted(before.keys() | after.keys()):
            item = pointer(path, key)
            if key not in before:
                yield ["added", item, None, kind(after[key])]
            elif key not in after:
                yield ["removed", item, kind(before[key]), None]
            else:
                yield from compare(before[key], after[key], item)
    elif old == "array":
        for i in range(max(len(before), len(after))):
            item = pointer(path, i)
            if i >= len(before):
                yield ["added", item, None, kind(after[i])]
            elif i >= len(after):
                yield ["removed", item, kind(before[i]), None]
            else:
                yield from compare(before[i], after[i], item)

def object_from_pairs(pairs):
    out = {}
    for key, val in pairs:
        if key in out:
            raise ValueError("duplicate object key")
        out[key] = val
    return out

def reject_non_json(_):
    raise ValueError("non-JSON numeric constant")

def read_json(path):
    with Path(path).open("rb") as stream:
        content = stream.read(LIMIT + 1)
    if len(content) > LIMIT:
        raise ValueError("file exceeds 1 MiB")
    return json.loads(content.decode("utf-8"), object_pairs_hook=object_from_pairs, parse_constant=reject_non_json)

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    args = parser.parse_args(argv)
    try:
        changes = list(compare(read_json(args.before), read_json(args.after)))
    except (OSError, ValueError, RecursionError) as exc:
        print(f"Could not compare inputs: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(changes, indent=2, ensure_ascii=True))
    return int(bool(changes))

if __name__ == "__main__":
    raise SystemExit(main())
