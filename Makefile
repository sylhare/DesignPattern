SHELL := /bin/sh -e

.PHONY: all test test-ts test-go test-python test-rust test-java test-kotlin lint build docs clean

all: test

test: test-ts test-go test-python test-rust test-java test-kotlin

test-ts:
	npm --prefix examples/typescript test

test-go:
	go -C examples/go test -race ./...

test-python:
	uv run --directory examples/python --frozen pytest

test-rust:
	cargo test --manifest-path examples/rust/Cargo.toml

test-java:
	./examples/java/gradlew -p examples/java test

test-kotlin:
	./examples/kotlin/gradlew -p examples/kotlin test

lint:
	npm --prefix examples/typescript run typecheck
	uvx ruff check examples/python
	test -z "$$(gofmt -l examples/go/)"
	go -C examples/go vet ./...
	cargo fmt --manifest-path examples/rust/Cargo.toml --check
	cargo clippy --manifest-path examples/rust/Cargo.toml --all-targets -- -D warnings
	npm --prefix docs run typecheck

build:
	npm --prefix examples/typescript run build
	go -C examples/go build ./...
	cargo build --manifest-path examples/rust/Cargo.toml
	./examples/java/gradlew -p examples/java classes
	./examples/kotlin/gradlew -p examples/kotlin classes

docs:
	npm --prefix docs run typecheck
	npm --prefix docs run build

clean:
	rm -rf examples/typescript/node_modules examples/typescript/dist
	rm -rf examples/python/.venv examples/python/.pytest_cache examples/python/.ruff_cache examples/python/.mypy_cache
	rm -rf examples/rust/target
	rm -rf examples/java/build examples/java/.gradle
	rm -rf examples/kotlin/build examples/kotlin/.gradle
	rm -rf docs/build
