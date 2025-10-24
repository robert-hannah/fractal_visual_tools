#!/usr/bin/env bash
set -euo pipefail

# ─────────────────────────────────────────────
# FRACTAL Visualiser Build Script
# Compiles Python visualiser package into .so
# for Rust FFI integration via PyO3
# ─────────────────────────────────────────────

echo "[1/5] Setting up build environment..."

# Navigate to script directory
cd "$(dirname "$0")"

# Paths
PYTHON=python3
BUILD_DIR=dist
SRC_DIR=source
ENTRY_FILE=$SRC_DIR/visualiser.py

# Optional: create virtual environment
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    $PYTHON -m venv .venv
fi

# Activate venv
source .venv/bin/activate

echo "[2/5] Installing dependencies..."
pip install --upgrade pip
pip install nuitka pygame

echo "[3/5] Cleaning previous build..."
rm -rf "$BUILD_DIR"

echo "[4/5] Compiling with Nuitka..."
# --module: build importable .so
# --follow-imports: include dependencies
# --output-dir: put compiled file in dist/
python3 -m nuitka \
    --module "$ENTRY_FILE" \
    --output-dir="$BUILD_DIR" \
#    --follow-imports \
#    --assume-yes-for-downloads \
#    --remove-output

echo "[5/5] Build complete!"
echo "✅ Compiled module available in: $BUILD_DIR"

# Optional: deactivate venv
deactivate
