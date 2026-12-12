NODE_BIN := $(shell find $(HOME)/.nvm/versions/node -maxdepth 2 -name bin 2>/dev/null | sort -V | tail -n 1)
PATH := /opt/homebrew/bin:$(HOME)/.cargo/bin:$(HOME)/.local/bin:$(NODE_BIN):$(PATH)
export PATH
SHELL := /bin/sh -e

.PHONY: all test test-ts test-go test-python test-rust test-java test-kotlin clean

all: test

test: test-ts test-go test-python test-rust test-java test-kotlin

test-ts:
	npm --prefix typescript test

test-go:
	go -C go test ./...

test-python:
	uv run --directory python pytest

test-rust:
	cargo test --manifest-path rust/Cargo.toml

test-java:
	gradle -p java test

test-kotlin:
	gradle -p kotlin test

clean:
	rm -rf typescript/node_modules typescript/dist
	rm -rf python/.venv python/.pytest_cache
	rm -rf rust/target
	rm -rf java/build java/.gradle
	rm -rf kotlin/build kotlin/.gradle
