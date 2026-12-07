from __future__ import annotations

import time
from collections.abc import Callable
from types import TracebackType
from typing import NamedTuple, Protocol


class TimingRecord(NamedTuple):
    stage: str
    duration_ms: float
    turn_id: str | None


class TimingSink(Protocol):
    def record(self, stage: str, duration_ms: float, turn_id: str | None) -> None: ...


class InMemorySink:
    def __init__(self) -> None:
        self.records: list[TimingRecord] = []

    def record(self, stage: str, duration_ms: float, turn_id: str | None) -> None:
        self.records.append(TimingRecord(stage, duration_ms, turn_id))


class Timer:
    def __init__(
        self,
        stage: str,
        sink: TimingSink,
        *,
        turn_id: str | None = None,
        clock: Callable[[], int] = time.perf_counter_ns,
    ) -> None:
        self.stage = stage
        self.sink = sink
        self.turn_id = turn_id
        self.clock = clock
        self.elapsed_ms = 0.0
        self._start = 0

    # begin the clock to initialise a start point
    def __enter__(self) -> Timer:
        self._start = self.clock()
        return self

    # Calculate the total time elapsed in ms since __enter__ was ran and add a new sink record
    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        end = self.clock()
        elapsed_ms = (end - self._start) / 1_000_000
        self.elapsed_ms = elapsed_ms
        self.sink.record(self.stage, elapsed_ms, self.turn_id)
