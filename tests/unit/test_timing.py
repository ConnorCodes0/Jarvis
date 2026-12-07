from collections.abc import Callable

import pytest

from jarvis.timing import InMemorySink, Timer


def fake_clock(*values: int) -> Callable[[], int]:
    it = iter(values)
    return lambda: next(it)


def test_records_duration_in_ms() -> None:
    sink = InMemorySink()
    with Timer("stt", sink, clock=fake_clock(1_000_000, 4_500_000)):
        pass
    assert sink.records == [("stt", 3.5, None)]


def test_turn_id_is_recorded() -> None:
    sink = InMemorySink()
    with Timer("llm", sink, turn_id="t-1", clock=fake_clock(0, 2_000_000)):
        pass
    assert sink.records == [("llm", 2.0, "t-1")]


def test_records_even_when_block_raises() -> None:
    sink = InMemorySink()
    with pytest.raises(RuntimeError), Timer("route", sink, clock=fake_clock(0, 1_000_000)):
        raise RuntimeError("boom")
    assert sink.records == [("route", 1.0, None)]


def test_elapsed_ms_available_after_block() -> None:
    with Timer("x", InMemorySink(), clock=fake_clock(0, 7_000_000)) as t:
        pass
    assert t.elapsed_ms == 7.0


def test_real_clock_gives_non_negative_duration() -> None:
    sink = InMemorySink()
    with Timer("x", sink):
        sum(range(1000))
    assert sink.records[0].duration_ms >= 0
