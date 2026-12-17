# BATROADS tasks. The real logic lives in `uv run batroads <command>`.
# Install just with: winget install --id Casey.Just -e

set shell := ["powershell.exe", "-NoLogo", "-NoProfile", "-Command"]

default:
    @just --list

# download raw data (Phase 1)
fetch:
    uv run batroads fetch

# clean, apply overrides, create the SUMO network (Phases 1 and 4)
build:
    uv run batroads build

# run map checks and write reports (Phase 2)
validate:
    uv run batroads validate

# run the simulation without the UI (Phase 4)
sim:
    uv run batroads sim

# start API and web app (Phase 5)
dev:
    uv run batroads dev

# run all tests
test *ARGS:
    uv run batroads test {{ARGS}}

# check Python, imports and SUMO tools
doctor:
    uv run batroads doctor
