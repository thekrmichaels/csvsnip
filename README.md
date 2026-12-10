
# csv-snip

A lightweight Python CLI for slicing, partitioning and decomposing CSV files.

## Features

- Extract rectangular regions from CSV files.
- Partition large CSV files into row-based chunks.
- Infer proposed column types from a bounded sample.
- Decompose CSV data into explicitly defined relational outputs.
- Stream CSV processing where possible.

## Requirements

- Python 3.10+

## Installation

```bash
git clone https://github.com/thekrmichaels/csv-snip.git
cd csv-snip

python -m venv .venv
pip install -e ".[dev]"
```

## Usage

### Slice

```bash
csv-snip slice input.csv output.csv \
  --rows 1:100 \
  --columns 1:5
```

### Partition

```bash
csv-snip partition input.csv output/ --size 10000
```

### Infer

```bash
csv-snip infer input.csv --sample-size 100
```

### Decompose

```bash
csv-snip decompose input.csv spec.json output/
```

## Design

csv-snip uses an explicit operation AST and a separate interpreter.

It does not automatically infer relational entities, primary keys
or functional dependencies.

CSV values are preserved as strings during transformations.

## Development

```bash
pip install -e ".[dev]"
pytest -v
```

## License

MIT
