# Mini OS Resource Manager

**Name:** __Pooja Aggarwal____  **Roll No:** ______  **Course:** Operating Systems

A menu-driven Python application that simulates how an operating system manages
the CPU, memory, resources and disk, and compares the algorithms.

| Module | Algorithms | File |
|---|---|---|
| CPU scheduling | FCFS, SJF, Priority, Round Robin | `modules/scheduling.py` |
| Memory | FIFO, LRU, Optimal page replacement | `modules/memory.py` |
| Deadlock | Banker's algorithm (safety and request) | `modules/deadlock.py` |
| Storage | FCFS, SSTF, SCAN, C-SCAN disk scheduling | `modules/disk.py` |
| Reporting | Tables, CSV, charts | `modules/analysis.py` |

## Requirements
- Python 3.8 or newer
- `pip install -r requirements.txt` (matplotlib, only needed for charts)
- Bash for the scripts (on Windows use Git Bash or WSL)

## How to run
Run these inside the project folder.

```bash
python3 main.py                 # menu (Windows: python main.py)
python3 main.py --analyze       # analysis report, CSV and charts
python3 main.py --input my.json # use your own input file
python3 -m unittest discover -s tests -t . -v   # tests

bash scripts/run.sh             # same as main.py
bash scripts/run_tests.sh       # tests, result saved to output/
bash scripts/system_info.sh     # real OS information (best on Linux/WSL)
```

## Sample input
`data/sample_input.json`. In the menu, answer `y` to use it or `n` to type your own values.

## Folder structure
```
main.py        menu and error handling
modules/       one file per OS module
data/          sample input
scripts/       Bash scripts
tests/         test cases
docs/          design, report, test cases, viva questions
output/        traces, trace images, charts, CSV, test results, activity log
screenshots/   put your own screenshots here
```

## Conventions used
- Priority: a smaller number means higher priority.
- SJF and Priority are non-preemptive. Ties go to the earlier arrival.
- Round Robin: a process arriving during a time slice joins the queue before the preempted one.
- SCAN / C-SCAN: the head goes to the disk end only if requests remain on the other side.
- C-SCAN: the return jump is counted in total head movement.
