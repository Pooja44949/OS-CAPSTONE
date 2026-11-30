#!/usr/bin/env python3
"""Mini OS Resource Manager - menu driven application."""
import argparse
import os
import subprocess
import sys

from modules import analysis, deadlock, disk, memory, scheduling
from modules.utils import BASE_DIR, OUTPUT_DIR, check_int, get_logger, parse_int_list

log = get_logger()
DEFAULT_INPUT = os.path.join(BASE_DIR, "data", "sample_input.json")

MENU = """
========= MINI OS RESOURCE MANAGER =========
 1. CPU Scheduling
 2. Memory Management (Page Replacement)
 3. Deadlock Avoidance (Banker's Algorithm)
 4. Disk Scheduling
 5. Analysis and Comparison Report
 6. System Information (Bash script)
 0. Exit
============================================"""


def ask(prompt):
    return input(prompt).strip()


def use_sample():
    while True:
        choice = ask("Use sample data? (y/n): ").lower()
        if choice in ("y", "n"):
            return choice == "y"
        print("Please type y or n.")


def cpu_menu(data):
    if use_sample():
        section = data["scheduling"]
        records = section["datasets"][0]["processes"]
        quantum = section["quantum"]
    else:
        count = check_int(ask("Number of processes (1-20): "), "Number of processes", 1, 20)
        records = []
        for i in range(1, count + 1):
            values = parse_int_list(ask(f"P{i} -> arrival burst priority: "), f"P{i} values")
            if len(values) != 3:
                raise ValueError("Enter exactly 3 numbers: arrival burst priority")
            records.append({"pid": f"P{i}", "arrival": values[0],
                            "burst": values[1], "priority": values[2]})
        quantum = ask("Time quantum for Round Robin: ")
    processes = scheduling.build_processes(records)
    quantum = check_int(quantum, "Time quantum", 1)
    for name, (gantt, metrics) in scheduling.run_all(processes, quantum).items():
        print(scheduling.format_result(name, gantt, metrics))


def memory_menu(data):
    if use_sample():
        pages = data["memory"]["reference_string"]
        frames = data["memory"]["frame_counts"][0]
    else:
        pages = parse_int_list(ask("Page reference string (e.g. 7 0 1 2 0 3): "), "Page")
        frames = ask("Number of frames: ")
    pages, frames = memory.validate(pages, frames)
    for name, result in memory.run_all(pages, frames).items():
        print(memory.format_result(name, result, frames))


def deadlock_menu(data):
    if use_sample():
        k = data["deadlock"]
        banker = deadlock.Banker(k["available"], k["maximum"], k["allocation"])
    else:
        available = parse_int_list(ask("Available resources (e.g. 3 3 2): "), "Available")
        count = check_int(ask("Number of processes (1-20): "), "Number of processes", 1, 20)
        maximum, allocation = [], []
        for i in range(count):
            allocation.append(parse_int_list(ask(f"P{i} allocation: "), "Allocation"))
            maximum.append(parse_int_list(ask(f"P{i} maximum: "), "Maximum"))
        banker = deadlock.Banker(available, maximum, allocation)
    print(banker.format_state())
    while True:
        pid = ask("\nProcess number to make a request (Enter to go back): ")
        if not pid:
            return
        request = parse_int_list(ask("Request vector: "), "Request")
        granted, message = banker.request(pid, request)
        log.info("Banker request P%s %s granted=%s", pid, request, granted)
        print(message)
        if granted:
            print(banker.format_state())


def disk_menu(data):
    if use_sample():
        d = data["disk"]
        requests, head, size, direction = d["requests"], d["head"], d["size"], d["direction"]
    else:
        size = check_int(ask("Total cylinders (e.g. 200): "), "Disk size", 1)
        requests = parse_int_list(ask("Request queue: "), "Cylinder request")
        head = ask("Current head position: ")
        direction = ask("Direction (up/down): ")
    print(disk.format_results(disk.run_all(requests, head, size, direction)))


def report_menu(data):
    print(analysis.run_analysis(data))
    print(f"\nSaved report, CSV and charts in: {OUTPUT_DIR}")


def system_info(_data):
    script = os.path.join(BASE_DIR, "scripts", "system_info.sh")
    try:
        subprocess.run(["bash", script], check=True, timeout=20)
    except FileNotFoundError:
        print("Bash is not available. On Windows use Git Bash or WSL.")
    except subprocess.SubprocessError as error:
        log.error("System info failed: %s", error)
        print("Could not run the system information script.")


ACTIONS = {"1": cpu_menu, "2": memory_menu, "3": deadlock_menu,
           "4": disk_menu, "5": report_menu, "6": system_info}


def main():
    parser = argparse.ArgumentParser(description="Mini OS Resource Manager")
    parser.add_argument("--input", default=DEFAULT_INPUT, help="JSON input file")
    parser.add_argument("--analyze", action="store_true",
                        help="create the analysis report and exit")
    args = parser.parse_args()
    log.info("Application started")
    try:
        data = analysis.load_data(args.input)
        if args.analyze:
            report_menu(data)
            log.info("Analysis completed")
            return 0
    except (ValueError, OSError) as error:
        log.error("Startup/analysis failed: %s", error)
        print(f"Error: {error}")
        return 1

    while True:
        try:
            print(MENU)
            choice = ask("Enter your choice: ")
            if choice == "0":
                break
            action = ACTIONS.get(choice)
            if action is None:
                log.warning("Invalid menu choice: %r", choice)
                print("Invalid choice. Enter a number from 0 to 6.")
                continue
            log.info("Running option %s", choice)
            action(data)
            log.info("Option %s completed", choice)
        except ValueError as error:
            log.warning("Invalid input: %s", error)
            print(f"Input error: {error}")
        except (KeyError, IndexError, TypeError) as error:
            log.error("Bad data in input file: %r", error)
            print(f"Input file has missing or wrong data: {error!r}")
        except OSError as error:
            log.error("File error: %s", error)
            print(f"File error: {error}")
        except (KeyboardInterrupt, EOFError):
            print()
            break
    log.info("Application closed")
    print("Goodbye!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
