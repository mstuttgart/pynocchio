
# List available recipes.
default:
    @just --list

# Configure the build directory.
setup:
    meson setup build --prefix=/usr

# Compile application resources.
build:
    meson compile -C build

# Run the application.
run: build
    PYTHONPATH=src PYNOCCHIO_RESOURCE_FILE=build/pynocchio.gresource uv run --locked python -m pynocchio

# Check code quality.
lint:
    uv run --locked ruff check .

# Format source code.
format:
    uv run --locked ruff check --fix .
    uv run --locked ruff format .

# Check source code formatting.
format-check:
    uv run --locked ruff format --check .

# Check static types.
typecheck:
    uv run --locked mypy src tests

# Run tests.
test:
    uv run --locked pytest

# Run all quality checks.
check: lint format-check typecheck test
    uv lock --check

# build and install flatpak
flatpak-build: 
  flatpak-builder --user --install --force-clean \
    flatpak-build io.github.mstuttgart.Pynocchio.yml

# run Flatpak
flatpak-run: 
  flatpak run io.github.mstuttgart.Pynocchio

