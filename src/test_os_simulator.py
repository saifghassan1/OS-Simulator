"""Unit tests for CPU Scheduling, Contiguous Memory Allocation, and Page Replacement."""

import unittest

from cpu_scheduling import (
    ProcessInput,
    simulate_all_cpu_algorithms,
    simulate_fcfs,
    simulate_round_robin,
    simulate_sjf_non_preemptive,
    simulate_sjf_preemptive,
)
from memory_allocation import (
    MemoryProcessInput,
    simulate_all_memory_strategies,
    simulate_memory_allocation,
)
from page_replacement import (
    simulate_all_page_replacement,
    simulate_fifo,
    simulate_lru,
    simulate_optimal,
)


class TestCPUScheduling(unittest.TestCase):
    def test_fcfs_zero_arrival_default(self):
        procs = [
            ProcessInput("P1", burst_time=24),
            ProcessInput("P2", burst_time=3),
            ProcessInput("P3", burst_time=3),
        ]
        res = simulate_fcfs(procs)
        self.assertAlmostEqual(res.average_waiting_time, 17.0)
        self.assertAlmostEqual(res.average_turnaround_time, 27.0)
        self.assertEqual([r.waiting_time for r in res.process_results], [0, 24, 27])

    def test_fcfs_with_idle_gap(self):
        procs = [
            ProcessInput("P1", arrival_time=2, burst_time=3),
            ProcessInput("P2", arrival_time=8, burst_time=4),
        ]
        res = simulate_fcfs(procs)
        self.assertEqual(
            [(b.pid, b.start, b.end, b.is_idle) for b in res.gantt_chart],
            [("IDLE", 0, 2, True), ("P1", 2, 5, False), ("IDLE", 5, 8, True), ("P2", 8, 12, False)],
        )
        self.assertAlmostEqual(res.average_waiting_time, 0.0)
        self.assertAlmostEqual(res.average_turnaround_time, 3.5)

    def test_sjf_non_preemptive(self):
        procs = [
            ProcessInput("P1", 0, 6),
            ProcessInput("P2", 0, 8),
            ProcessInput("P3", 0, 7),
            ProcessInput("P4", 0, 3),
        ]
        res = simulate_sjf_non_preemptive(procs)
        self.assertAlmostEqual(res.average_waiting_time, 7.0)
        self.assertAlmostEqual(res.average_turnaround_time, 13.0)
        self.assertEqual([b.pid for b in res.gantt_chart], ["P4", "P1", "P3", "P2"])

    def test_sjf_preemptive_srtf(self):
        procs = [
            ProcessInput("P1", 0, 8),
            ProcessInput("P2", 1, 4),
            ProcessInput("P3", 2, 9),
            ProcessInput("P4", 3, 5),
        ]
        res = simulate_sjf_preemptive(procs)
        self.assertAlmostEqual(res.average_waiting_time, 6.5)
        self.assertAlmostEqual(res.average_turnaround_time, 13.0)
        self.assertEqual(
            [(b.pid, b.start, b.end) for b in res.gantt_chart],
            [("P1", 0, 1), ("P2", 1, 5), ("P4", 5, 10), ("P1", 10, 17), ("P3", 17, 26)],
        )

    def test_round_robin_classic(self):
        procs = [
            ProcessInput("P1", 0, 24),
            ProcessInput("P2", 0, 3),
            ProcessInput("P3", 0, 3),
        ]
        res = simulate_round_robin(procs, quantum=4)
        self.assertAlmostEqual(res.average_waiting_time, 17 / 3)
        self.assertAlmostEqual(res.average_turnaround_time, 47 / 3)

    def test_round_robin_staggered_arrival(self):
        procs = [
            ProcessInput("P1", 0, 5),
            ProcessInput("P2", 1, 3),
            ProcessInput("P3", 2, 1),
        ]
        res = simulate_round_robin(procs, quantum=2)
        # t=0: P1 runs [0,2], P2 arrives at 1, P3 arrives at 2 -> queue [P2, P3, P1]
        # t=2: P2 runs [2,4] -> queue [P3, P1, P2]
        # t=4: P3 runs [4,5] -> queue [P1, P2]
        # t=5: P1 runs [5,7] -> queue [P2, P1]
        # t=7: P2 runs [7,8] -> queue [P1]
        # t=8: P1 runs [8,9]
        by_pid = {r.pid: r for r in res.process_results}
        self.assertEqual(by_pid["P1"].completion_time, 9)
        self.assertEqual(by_pid["P2"].completion_time, 8)
        self.assertEqual(by_pid["P3"].completion_time, 5)

    def test_simulate_all_cpu_returns_four(self):
        procs = [ProcessInput("P1", 0, 5), ProcessInput("P2", 1, 3)]
        results = simulate_all_cpu_algorithms(procs, quantum=2)
        self.assertEqual(len(results), 4)


class TestMemoryAllocation(unittest.TestCase):
    def setUp(self):
        self.blocks = [100, 500, 200, 300, 600]
        self.procs = [
            MemoryProcessInput("P1", 212),
            MemoryProcessInput("P2", 417),
            MemoryProcessInput("P3", 112),
            MemoryProcessInput("P4", 426),
        ]

    def test_fixed_partition_silberschatz(self):
        ff = simulate_memory_allocation(self.blocks, self.procs, "First Fit", allow_splitting=False)
        bf = simulate_memory_allocation(self.blocks, self.procs, "Best Fit", allow_splitting=False)
        wf = simulate_memory_allocation(self.blocks, self.procs, "Worst Fit", allow_splitting=False)

        self.assertEqual([a.block_index for a in ff.allocations], [1, 4, 2, None])
        self.assertEqual([a.block_index for a in bf.allocations], [3, 1, 2, 4])
        self.assertEqual([a.block_index for a in wf.allocations], [4, 1, 3, None])
        self.assertEqual(bf.allocated_count, 4)
        self.assertEqual(bf.unallocated_count, 0)

    def test_dynamic_splitting_mode(self):
        all_res = simulate_all_memory_strategies(self.blocks, self.procs, allow_splitting=True)
        ff, bf, wf = all_res
        # First Fit splits Block 2 (500) -> P1 (212) + free 288, then P3 (112) fits in that 288!
        self.assertEqual([a.block_index for a in ff.allocations], [1, 4, 1, None])
        self.assertEqual([a.block_index for a in bf.allocations], [3, 1, 2, 4])
        # Worst Fit splits Block 5 (600) -> P1 (212) + free 388, then P3 (112) fits in that 388!
        self.assertEqual([a.block_index for a in wf.allocations], [4, 1, 4, None])
        self.assertEqual(sum(seg.size for seg in wf.memory_segments), sum(self.blocks))


class TestPageReplacement(unittest.TestCase):
    def setUp(self):
        self.refs = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1]
        self.frames = 3

    def test_silberschatz_classic(self):
        fifo, opt, lru = simulate_all_page_replacement(self.frames, self.refs)

        self.assertEqual(fifo.page_faults, 15)
        self.assertEqual(fifo.page_hits, 5)
        self.assertAlmostEqual(fifo.hit_ratio, 0.25)
        self.assertAlmostEqual(fifo.miss_ratio, 0.75)

        self.assertEqual(opt.page_faults, 9)
        self.assertEqual(opt.page_hits, 11)
        self.assertAlmostEqual(opt.hit_ratio, 0.55)
        self.assertAlmostEqual(opt.miss_ratio, 0.45)

        self.assertEqual(lru.page_faults, 12)
        self.assertEqual(lru.page_hits, 8)
        self.assertAlmostEqual(lru.hit_ratio, 0.40)
        self.assertAlmostEqual(lru.miss_ratio, 0.60)

    def test_single_frame_all_miss_unless_repeat(self):
        res = simulate_fifo(1, [1, 1, 2, 2, 1])
        self.assertEqual(res.page_faults, 3)
        self.assertEqual(res.page_hits, 2)


if __name__ == "__main__":
    unittest.main()
