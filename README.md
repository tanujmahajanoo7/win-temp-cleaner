# 🧹 Temp File Cleaner

A modern, dark-themed Windows desktop utility built with **Python** and **CustomTkinter** that scans and removes temporary files to reclaim disk space.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![CustomTkinter](https://img.shields.io/badge/CustomTkinter-5.2+-green)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey?logo=windows)

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| **Dual-target scan** | Scans both `%TEMP%` (user) and `C:\Windows\Temp` (system) |
| **Safe deletion** | Skips files in use — never crashes on locked files |
| **Live progress** | Real-time progress bar and activity log |
| **Stats dashboard** | Shows files/folders found and total size at a glance |
| **Dark theme** | Sleek, GitHub-inspired dark UI |

---

## 🚀 Quick Start (Easiest Way)

You don't need to install Python to use this tool. Just download the standalone executable:

* **Download:** Get the latest `TempCleaner.exe` from the Releases Page.
* **Run:** Double-click the file to launch.
* **Note:** To clean system-level files (`C:\Windows\Temp`), right-click the `.exe` and select "Run as Administrator".

## 📁 Project Structure

```
temp file deletion/
├── temp_cleaner.py       # Main application
├── run_as_admin.bat      # UAC-elevated launcher
├── requirements.txt      # Python dependencies
└── README.md             # This file
```

---

## ⚠️ Safety Notes

- The app uses `try-except` around **every** file and folder deletion.
- Locked / in-use files are **skipped** — the log shows `🔒 File in use`.
- Scanning uses `os.walk()` and deletion uses `os.remove()` / `shutil.rmtree()`.
- No system-critical files are touched — only contents of temp directories.

