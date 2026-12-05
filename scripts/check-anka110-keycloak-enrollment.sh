#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 scripts/setup/test_podman_lab.py
python3 scripts/setup/test_keycloak_enrollment.py
