# Contributing

## Setup

Install the dependencies:

```bash
make setup
```

## Checks

Run before every commit and pull request:

```bash
make check
```

## How to ship

1. Branch from `main`.
2. Plan non-trivial work in `.forge/plans/`.
3. Make the change with its tests and docs.
4. Run `make check`, then open a pull request.
