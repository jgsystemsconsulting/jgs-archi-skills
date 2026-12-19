#!/usr/bin/env bash
# Copyright (c) 2026 JG Systems Consulting Ltd. Source: https://github.com/jgsystemsconsulting/jgs-archi-skills. See LICENSE.
# SPDX-License-Identifier: MPL-2.0
# Thin wrapper around install.py.
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY=python; command -v python >/dev/null 2>&1 || PY=python3
exec "$PY" "$DIR/install.py" "$@"
