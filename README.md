# Linux Monitor Lite

A small, beginner-friendly Python project that displays Linux system information (OS, uptime, CPU usage, RAM, disk space, and load average) using Python's built-in libraries and `/proc`.

---

## Features

* Shows hostname, Linux distro, kernel version, and uptime
* Measures CPU usage % directly from `/proc/stat`
* Displays RAM usage from `/proc/meminfo`
* Checks disk space usage using `shutil.disk_usage`
* Includes a simple live auto-refresh mode and an 80% health warning check
* Zero external packages required (uses only Python standard library)

---

## Technologies Used

* Python 3
* `os`, `platform`, `shutil`, `socket`, `pathlib`
* Linux `/proc` filesystem (`/proc/stat`, `/proc/meminfo`, `/proc/uptime`, `/proc/loadavg`)

---

## Project Structure

```text
Linux-Monitor-Lite/
│
├── monitor.py
├── README.md
└── LICENSE
```

---

## How to Run

1. Clone or download the project:

```bash
git clone https://github.com/Somya-aa/Linux-Monitor-Lite.git
cd Linux-Monitor-Lite
```

2. Run the interactive menu:

```bash
python3 monitor.py
```

3. Or print a quick one-time report:

```bash
python3 monitor.py --once
```

---

## Example Output

```text
================================================
        LINUX SYSTEM MONITOR (LITE)
================================================
Hostname : ubuntu-laptop
OS       : Ubuntu 24.04.1 LTS
Kernel   : 6.8.0-45-generic (x86_64)
Uptime   : 1d 4h 22m
CPU Cores: 8
CPU Usage: 18.4%
Memory   : 5.21 GB / 15.6 GB (33.4%)
Disk (/): 42.15 GB / 118.4 GB (35.6% used, 70.12 GB free)
Load Avg : 0.65 0.58 0.49
================================================

--- Health Check ---
[OK] All checked metrics are below 80.0%.
```

---

## License

This project is licensed under the [MIT License](LICENSE).
