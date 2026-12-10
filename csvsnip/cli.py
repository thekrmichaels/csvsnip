import argparse
import json
import sys

from . import Source, Span, Slice, PartitionRows, Entity, Decompose
from .engine.interpreter import Interpreter
from .engine.type_evaluator import infer_schema


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        source = Source(args.input, delimiter=args.delimiter)
        interpreter = Interpreter()
        operations = {
            "slice": lambda: Slice(source, rows=args.rows, columns=args.columns),
            "partition": lambda: PartitionRows(source, size=args.size),
            "infer": lambda: infer_schema(args.input, sample_size=args.sample_size, delimiter=args.delimiter),
            "decompose": lambda: load_decompose_entities(source, args.spec)
        }

        if args.command in operations:
            operation = operations[args.command]()

            if args.command == "infer":
                handle_infer_output(operation, args.output)
            else:
                paths = interpreter.execute(
                    operation, args.output_dir if args.command != "slice" else args.output)

                print(
                    f"Wrote {len(paths)} {'partition(s)' if args.command == 'partition' else 'entity file(s)'}")

        return 0

    except (OSError, ValueError, KeyError) as error:
        print(f"csv-snip: error: {error}", file=sys.stderr)
        return 2


def build_parser():
    parser = argparse.ArgumentParser(
        prog="csv-snip", description="CSV slicing and decomposition tool")
    commands = parser.add_subparsers(dest="command", required=True)
    command_details = [
        ("slice", "Extract rows and columns", [
         "input", "output", "--rows", "--columns", "--delimiter"]),
        ("partition", "Split CSV into row chunks",
         ["input", "output_dir", "--size"]),
        ("infer", "Infer a proposed schema", [
         "input", "--sample-size", "--output", "--delimiter"]),
        ("decompose", "Export explicitly defined entities",
         ["input", "spec", "output_dir"])
    ]

    for command, help_text, args in command_details:
        cmd_parser = commands.add_parser(command, help=help_text)

        for arg in args:
            if arg in ("--rows", "--columns"):
                cmd_parser.add_argument(arg, type=parse_span, default=Span())
            elif arg == "--delimiter":
                cmd_parser.add_argument(arg, default=",")
            elif arg in ("--size", "--sample-size"):
                cmd_parser.add_argument(arg, type=int)
            else:
                cmd_parser.add_argument(arg)

    return parser


def handle_infer_output(schema, output_file):
    rendered = json.dumps(schema, indent=2, ensure_ascii=False)

    if output_file:
        with open(output_file, "w", encoding="utf-8") as handle:
            handle.write(rendered + "\n")

        print(f"Wrote schema to {output_file}")
    else:
        print(rendered)


def load_decompose_entities(source, spec_file):
    with open(spec_file, encoding="utf-8") as handle:
        spec = json.load(handle)

    entities = tuple(
        Entity(
            name=item["name"],
            fields=tuple(item.get("fields", [])),
            deduplicate_by_key=item.get("deduplicate_by_key", False),
        )
        for item in spec["entities"]
    )

    return Decompose(source, spec["key"], entities)


def parse_span(value):
    if value == "*":
        return Span()

    parts = value.split(":")

    if len(parts) != 2:
        raise argparse.ArgumentTypeError("Expected START:END or *")

    try:
        start, end = (int(part) if part else None for part in parts)

        return Span(start, end)
    except ValueError as error:
        raise argparse.ArgumentTypeError(str(error))


if __name__ == "__main__":
    raise SystemExit(main())
