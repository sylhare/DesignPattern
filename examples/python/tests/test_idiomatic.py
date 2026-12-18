from __future__ import annotations

import os

import pytest
from design_patterns.patterns.idiomatic import (
    Article,
    MemoryRepository,
    ProductSummary,
    Renderable,
    Repository,
    Serializable,
    export_payload,
    export_rendered,
    managed_transaction,
    retry,
    temporary_env,
    timed_block,
    timing,
)


class MockDatabaseSession:
    def __init__(self) -> None:
        self.committed = False
        self.rolled_back = False

    def commit(self) -> None:
        self.committed = True

    def rollback(self) -> None:
        self.rolled_back = True


def test_retry_decorator_success_immediate() -> None:
    call_count = 0

    @retry(max_attempts=3, delay=0.001)
    def compute(x: int) -> int:
        """Double the input."""
        nonlocal call_count
        call_count += 1
        return x * 2

    assert compute.__name__ == "compute"
    assert compute.__doc__ == "Double the input."
    assert compute(21) == 42
    assert call_count == 1


def test_retry_decorator_success_after_retries() -> None:
    attempts = 0

    @retry(max_attempts=4, delay=0.001, exceptions=(ValueError,))
    def flaky_service() -> str:
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise ValueError(f"Transient failure #{attempts}")
        return "SUCCESS"

    result = flaky_service()
    assert result == "SUCCESS"
    assert attempts == 3


def test_retry_decorator_exhausts_retries() -> None:
    attempts = 0

    @retry(max_attempts=3, delay=0.001, exceptions=(RuntimeError,))
    def always_fails() -> None:
        nonlocal attempts
        attempts += 1
        raise RuntimeError("Fatal database down")

    with pytest.raises(RuntimeError, match="Fatal database down"):
        always_fails()

    assert attempts == 3


def test_timing_decorator() -> None:
    collector: list[float] = []

    @timing(collector=collector)
    def fast_task() -> str:
        """Performs fast computation."""
        return "done"

    assert fast_task.__name__ == "fast_task"
    assert fast_task.__doc__ == "Performs fast computation."

    res = fast_task()
    assert res == "done"
    assert hasattr(fast_task, "last_execution_time_ms")
    assert getattr(fast_task, "last_execution_time_ms") >= 0.0  # noqa: B009
    assert len(collector) == 1
    assert collector[0] >= 0.0


def test_timed_block_context_manager() -> None:
    metrics: dict[str, float] = {}

    with timed_block("heavy_workload", collector=metrics) as info:
        total = sum(i for i in range(1000))
        assert total == 499500

    assert info["label"] == "heavy_workload"
    assert info["elapsed_ms"] >= 0.0
    assert "heavy_workload" in metrics


def test_managed_transaction_success() -> None:
    session = MockDatabaseSession()
    with managed_transaction(session) as db:
        assert db is session

    assert session.committed is True
    assert session.rolled_back is False


def test_managed_transaction_rollback_on_error() -> None:
    session = MockDatabaseSession()

    with (
        pytest.raises(ValueError, match="integrity check failed"),
        managed_transaction(session),
    ):
        raise ValueError("integrity check failed")

    assert session.committed is False
    assert session.rolled_back is True


def test_temporary_env_modifications() -> None:
    os.environ["EXISTING_KEY"] = "original_val"

    with temporary_env(EXISTING_KEY="overridden_val", NEW_KEY="created_val"):
        assert os.environ.get("EXISTING_KEY") == "overridden_val"
        assert os.environ.get("NEW_KEY") == "created_val"

    assert os.environ.get("EXISTING_KEY") == "original_val"
    assert "NEW_KEY" not in os.environ


def test_protocols_runtime_checkable_and_duck_typing() -> None:
    article = Article("Refactoring", "Clean code patterns.", "Martin")
    product = ProductSummary("SKU-99", "Ergonomic Keyboard", 119.99)
    repo = MemoryRepository()

    # Verify runtime checkable structural subtyping
    assert isinstance(article, Renderable)
    assert isinstance(article, Serializable)
    assert isinstance(product, Renderable)
    assert isinstance(product, Serializable)
    assert isinstance(repo, Repository)

    # Verify polymorphic consumer functions
    rendered_art = export_rendered(article)
    assert "# Refactoring" in rendered_art
    assert "By Martin" in rendered_art

    rendered_prod = export_rendered(product)
    assert "[SKU-99] Ergonomic Keyboard - $119.99" == rendered_prod

    art_dict = export_payload(article)
    assert art_dict == {
        "title": "Refactoring",
        "content": "Clean code patterns.",
        "author": "Martin",
    }

    # Verify repository methods
    repo.save("art-1", art_dict)
    assert repo.find_by_id("art-1") == art_dict
    assert repo.find_by_id("non-existent") is None
