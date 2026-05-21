# eigenstate_genkit

A minimal Python Genkit app following the Python preview quickstart.

## Source Layout

- `src/app/` is the deployable Genkit/runtime package.
- `src/cli/` is a local development runner and is excluded
  from the built wheel.
- `main.py` is a root compatibility entrypoint for `uv run main.py`.

## Setup

This project uses `uv` and Python 3.10+.

```sh
uv sync
```

Run the sample flow with a Gemini API key:

```sh
export GEMINI_API_KEY=<your API key>
uv run main.py avocado
```

`main.py` checks for `GEMINI_API_KEY` before importing or initializing Genkit, so
schema tests and missing-key runs stay independent from provider setup.

The current Python Genkit preview dependency stack may emit `dotpromptz` /
Pydantic warnings when Genkit itself is imported. This project does not suppress
those warnings in application code.

Run local non-network validation:

```sh
uv run python -m unittest discover -s tests
```

To inspect the flow in the Genkit Developer UI, install the Genkit CLI from the
official docs and run:

```sh
genkit start -- uv run main.py
```
