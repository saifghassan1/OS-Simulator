# OS Simulator

A desktop GUI simulator for CPU scheduling, contiguous memory allocation, and page replacement algorithms.

**Course:** Operating Systems (Section 101), Fall 2026, Prince Mohammad Bin Fahd University
**Instructor:** Dr. Rami Mustafa

| Member | ID |
|---|---|
| Saif Abu Issa | 202200549 |
| Muneer El Moussa | 202200639 |
| Tariq Hussein | 202300229 |

![Main menu](screenshots/menu.png)

## Features

| Module | Algorithms | Output |
|---|---|---|
| 1. CPU Scheduling | FCFS, SJF (non-preemptive), SJF (preemptive / SRTF), Round Robin | Per-process waiting and turnaround times, averages, Gantt chart |
| 2. Contiguous Memory Allocation | First Fit, Best Fit, Worst Fit | Allocation table, utilization, memory layout map |
| 3. Page Replacement | FIFO, Optimal, LRU (all computed together) | Page faults, hit and miss ratios, frame-by-frame trace |
| 4. Exit | | |

## Requirements

- Python 3.8 or newer
- `tkinter`, which is included with the standard Python installers for Windows and macOS. On Linux: `sudo apt install python3-tk`
- No third-party packages

## How to Run

Python does not need a separate compile step.

```bash
cd src
python3 main.py        # on Windows: python main.py
```

Each screen has a **Load Sample** button that fills in the textbook example used in the report and runs it.

## Running the Tests

```bash
cd src
python3 test_os_simulator.py
```

All 11 unit tests should pass.

## Sample Outputs

**CPU Scheduling** (P1–P4 with arrival times 0, 1, 2, 3, burst times 8, 4, 9, 5, quantum 3)

| Algorithm | Avg Waiting Time | Avg Turnaround Time |
|---|---|---|
| FCFS | 8.75 | 15.25 |
| SJF (Non-Preemptive) | 7.75 | 14.25 |
| SJF (Preemptive / SRTF) | 6.50 | 13.00 |
| Round Robin (q = 3) | 13.50 | 20.00 |

**Memory Allocation** (blocks 100, 500, 200, 300, 600 KB; processes 212, 417, 112, 426 KB)

| Strategy | Allocated | Utilization |
|---|---|---|
| First Fit | 3 / 4 | 43.59% |
| Best Fit | 4 / 4 | 68.65% |
| Worst Fit | 3 / 4 | 43.59% |

**Page Replacement** (3 frames; reference string 7 0 1 2 0 3 0 4 2 3 0 3 2 1 2 0 1 7 0 1)

| Algorithm | Page Faults | Hit Ratio | Miss Ratio |
|---|---|---|---|
| FIFO | 15 | 25.00% | 75.00% |
| Optimal | 9 | 55.00% | 45.00% |
| LRU | 12 | 40.00% | 60.00% |

Screenshots of every module are in [`screenshots/`](screenshots/).

## Repository Contents

| Path | Contents |
|---|---|
| `src/` | All Python source files |
| `os_simulator_source.zip` | The same source files as a single download |
| `report/` | Project report (Word and PDF) |
| `presentation/` | Demo presentation |
| `screenshots/` | Output screenshots for each requirement |
