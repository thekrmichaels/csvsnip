import csv

from contextlib import ExitStack
from pathlib import Path

from .operations import read_csv, read_header


def execute_decompose(operation, output_dir):
    output_dir = Path(output_dir)

    output_dir.mkdir(parents=True, exist_ok=True)

    entities = validate_entities(operation)

    with read_csv(operation.source) as reader:
        header = read_header(reader)
        positions = get_positions(header, operation)

        with ExitStack() as stack:
            writers, seen = open_outputs(output_dir, operation, stack)

            for row_number, row in enumerate(reader, start=2):
                if len(row) < len(header):
                    row += [""] * (len(header) - len(row))

                process_row(row, row_number, operation,
                            positions, writers, seen)

    return [output_dir / f"{name}.csv" for name in entities]


def get_positions(header, operation):
    positions = {name: index for index, name in enumerate(header)}
    required_fields = {operation.key}

    for entity in operation.entities:
        required_fields.update(entity.fields)

    missing_fields = required_fields - positions.keys()

    if missing_fields:
        raise ValueError(
            f"Missing columns: {', '.join(sorted(missing_fields))}")

    return positions


def open_outputs(output_dir, operation, stack):
    writers = {}
    seen = {}

    for entity in operation.entities:
        path = output_dir / f"{entity.name}.csv"
        destination = stack.enter_context(
            path.open("w", newline="", encoding="utf-8"))
        writer = csv.writer(destination)

        writer.writerow([operation.key, *entity.fields])

        writers[entity.name] = writer

        if entity.deduplicate_by_key:
            seen[entity.name] = {}

    return writers, seen


def process_row(row, row_number, operation, positions, writers, seen):
    key_value = row[positions[operation.key]]

    if not key_value:
        raise ValueError(f"Empty key at source row {row_number}")

    for entity in operation.entities:
        values = tuple(row[positions[field]] for field in entity.fields)

        write_entity_row(entity, key_value, values,
                         row_number, writers[entity.name], seen)


def validate_entities(operation):
    entities = {entity.name: entity for entity in operation.entities}

    if len(entities) != len(operation.entities):
        raise ValueError("Entity names must be unique")

    if not entities:
        raise ValueError("At least one entity is required")

    for entity in operation.entities:
        if operation.key in entity.fields:
            raise ValueError(f"{entity.name}: key is included automatically")

    return entities


def write_entity_row(entity, key_value, values, row_number, writer, seen):
    output_row = (key_value, *values)

    if not entity.deduplicate_by_key:
        writer.writerow(output_row)
        return

    previous_values = seen[entity.name].get(key_value)

    if previous_values is not None:
        if previous_values != values:
            raise ValueError(
                f"Conflicting values for key {key_value!r} in entity {entity.name!r}, source row {row_number}"
            )
        return

    seen[entity.name][key_value] = values

    writer.writerow(output_row)
