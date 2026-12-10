import csv

from pathlib import Path


def infer_schema(path: str, sample_size: int = 100, delimiter: str = ",", encoding: str = "utf-8-sig",) -> dict:
    """Infer the schema of a CSV file based on a sample of its rows."""
    if sample_size < 1:
        raise ValueError("sample_size must be >= 1")

    with Path(path).open("r", newline="", encoding=encoding) as handle:
        reader = csv.DictReader(handle, delimiter=delimiter)

        if reader.fieldnames is None:
            raise ValueError("Input CSV is empty")

        observed_types = {name: set() for name in reader.fieldnames}

        for row_number, row in enumerate(reader):
            if row_number >= sample_size:
                break

            for name, value in row.items():
                observed_types[name].add(infer_scalar(value or ""))

    priority = {
        "boolean": 0,
        "integer": 1,
        "number": 2,
        "string": 3,
    }

    fields = [
        {
            "name": name,
            "type": max(types or {"string"}, key=lambda item: priority[item]),
        }
        for name, types in observed_types.items()
    ]

    return {
        "fields": fields,
        "sample_size": sample_size,
    }


def infer_scalar(value: str) -> str:
    """Infer the scalar type of a given value."""
    value = value.strip()

    if not value:
        return "string"

    if value.lower() in {"true", "false"}:
        return "boolean"

    try:
        int(value)
        return "integer"
    except ValueError:
        pass

    try:
        float(value)
        return "number"
    except ValueError:
        return "string"
