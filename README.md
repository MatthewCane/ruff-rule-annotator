# Ruff Rule Annotations

Thi script produces an annotated list of all Ruff rules and exception defined in the `pyproject.toml` file with added annotations for a more hman-friendly overview.

## Example

From this:

```toml
[tool.ruff.lint]
select = ["E", "W", "F", "N", "I", "RUF"]
ignore = [
    'C403','C405','C416','C901','E501','E712','E713','E722','E731','F403'
]
```

To this:

```toml
[tool.ruff.lint]
select = [
   'E', # pycodestyle
   'F', # Pyflakes
   'I', # isort
   'N', # pep8-naming
   'RUF', # Ruff-specific rules
   'W', # pycodestyle
]
ignore = [
   'C403', # unnecessary-list-comprehension-set
   'C405', # unnecessary-literal-set
   'C416', # unnecessary-comprehension
   'C901', # complex-structure
   'E501', # line-too-long
   'E712', # true-false-comparison
   'E713', # not-in-test
   'E722', # bare-except
   'E731', # lambda-assignment
   'F403', # undefined-local-with-import-star
]
```

## Usage

The script takes one argument, the path to the `pyproject.toml` file to process.
