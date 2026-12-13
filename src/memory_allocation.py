"""Contiguous Memory Allocation algorithms: First Fit, Best Fit, and Worst Fit."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional


STRATEGIES = ("First Fit", "Best Fit", "Worst Fit")


@dataclass
class MemoryProcessInput:
    """Memory requirement for a single process."""

    pid: str
    size: int


@dataclass
class ProcessAllocation:
    """Allocation outcome for a single process."""

    pid: str
    process_size: int
    allocated: bool
    block_index: Optional[int]
    block_label: str
    start_address: Optional[int]
    block_size_before: Optional[int]
    remaining_in_block: Optional[int]


@dataclass
class MemorySegment:
    """A contiguous segment (allocated or free hole) inside a memory block."""

    block_index: int
    block_label: str
    start_address: int
    size: int
    is_free: bool
    pid: Optional[str] = None


@dataclass
class MemoryAllocationResult:
    """Complete result of a contiguous memory allocation simulation."""

    strategy: str
    allow_splitting: bool
    original_blocks: List[int]
    allocations: List[ProcessAllocation]
    memory_segments: List[MemorySegment]
    total_memory: int
    allocated_memory: int
    free_memory: int
    allocated_count: int
    unallocated_count: int


def _validate_inputs(
    block_sizes: List[int],
    processes: List[MemoryProcessInput],
) -> tuple[List[int], List[MemoryProcessInput]]:
    if not block_sizes:
        raise ValueError("At least one memory block is required.")
    validated_blocks: List[int] = []
    for idx, size in enumerate(block_sizes):
        if int(size) <= 0:
            raise ValueError(f"Block {idx + 1} size must be greater than 0.")
        validated_blocks.append(int(size))

    if not processes:
        raise ValueError("At least one process is required.")
    seen_pids = set()
    validated_procs: List[MemoryProcessInput] = []
    for idx, proc in enumerate(processes):
        pid = proc.pid.strip() or f"P{idx + 1}"
        if pid in seen_pids:
            raise ValueError(f"Duplicate process ID: '{pid}'.")
        seen_pids.add(pid)
        if int(proc.size) <= 0:
            raise ValueError(f"Memory size for {pid} must be greater than 0.")
        validated_procs.append(MemoryProcessInput(pid=pid, size=int(proc.size)))

    return validated_blocks, validated_procs


def _select_segment_index(
    segments: List[MemorySegment],
    required_size: int,
    strategy: str,
) -> Optional[int]:
    """Select index in `segments` of a free block matching `strategy`."""
    candidates = [
        (idx, seg.size)
        for idx, seg in enumerate(segments)
        if seg.is_free and seg.size >= required_size
    ]
    if not candidates:
        return None

    if strategy == "First Fit":
        return candidates[0][0]
    if strategy == "Best Fit":
        return min(candidates, key=lambda item: (item[1], item[0]))[0]
    if strategy == "Worst Fit":
        return max(candidates, key=lambda item: (item[1], -item[0]))[0]
    raise ValueError(f"Unknown allocation strategy: {strategy}")


def simulate_memory_allocation(
    block_sizes: List[int],
    processes: List[MemoryProcessInput],
    strategy: str,
    allow_splitting: bool = True,
) -> MemoryAllocationResult:
    """Simulate First Fit, Best Fit, or Worst Fit contiguous memory allocation."""
    if strategy not in STRATEGIES:
        raise ValueError(f"Strategy must be one of {STRATEGIES}.")

    blocks, procs = _validate_inputs(block_sizes, processes)

    segments: List[MemorySegment] = []
    cursor = 0
    for idx, size in enumerate(blocks):
        segments.append(
            MemorySegment(
                block_index=idx,
                block_label=f"Block {idx + 1}",
                start_address=cursor,
                size=size,
                is_free=True,
                pid=None,
            )
        )
        cursor += size

    allocations: List[ProcessAllocation] = []

    for proc in procs:
        seg_idx = _select_segment_index(segments, proc.size, strategy)
        if seg_idx is None:
            allocations.append(
                ProcessAllocation(
                    pid=proc.pid,
                    process_size=proc.size,
                    allocated=False,
                    block_index=None,
                    block_label="Not Allocated",
                    start_address=None,
                    block_size_before=None,
                    remaining_in_block=None,
                )
            )
            continue

        chosen = segments[seg_idx]
        remaining = chosen.size - proc.size

        if allow_splitting:
            alloc_seg = MemorySegment(
                block_index=chosen.block_index,
                block_label=chosen.block_label,
                start_address=chosen.start_address,
                size=proc.size,
                is_free=False,
                pid=proc.pid,
            )
            replacement = [alloc_seg]
            if remaining > 0:
                replacement.append(
                    MemorySegment(
                        block_index=chosen.block_index,
                        block_label=chosen.block_label,
                        start_address=chosen.start_address + proc.size,
                        size=remaining,
                        is_free=True,
                        pid=None,
                    )
                )
            segments[seg_idx : seg_idx + 1] = replacement
        else:
            # Fixed-partition mode: whole block is assigned to this process; leftover is internal fragmentation.
            segments[seg_idx] = MemorySegment(
                block_index=chosen.block_index,
                block_label=chosen.block_label,
                start_address=chosen.start_address,
                size=chosen.size,
                is_free=False,
                pid=proc.pid,
            )

        allocations.append(
            ProcessAllocation(
                pid=proc.pid,
                process_size=proc.size,
                allocated=True,
                block_index=chosen.block_index,
                block_label=chosen.block_label,
                start_address=chosen.start_address,
                block_size_before=chosen.size,
                remaining_in_block=remaining,
            )
        )

    total_memory = sum(blocks)
    allocated_memory = sum(a.process_size for a in allocations if a.allocated)
    free_memory = total_memory - allocated_memory
    allocated_count = sum(1 for a in allocations if a.allocated)
    unallocated_count = len(allocations) - allocated_count

    return MemoryAllocationResult(
        strategy=strategy,
        allow_splitting=allow_splitting,
        original_blocks=blocks,
        allocations=allocations,
        memory_segments=segments,
        total_memory=total_memory,
        allocated_memory=allocated_memory,
        free_memory=free_memory,
        allocated_count=allocated_count,
        unallocated_count=unallocated_count,
    )


def simulate_all_memory_strategies(
    block_sizes: List[int],
    processes: List[MemoryProcessInput],
    allow_splitting: bool = True,
) -> List[MemoryAllocationResult]:
    """Run Worst Fit, Best Fit, and First Fit on the same blocks and processes."""
    return [
        simulate_memory_allocation(block_sizes, processes, strategy, allow_splitting=allow_splitting)
        for strategy in ("First Fit", "Best Fit", "Worst Fit")
    ]
