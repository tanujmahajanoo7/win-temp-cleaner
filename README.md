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

## 🚀 Quick Start

### 1. Install the dependency

```bash
pip install -r requirements.txt
```

### 2. Run the app

**Option A — Normal (user temp only):**
```bash
python temp_cleaner.py
```

**Option B — With admin privileges (recommended):**
Double-click **`run_as_admin.bat`** — it will trigger a UAC prompt and then launch the app with elevated privileges so it can also clean `C:\Windows\Temp`.

---

## 🔐 Running with Admin Privileges

To delete files in `C:\Windows\Temp`, the script needs **Administrator** access.

### Method 1: Batch Launcher (easiest)
Just double-click `run_as_admin.bat`. It automatically requests elevation.

### Method 2: Manual
1. Right-click **Command Prompt** or **PowerShell** → **Run as administrator**
2. Navigate to this folder
3. Run `python temp_cleaner.py`

### Method 3: Application Manifest (for `.exe` packaging)
If you package this with **PyInstaller**, you can embed a manifest that forces admin:

```bash
pyinstaller --onefile --uac-admin --windowed temp_cleaner.py
```

The `--uac-admin` flag tells Windows to always request elevation.

---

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


## 🚀 How to Run This Utility

### Option 1: For Developers (Running from Source)
1. **Clone the repository:**
   ```bash
   git clone [https://github.com/YOUR_USERNAME/temp-file-cleaner.git](https://github.com/YOUR_USERNAME/temp-file-cleaner.git)
   cd temp-file-cleaner"# win-temp-cleaner" 
