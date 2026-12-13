"""Page Replacement algorithms: FIFO, Optimal, and LRU."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional


@dataclass
class PageStep:
    """State of frames at a single step of the reference string."""

    step_index: int
    page: int
    frames: List[Optional[int]]
    is_hit: bool
    replaced_page: Optional[int] = None


@dataclass
class PageReplacementResult:
    """Complete simulation result for a single page replacement algorithm."""

    algorithm: str
    frame_size: int
    reference_string: List[int]
    steps: List[PageStep]
    total_references: int
    page_faults: int
    page_hits: int
    hit_ratio: float
    miss_ratio: float


def _validate_paging_inputs(frame_size: int, reference_string: List[int]) -> tuple[int, List[int]]:
    if int(frame_size) <= 0:
        raise ValueError("Frame size must be greater than 0.")
    if not reference_string:
        raise ValueError("Reference string cannot be empty.")
    refs: List[int] = []
    for val in reference_string:
        ival = int(val)
        if ival < 0:
            raise ValueError("Page numbers in the reference string must be non-negative.")
        refs.append(ival)
    return int(frame_size), refs


def _padded_snapshot(frames: List[int], frame_size: int) -> List[Optional[int]]:
    return [frames[i] if i < len(frames) else None for i in range(frame_size)]


def _build_paging_result(
    algorithm: str,
    frame_size: int,
    refs: List[int],
    steps: List[PageStep],
) -> PageReplacementResult:
    total = len(refs)
    hits = sum(1 for s in steps if s.is_hit)
    faults = total - hits
    return PageReplacementResult(
        algorithm=algorithm,
        frame_size=frame_size,
        reference_string=refs,
        steps=steps,
        total_references=total,
        page_faults=faults,
        page_hits=hits,
        hit_ratio=hits / total,
        miss_ratio=faults / total,
    )


def simulate_fifo(frame_size: int, reference_string: List[int]) -> PageReplacementResult:
    """Simulate First-In, First-Out (FIFO) page replacement."""
    cap, refs = _validate_paging_inputs(frame_size, reference_string)
    frames: List[int] = []
    next_evict_slot = 0
    steps: List[PageStep] = []

    for idx, page in enumerate(refs):
        if page in frames:
            steps.append(
                PageStep(
                    step_index=idx + 1,
                    page=page,
                    frames=_padded_snapshot(frames, cap),
                    is_hit=True,
                )
            )
            continue

        replaced: Optional[int] = None
        if len(frames) < cap:
            frames.append(page)
        else:
            replaced = frames[next_evict_slot]
            frames[next_evict_slot] = page
            next_evict_slot = (next_evict_slot + 1) % cap

        steps.append(
            PageStep(
                step_index=idx + 1,
                page=page,
                frames=_padded_snapshot(frames, cap),
                is_hit=False,
                replaced_page=replaced,
            )
        )

    return _build_paging_result("FIFO", cap, refs, steps)


def simulate_optimal(frame_size: int, reference_string: List[int]) -> PageReplacementResult:
    """Simulate Optimal (OPT) page replacement."""
    cap, refs = _validate_paging_inputs(frame_size, reference_string)
    frames: List[int] = []
    loaded_at: dict[int, int] = {}
    steps: List[PageStep] = []

    for idx, page in enumerate(refs):
        if page in frames:
            steps.append(
                PageStep(
                    step_index=idx + 1,
                    page=page,
                    frames=_padded_snapshot(frames, cap),
                    is_hit=True,
                )
            )
            continue

        replaced: Optional[int] = None
        if len(frames) < cap:
            frames.append(page)
            loaded_at[page] = idx
        else:
            future = refs[idx + 1 :]
            victim_slot = 0
            farthest_use = -1
            oldest_load = float("inf")

            for slot, resident in enumerate(frames):
                try:
                    next_use = future.index(resident)
                except ValueError:
                    next_use = len(future) + 1

                if next_use > farthest_use or (
                    next_use == farthest_use and loaded_at[resident] < oldest_load
                ):
                    farthest_use = next_use
                    oldest_load = loaded_at[resident]
                    victim_slot = slot

            replaced = frames[victim_slot]
            del loaded_at[replaced]
            frames[victim_slot] = page
            loaded_at[page] = idx

        steps.append(
            PageStep(
                step_index=idx + 1,
                page=page,
                frames=_padded_snapshot(frames, cap),
                is_hit=False,
                replaced_page=replaced,
            )
        )

    return _build_paging_result("Optimal", cap, refs, steps)


def simulate_lru(frame_size: int, reference_string: List[int]) -> PageReplacementResult:
    """Simulate Least Recently Used (LRU) page replacement."""
    cap, refs = _validate_paging_inputs(frame_size, reference_string)
    frames: List[int] = []
    last_used: dict[int, int] = {}
    steps: List[PageStep] = []

    for idx, page in enumerate(refs):
        if page in frames:
            last_used[page] = idx
            steps.append(
                PageStep(
                    step_index=idx + 1,
                    page=page,
                    frames=_padded_snapshot(frames, cap),
                    is_hit=True,
                )
            )
            continue

        replaced: Optional[int] = None
        if len(frames) < cap:
            frames.append(page)
        else:
            victim_slot = min(range(cap), key=lambda slot: last_used[frames[slot]])
            replaced = frames[victim_slot]
            del last_used[replaced]
            frames[victim_slot] = page

        last_used[page] = idx
        steps.append(
            PageStep(
                step_index=idx + 1,
                page=page,
                frames=_padded_snapshot(frames, cap),
                is_hit=False,
                replaced_page=replaced,
            )
        )

    return _build_paging_result("LRU", cap, refs, steps)


def simulate_all_page_replacement(
    frame_size: int,
    reference_string: List[int],
) -> List[PageReplacementResult]:
    """Run FIFO, Optimal, and LRU page replacement algorithms together."""
    return [
        simulate_fifo(frame_size, reference_string),
        simulate_optimal(frame_size, reference_string),
        simulate_lru(frame_size, reference_string),
    ]
