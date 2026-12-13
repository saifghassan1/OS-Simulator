"""CPU Scheduling algorithms: FCFS, SJF (Non-Preemptive & Preemptive), and Round Robin."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class ProcessInput:
    """Input specification for a single process."""

    pid: str
    arrival_time: int = 0
    burst_time: int = 1


@dataclass
class GanttBlock:
    """A single contiguous execution (or idle) interval on the Gantt chart."""

    pid: str
    start: int
    end: int
    is_idle: bool = False


@dataclass
class ProcessResult:
    """Computed scheduling metrics for a single process."""

    pid: str
    arrival_time: int
    burst_time: int
    completion_time: int
    turnaround_time: int
    waiting_time: int


@dataclass
class SchedulingResult:
    """Complete output of a CPU scheduling simulation."""

    algorithm: str
    quantum: Optional[int]
    process_results: List[ProcessResult]
    gantt_chart: List[GanttBlock]
    average_waiting_time: float
    average_turnaround_time: float


def _validate_processes(processes: List[ProcessInput]) -> List[ProcessInput]:
    """Validate and normalize process inputs."""
    if not processes:
        raise ValueError("At least one process is required.")
    seen_pids = set()
    normalized: List[ProcessInput] = []
    for idx, proc in enumerate(processes):
        pid = proc.pid.strip() or f"P{idx + 1}"
        if pid in seen_pids:
            raise ValueError(f"Duplicate process ID: '{pid}'.")
        seen_pids.add(pid)
        if proc.arrival_time < 0:
            raise ValueError(f"Arrival time for {pid} cannot be negative.")
        if proc.burst_time <= 0:
            raise ValueError(f"Burst time for {pid} must be greater than 0.")
        normalized.append(
            ProcessInput(pid=pid, arrival_time=int(proc.arrival_time), burst_time=int(proc.burst_time))
        )
    return normalized


def _merge_gantt_blocks(blocks: List[GanttBlock]) -> List[GanttBlock]:
    """Merge consecutive Gantt blocks belonging to the same PID or idle state."""
    if not blocks:
        return []
    merged = [GanttBlock(pid=blocks[0].pid, start=blocks[0].start, end=blocks[0].end, is_idle=blocks[0].is_idle)]
    for blk in blocks[1:]:
        last = merged[-1]
        if blk.pid == last.pid and blk.is_idle == last.is_idle and blk.start == last.end:
            last.end = blk.end
        else:
            merged.append(GanttBlock(pid=blk.pid, start=blk.start, end=blk.end, is_idle=blk.is_idle))
    return merged


def _build_result(
    algorithm: str,
    processes: List[ProcessInput],
    completion_times: dict[str, int],
    gantt: List[GanttBlock],
    quantum: Optional[int] = None,
) -> SchedulingResult:
    """Assemble tabulated process metrics and averages from completion times."""
    results: List[ProcessResult] = []
    for proc in processes:
        ct = completion_times[proc.pid]
        tat = ct - proc.arrival_time
        wt = tat - proc.burst_time
        results.append(
            ProcessResult(
                pid=proc.pid,
                arrival_time=proc.arrival_time,
                burst_time=proc.burst_time,
                completion_time=ct,
                turnaround_time=tat,
                waiting_time=wt,
            )
        )
    n = len(results)
    avg_wt = sum(r.waiting_time for r in results) / n
    avg_tat = sum(r.turnaround_time for r in results) / n
    return SchedulingResult(
        algorithm=algorithm,
        quantum=quantum,
        process_results=results,
        gantt_chart=_merge_gantt_blocks(gantt),
        average_waiting_time=avg_wt,
        average_turnaround_time=avg_tat,
    )


def simulate_fcfs(processes: List[ProcessInput]) -> SchedulingResult:
    """Simulate First-Come, First-Served (non-preemptive) scheduling."""
    procs = _validate_processes(processes)
    ordered = sorted(enumerate(procs), key=lambda item: (item[1].arrival_time, item[0]))

    current_time = 0
    completion_times: dict[str, int] = {}
    gantt: List[GanttBlock] = []

    for _, proc in ordered:
        if current_time < proc.arrival_time:
            gantt.append(GanttBlock(pid="IDLE", start=current_time, end=proc.arrival_time, is_idle=True))
            current_time = proc.arrival_time
        start = current_time
        end = start + proc.burst_time
        gantt.append(GanttBlock(pid=proc.pid, start=start, end=end))
        completion_times[proc.pid] = end
        current_time = end

    return _build_result("FCFS (First-Come, First-Served)", procs, completion_times, gantt)


def simulate_sjf_non_preemptive(processes: List[ProcessInput]) -> SchedulingResult:
    """Simulate Shortest Job First (non-preemptive) scheduling."""
    procs = _validate_processes(processes)
    n = len(procs)
    completed = [False] * n
    completed_count = 0
    current_time = 0
    completion_times: dict[str, int] = {}
    gantt: List[GanttBlock] = []

    while completed_count < n:
        ready = [
            (i, procs[i])
            for i in range(n)
            if not completed[i] and procs[i].arrival_time <= current_time
        ]
        if not ready:
            next_arrival = min(procs[i].arrival_time for i in range(n) if not completed[i])
            gantt.append(GanttBlock(pid="IDLE", start=current_time, end=next_arrival, is_idle=True))
            current_time = next_arrival
            continue

        idx, chosen = min(ready, key=lambda item: (item[1].burst_time, item[1].arrival_time, item[0]))
        start = current_time
        end = start + chosen.burst_time
        gantt.append(GanttBlock(pid=chosen.pid, start=start, end=end))
        completion_times[chosen.pid] = end
        completed[idx] = True
        completed_count += 1
        current_time = end

    return _build_result("SJF (Non-Preemptive)", procs, completion_times, gantt)


def simulate_sjf_preemptive(processes: List[ProcessInput]) -> SchedulingResult:
    """Simulate Shortest Job First Preemptive (Shortest Remaining Time First)."""
    procs = _validate_processes(processes)
    n = len(procs)
    remaining = [p.burst_time for p in procs]
    completed_count = 0
    current_time = 0
    completion_times: dict[str, int] = {}
    gantt: List[GanttBlock] = []
    last_idx: Optional[int] = None

    while completed_count < n:
        ready = [
            i for i in range(n) if remaining[i] > 0 and procs[i].arrival_time <= current_time
        ]
        if not ready:
            next_arrival = min(procs[i].arrival_time for i in range(n) if remaining[i] > 0)
            gantt.append(GanttBlock(pid="IDLE", start=current_time, end=next_arrival, is_idle=True))
            current_time = next_arrival
            last_idx = None
            continue

        # Prefer currently running process on equal remaining time to avoid unnecessary preemption.
        chosen_idx = min(
            ready,
            key=lambda i: (
                remaining[i],
                0 if i == last_idx else 1,
                procs[i].arrival_time,
                i,
            ),
        )

        # Jump directly to the next interesting event (completion or earlier future arrival).
        future_arrivals = [
            procs[i].arrival_time
            for i in range(n)
            if remaining[i] > 0 and procs[i].arrival_time > current_time
        ]
        next_event = current_time + remaining[chosen_idx]
        if future_arrivals:
            next_event = min(next_event, min(future_arrivals))

        step = next_event - current_time
        gantt.append(GanttBlock(pid=procs[chosen_idx].pid, start=current_time, end=next_event))
        remaining[chosen_idx] -= step
        current_time = next_event
        last_idx = chosen_idx

        if remaining[chosen_idx] == 0:
            completion_times[procs[chosen_idx].pid] = current_time
            completed_count += 1
            last_idx = None

    return _build_result("SJF (Preemptive / SRTF)", procs, completion_times, gantt)


def simulate_round_robin(processes: List[ProcessInput], quantum: int) -> SchedulingResult:
    """Simulate Round Robin scheduling with the specified time quantum."""
    if quantum <= 0:
        raise ValueError("Time quantum must be greater than 0.")
    procs = _validate_processes(processes)
    n = len(procs)
    remaining = [p.burst_time for p in procs]
    order_by_arrival = sorted(range(n), key=lambda i: (procs[i].arrival_time, i))
    next_to_arrive = 0

    ready_queue: deque[int] = deque()
    current_time = 0
    completion_times: dict[str, int] = {}
    gantt: List[GanttBlock] = []
    completed_count = 0

    while completed_count < n:
        while next_to_arrive < n and procs[order_by_arrival[next_to_arrive]].arrival_time <= current_time:
            ready_queue.append(order_by_arrival[next_to_arrive])
            next_to_arrive += 1

        if not ready_queue:
            next_arrival = procs[order_by_arrival[next_to_arrive]].arrival_time
            gantt.append(GanttBlock(pid="IDLE", start=current_time, end=next_arrival, is_idle=True))
            current_time = next_arrival
            continue

        idx = ready_queue.popleft()
        run_time = min(quantum, remaining[idx])
        start = current_time
        end = start + run_time
        gantt.append(GanttBlock(pid=procs[idx].pid, start=start, end=end))
        remaining[idx] -= run_time
        current_time = end

        # Enqueue newly arrived processes before re-queueing the current process.
        while next_to_arrive < n and procs[order_by_arrival[next_to_arrive]].arrival_time <= current_time:
            ready_queue.append(order_by_arrival[next_to_arrive])
            next_to_arrive += 1

        if remaining[idx] > 0:
            ready_queue.append(idx)
        else:
            completion_times[procs[idx].pid] = current_time
            completed_count += 1

    return _build_result(
        f"Round Robin (Quantum = {quantum})",
        procs,
        completion_times,
        gantt,
        quantum=quantum,
    )


def simulate_all_cpu_algorithms(
    processes: List[ProcessInput],
    quantum: int,
) -> List[SchedulingResult]:
    """Run all four CPU scheduling algorithms on the same workload."""
    return [
        simulate_fcfs(processes),
        simulate_sjf_non_preemptive(processes),
        simulate_sjf_preemptive(processes),
        simulate_round_robin(processes, quantum),
    ]
