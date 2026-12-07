"""Simple Linux System Monitor - beginner-friendly CLI tool."""

import os
import platform
import shutil
import socket
import sys
import time
from pathlib import Path


def get_os_name():
    """Return Linux distro name from /etc/os-release, or platform name."""
    os_release = Path("/etc/os-release")
    if os_release.exists():
        for line in os_release.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("PRETTY_NAME="):
                return line.split("=", 1)[1].strip().strip('"')
    return f"{platform.system()} {platform.release()}"


def get_uptime():
    """Read Linux uptime from /proc/uptime and format as days/hours/minutes."""
    uptime_file = Path("/proc/uptime")
    if not uptime_file.exists():
        return "N/A (Linux /proc/uptime not available)"
    seconds = int(float(uptime_file.read_text().split()[0]))
    days, rem = divmod(seconds, 86400)
    hours, rem = divmod(rem, 3600)
    minutes, _ = divmod(rem, 60)
    return f"{days}d {hours}h {minutes}m"


def get_cpu_usage():
    """Calculate CPU usage % from /proc/stat over a short 0.3s sample."""
    stat_file = Path("/proc/stat")
    if not stat_file.exists():
        return None

    def read_times():
        parts = stat_file.read_text().splitlines()[0].split()[1:]
        nums = [int(x) for x in parts]
        idle = nums[3] + (nums[4] if len(nums) > 4 else 0)
        return sum(nums), idle

    total1, idle1 = read_times()
    time.sleep(0.3)
    total2, idle2 = read_times()

    total_diff = total2 - total1
    idle_diff = idle2 - idle1
    if total_diff <= 0:
        return 0.0
    return round(((total_diff - idle_diff) / total_diff) * 100, 1)


def get_memory_info():
    """Read RAM total and available from /proc/meminfo (returns GB)."""
    meminfo = Path("/proc/meminfo")
    if not meminfo.exists():
        return None

    data = {}
    for line in meminfo.read_text().splitlines():
        if ":" in line:
            key, val = line.split(":", 1)
            tokens = val.strip().split()
            if tokens and tokens[0].isdigit():
                data[key] = int(tokens[0])  # in kB

    total_gb = data.get("MemTotal", 0) / (1024 ** 2)
    avail_gb = data.get("MemAvailable", data.get("MemFree", 0)) / (1024 ** 2)
    used_gb = max(0.0, total_gb - avail_gb)
    percent = round((used_gb / total_gb) * 100, 1) if total_gb > 0 else 0.0
    return round(used_gb, 2), round(total_gb, 2), percent


def get_disk_info(path="/"):
    """Get disk usage for the given path in GB."""
    usage = shutil.disk_usage(path)
    total_gb = round(usage.total / (1024 ** 3), 2)
    used_gb = round(usage.used / (1024 ** 3), 2)
    free_gb = round(usage.free / (1024 ** 3), 2)
    percent = round((usage.used / usage.total) * 100, 1) if usage.total > 0 else 0.0
    return used_gb, total_gb, free_gb, percent


def show_summary():
    """Print a clean Linux system summary."""
    print("\n" + "=" * 48)
    print("        LINUX SYSTEM MONITOR (LITE)")
    print("=" * 48)
    print(f"Hostname : {socket.gethostname()}")
    print(f"OS       : {get_os_name()}")
    print(f"Kernel   : {platform.release()} ({platform.machine()})")
    print(f"Uptime   : {get_uptime()}")
    print(f"CPU Cores: {os.cpu_count() or 1}")

    cpu = get_cpu_usage()
    print(f"CPU Usage: {cpu}%" if cpu is not None else "CPU Usage: N/A (Linux /proc/stat only)")

    mem = get_memory_info()
    if mem is not None:
        used_gb, total_gb, mem_pct = mem
        print(f"Memory   : {used_gb} GB / {total_gb} GB ({mem_pct}%)")
    else:
        print("Memory   : N/A (Linux /proc/meminfo only)")

    disk_path = "/" if os.name != "nt" else os.path.abspath(os.sep)
    d_used, d_total, d_free, d_pct = get_disk_info(disk_path)
    print(f"Disk ({disk_path}): {d_used} GB / {d_total} GB ({d_pct}% used, {d_free} GB free)")

    load_file = Path("/proc/loadavg")
    if load_file.exists():
        loads = " ".join(load_file.read_text().split()[:3])
        print(f"Load Avg : {loads}")
    print("=" * 48)


def check_warnings(threshold=80.0):
    """Warn if CPU, RAM, or Disk usage is above the threshold."""
    warnings = []
    cpu = get_cpu_usage()
    if cpu is not None and cpu >= threshold:
        warnings.append(f"High CPU usage: {cpu}%")

    mem = get_memory_info()
    if mem is not None and mem[2] >= threshold:
        warnings.append(f"High Memory usage: {mem[2]}%")

    disk_path = "/" if os.name != "nt" else os.path.abspath(os.sep)
    _, _, _, disk_pct = get_disk_info(disk_path)
    if disk_pct >= threshold:
        warnings.append(f"High Disk usage ({disk_path}): {disk_pct}%")

    print("\n--- Health Check ---")
    if warnings:
        for w in warnings:
            print(f"[WARNING] {w}")
    else:
        print(f"[OK] All checked metrics are below {threshold}%.")


def live_watch(interval=2):
    """Refresh the summary every few seconds until Ctrl+C."""
    print(f"\nStarting live monitor (refresh every {interval}s). Press Ctrl+C to stop.")
    try:
        while True:
            os.system("cls" if os.name == "nt" else "clear")
            show_summary()
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\nStopped live monitor.")


def main():
    if "--once" in sys.argv:
        show_summary()
        check_warnings()
        return

    while True:
        print("\n=== Linux Monitor Menu ===")
        print("1. Show System Summary")
        print("2. Live Monitor (auto-refresh)")
        print("3. Health Warning Check (>80%)")
        print("4. Exit")

        choice = input("Choose an option (1-4): ").strip()
        if choice == "1":
            show_summary()
        elif choice == "2":
            live_watch()
        elif choice == "3":
            check_warnings()
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please enter 1, 2, 3, or 4.")


if __name__ == "__main__":
    main()
