SHELL := /bin/sh -e

.PHONY: all test test-ts test-go test-python test-rust test-java test-kotlin lint build docs clean

all: test

test: test-ts test-go test-python test-rust test-java test-kotlin

test-ts:
	npm --prefix typescript test

test-go:
	go -C go test -race ./...

test-python:
	uv run --directory python --frozen pytest

test-rust:
	cargo test --manifest-path rust/Cargo.toml

test-java:
	./java/gradlew -p java test

test-kotlin:
	./kotlin/gradlew -p kotlin test

lint:
	npm --prefix typescript run typecheck
	uvx ruff check python
	test -z "$$(gofmt -l go/)"
	go -C go vet ./...
	cargo fmt --manifest-path rust/Cargo.toml --check
	cargo clippy --manifest-path rust/Cargo.toml --all-targets -- -D warnings
	npm --prefix docs run typecheck

build:
	npm --prefix typescript run build
	go -C go build ./...
	cargo build --manifest-path rust/Cargo.toml
	./java/gradlew -p java classes
	./kotlin/gradlew -p kotlin classes

docs:
	npm --prefix docs run typecheck
	npm --prefix docs run build

clean:
	rm -rf typescript/node_modules typescript/dist
	rm -rf python/.venv python/.pytest_cache python/.ruff_cache python/.mypy_cache
	rm -rf rust/target
	rm -rf java/build java/.gradle
	rm -rf kotlin/build kotlin/.gradle
	rm -rf docs/build
