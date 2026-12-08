# nmt-fastapi-library

[![codecov](https://codecov.io/github/not-mt/nmt-fastapi-library/branch/main/graph/badge.svg)](https://codecov.io/github/not-mt/nmt-fastapi-library)

**nmtfast** (not-MT for FastAPI) is a Python module designed to provide reusable utilities, middleware, and access control mechanisms for FastAPI-based microservices and web applications.

## Features

- **Access Control (ACLs)**: Fine-grained access rules based on OAuth2 client IDs, API keys, and access/ID token claims.
- **Authentication Helpers**: Support for validating and enforcing authentication using OAuth2 and API keys.
- **Middleware Utilities**: Common middleware for logging, request validation, and security.
- **FastAPI Enhancements**: Helper functions for request handling, response formatting, and more.

## Getting Started

### Prerequisites

- Python 3.12+

### Prepare Development Environment

Clone the repository and install dependencies using Poetry:

```bash
git clone https://github.com/not-mt/nmt-fastapi-library.git
cd nmt-fastapi-library
```

Copy the activation sample into place — the entry point the block below
sources is the values sample; the live `.local/` files are per-machine
and gitignored. Set your `PROJECTS` value in `.local/activate.env` — the
note in the optional section below explains the rest of the shape,
including where the machinery comes from:

```bash
cp -urv samples/.local .
```

Create a virtual environment and install Poetry. The venv goes where the
entry point's `VENV_DIR` points — `.venv` on Windows, `.local/venv` on
Linux — and sourcing the entry point activates it, so Poetry installs
into the venv:

```bash
case "$(uname -s 2>/dev/null)" in
  MINGW*|MSYS*|CYGWIN*) VENV_DIR=".venv" ;;
  *)                    VENV_DIR=".local/venv" ;;
esac
test -d "$VENV_DIR" || python -m venv "$VENV_DIR"
source .local/activate.env
pip install poetry
cp samples/poetry.toml .
```

Install dependencies:

```bash
poetry install
```

Install pre-commit:

```bash
pre-commit install
```

### OPTIONAL: VS Code (on Windows)

Follow these steps if you are developing on a Windows system and have a bash shell available (most likely from [Git for Windows](https://git-scm.com/downloads/win)).

Copy samples:

```bash
cp -urv samples/{.local,.vscode,*} .
```

These files will be excluded by `.gitignore`, and you may customize however you would like. These are the notable files:

- **.local/activate.env**
  - This file will be sourced in a custom terminal profile (defined in `nmt-fastapi-library.code-workspace` )
  - Customize `PROJECTS` to reflect the root path to your software projects

- **nmt-fastapi-library.code-workspace**
  - Sensible defaults are specified here and may be customized as necessary
  - `terminal.integrated.defaultProfile.windows` and `terminal.integrated.defaultProfile.linux` are set to use the `.local/activate.env` file when starting new terminals

**NOTE:** The copied `.local/activate.env` is the values sample — set your values in it. At minimum, replace the per-OS `PROJECTS` placeholders with the root path to your software projects on each OS (the same repo is reached at a different path on the Windows host and inside the Linux container), and set the commented model pair if you use it. The file's header explains where the machinery comes from: this repo tracks values only, so copy the source repo's central `scripts/activate` to `.local/activate` beside your live values file — without it, the entry point does not resolve.

Test the activate script:

```bash
source .local/activate.env
```

Once files have been customized, you may re-open VS Code using the `nmt-fastapi-library.code-workspace` file.

## License

This project is licensed under the [MIT License](LICENSE).

Copyright (c) 2026 Alexander Haye
