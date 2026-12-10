import csv

from contextlib import contextmanager
from pathlib import Path

EMPTY_CSV_ERROR = "Input CSV is empty"


def execute_partition(operation, output_dir):
    if operation.size < 1:
        raise ValueError("Partition size must be >= 1")

    output_dir = Path(output_dir)

    output_dir.mkdir(parents=True, exist_ok=True)

    paths = []

    with read_csv(operation.source) as reader:
        header = read_header(reader)
        destination = None
        count = 0
        part = 0

        try:
            for row in reader:
                if count % operation.size == 0:
                    if destination:
                        destination.close()

                    part += 1
                    path = output_dir / f"part-{part:05d}.csv"

                    paths.append(path)

                    destination = path.open("w", newline="", encoding="utf-8",)
                    writer = csv.writer(destination)

                    writer.writerow(header)

                writer.writerow(row)
                count += 1

        finally:
            if destination:
                destination.close()

    return paths


def execute_slice(operation, output):
    output_path = Path(output)

    with read_csv(operation.source) as reader:
        header = read_header(reader)

        indexes = [
            index
            for index in range(1, len(header) + 1)
            if operation.columns.contains(index)
        ]

        output_path.parent.mkdir(parents=True, exist_ok=True)

        count = 0

        with output_path.open("w", newline="", encoding="utf-8",) as destination:
            writer = csv.writer(destination)

            writer.writerow([
                header[index - 1]
                for index in indexes
            ])

            for row_number, row in enumerate(reader, start=1):
                if not operation.rows.contains(row_number):
                    continue

                writer.writerow([
                    row[index - 1] if index - 1 < len(row) else ""
                    for index in indexes
                ])

                count += 1

        return count


@contextmanager
def read_csv(source):
    with source.path.open("r", newline="", encoding=source.encoding,) as handle:
        yield csv.reader(handle, delimiter=source.delimiter,)


def read_header(reader):
    header = next(reader, None)

    if header is None:
        raise ValueError(EMPTY_CSV_ERROR)

    return header
