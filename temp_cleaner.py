"""
Temp File Cleaner — A modern Windows utility built with CustomTkinter.

Targets:
  • %TEMP%           (User temp folder)
  • C:\\Windows\\Temp  (System temp folder — requires Admin privileges)

Run with Administrator privileges for full access:
  Right-click → "Run as administrator"  (or use the included .bat launcher)
"""

import os
import sys
import shutil
import threading
import tempfile
from datetime import datetime

import customtkinter as ctk


# ──────────────────────────────── Colour Palette ────────────────────────────────
BG_DARK      = "#0d1117"
CARD_BG      = "#161b22"
ACCENT       = "#58a6ff"
ACCENT_HOVER = "#79c0ff"
SUCCESS      = "#3fb950"
WARNING      = "#d29922"
DANGER       = "#f85149"
TEXT_PRIMARY  = "#e6edf3"
TEXT_SECONDARY = "#8b949e"
BORDER       = "#30363d"


class TempCleanerApp(ctk.CTk):
    """Main application window."""

    def __init__(self) -> None:
        super().__init__()

        # ── Window setup ────────────────────────────────────────────────────
        self.title("🧹 Temp File Cleaner")
        self.geometry("780x680")
        self.minsize(640, 520)
        self.configure(fg_color=BG_DARK)
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # State
        self._scanned_files: list[str] = []
        self._scanned_dirs: list[str] = []
        self._total_size: int = 0
        self._is_busy = False

        # Target directories
        self._targets = [
            ("User Temp", tempfile.gettempdir()),          # %TEMP%
            ("System Temp", r"C:\Windows\Temp"),
        ]

        self._build_ui()

    # ──────────────────────────── UI Construction ───────────────────────────
    def _build_ui(self) -> None:
        # ── Header ──────────────────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color=CARD_BG, corner_radius=12,
                              border_width=1, border_color=BORDER)
        header.pack(fill="x", padx=18, pady=(18, 8))

        title_label = ctk.CTkLabel(
            header, text="🧹  Temp File Cleaner",
            font=ctk.CTkFont(family="Segoe UI", size=26, weight="bold"),
            text_color=TEXT_PRIMARY,
        )
        title_label.pack(side="left", padx=20, pady=14)

        subtitle = ctk.CTkLabel(
            header, text="Reclaim disk space by removing temporary files",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=TEXT_SECONDARY,
        )
        subtitle.pack(side="left", padx=(0, 20), pady=14)

        # ── Target paths info ──────────────────────────────────────────────
        paths_frame = ctk.CTkFrame(self, fg_color=CARD_BG, corner_radius=12,
                                   border_width=1, border_color=BORDER)
        paths_frame.pack(fill="x", padx=18, pady=8)

        for label, path in self._targets:
            row = ctk.CTkFrame(paths_frame, fg_color="transparent")
            row.pack(fill="x", padx=16, pady=(6, 2))
            ctk.CTkLabel(
                row, text=f"📂 {label}:", width=120, anchor="w",
                font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                text_color=ACCENT,
            ).pack(side="left")
            ctk.CTkLabel(
                row, text=path, anchor="w",
                font=ctk.CTkFont(family="Consolas", size=12),
                text_color=TEXT_SECONDARY,
            ).pack(side="left", padx=8)

        # bottom padding
        ctk.CTkLabel(paths_frame, text="", height=4).pack()

        # ── Stats row ──────────────────────────────────────────────────────
        stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        stats_frame.pack(fill="x", padx=18, pady=4)

        self._stat_files = self._make_stat_card(stats_frame, "Files Found", "0")
        self._stat_dirs  = self._make_stat_card(stats_frame, "Folders Found", "0")
        self._stat_size  = self._make_stat_card(stats_frame, "Total Size", "0 B")

        # ── Buttons row ────────────────────────────────────────────────────
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=18, pady=8)

        self.scan_btn = ctk.CTkButton(
            btn_frame, text="🔍  Scan", width=200, height=44,
            font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"),
            fg_color=ACCENT, hover_color=ACCENT_HOVER,
            text_color="#0d1117", corner_radius=10,
            command=self._on_scan,
        )
        self.scan_btn.pack(side="left", padx=(0, 12))

        self.clean_btn = ctk.CTkButton(
            btn_frame, text="🗑️  Clean Now", width=200, height=44,
            font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"),
            fg_color=DANGER, hover_color="#da3633",
            text_color="#ffffff", corner_radius=10,
            state="disabled",
            command=self._on_clean,
        )
        self.clean_btn.pack(side="left", padx=(0, 12))

        # Progress bar (hidden initially)
        self.progress = ctk.CTkProgressBar(
            btn_frame, width=200, height=14,
            progress_color=SUCCESS, fg_color=BORDER,
            corner_radius=7,
        )
        self.progress.pack(side="right", padx=8)
        self.progress.set(0)

        # ── Log area ──────────────────────────────────────────────────────
        log_frame = ctk.CTkFrame(self, fg_color=CARD_BG, corner_radius=12,
                                 border_width=1, border_color=BORDER)
        log_frame.pack(fill="both", expand=True, padx=18, pady=(8, 18))

        log_header = ctk.CTkLabel(
            log_frame, text="📋  Activity Log",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            text_color=TEXT_PRIMARY, anchor="w",
        )
        log_header.pack(fill="x", padx=16, pady=(10, 4))

        self.log_box = ctk.CTkTextbox(
            log_frame, font=ctk.CTkFont(family="Consolas", size=12),
            fg_color="#0d1117", text_color=TEXT_SECONDARY,
            border_width=1, border_color=BORDER, corner_radius=8,
            wrap="word", state="disabled",
        )
        self.log_box.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        # ── Status bar ─────────────────────────────────────────────────────
        self.status_label = ctk.CTkLabel(
            self, text="Ready — click Scan to begin",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=TEXT_SECONDARY,
        )
        self.status_label.pack(side="bottom", pady=(0, 6))

    # ── Helper: stat card ──────────────────────────────────────────────────
    def _make_stat_card(self, parent, label: str, value: str) -> ctk.CTkLabel:
        card = ctk.CTkFrame(parent, fg_color=CARD_BG, corner_radius=10,
                            border_width=1, border_color=BORDER, width=220, height=56)
        card.pack(side="left", expand=True, fill="x", padx=4)
        card.pack_propagate(False)

        ctk.CTkLabel(
            card, text=label,
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color=TEXT_SECONDARY,
        ).pack(anchor="w", padx=14, pady=(6, 0))

        val = ctk.CTkLabel(
            card, text=value,
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color=TEXT_PRIMARY,
        )
        val.pack(anchor="w", padx=14)
        return val

    # ──────────────────────────── Logging ───────────────────────────────────
    def _log(self, message: str) -> None:
        """Append a timestamped message to the log textbox (thread-safe)."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        line = f"[{timestamp}]  {message}\n"

        def _append():
            self.log_box.configure(state="normal")
            self.log_box.insert("end", line)
            self.log_box.see("end")
            self.log_box.configure(state="disabled")

        # schedule on UI thread
        self.after(0, _append)

    def _set_status(self, text: str) -> None:
        self.after(0, lambda: self.status_label.configure(text=text))

    # ──────────────────────────── Scan Logic ────────────────────────────────
    def _on_scan(self) -> None:
        if self._is_busy:
            return
        self._is_busy = True
        self.scan_btn.configure(state="disabled")
        self.clean_btn.configure(state="disabled")
        self.progress.set(0)
        self._scanned_files.clear()
        self._scanned_dirs.clear()
        self._total_size = 0

        # Clear log
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.configure(state="disabled")

        threading.Thread(target=self._scan_worker, daemon=True).start()

    def _scan_worker(self) -> None:
        self._log("🔍  Scan started …")
        self._set_status("Scanning …")

        for label, base_path in self._targets:
            if not os.path.isdir(base_path):
                self._log(f"⚠️  {label} path not found: {base_path}")
                continue

            self._log(f"📂  Scanning {label}: {base_path}")
            try:
                for root, dirs, files in os.walk(base_path, topdown=False):
                    for fname in files:
                        fpath = os.path.join(root, fname)
                        try:
                            size = os.path.getsize(fpath)
                        except OSError:
                            size = 0
                        self._scanned_files.append(fpath)
                        self._total_size += size
                    for dname in dirs:
                        dpath = os.path.join(root, dname)
                        self._scanned_dirs.append(dpath)
            except PermissionError:
                self._log(f"🔒  Permission denied while scanning {base_path}")

        # Update UI
        self.after(0, self._update_stats)
        file_count = len(self._scanned_files)
        dir_count = len(self._scanned_dirs)
        self._log(
            f"✅  Scan complete — {file_count} files, "
            f"{dir_count} folders, {self._fmt_size(self._total_size)}"
        )
        self._set_status("Scan complete — review and click Clean Now")
        self.after(0, lambda: self.scan_btn.configure(state="normal"))
        if file_count or dir_count:
            self.after(0, lambda: self.clean_btn.configure(state="normal"))
        self._is_busy = False

    # ──────────────────────────── Clean Logic ───────────────────────────────
    def _on_clean(self) -> None:
        if self._is_busy:
            return
        self._is_busy = True
        self.scan_btn.configure(state="disabled")
        self.clean_btn.configure(state="disabled")
        self.progress.set(0)
        threading.Thread(target=self._clean_worker, daemon=True).start()

    def _clean_worker(self) -> None:
        self._log("🗑️  Cleaning started …")
        self._set_status("Cleaning …")

        total_items = len(self._scanned_files) + len(self._scanned_dirs)
        if total_items == 0:
            self._log("⚠️  Nothing to clean.")
            self._is_busy = False
            return

        deleted_files = 0
        deleted_dirs = 0
        skipped = 0
        freed = 0
        processed = 0

        # ── Delete files first ──────────────────────────────────────────
        for fpath in self._scanned_files:
            processed += 1
            try:
                size = os.path.getsize(fpath)
                os.remove(fpath)
                deleted_files += 1
                freed += size
                self._log(f"  ✓ Deleted: {fpath}")
            except PermissionError:
                skipped += 1
                self._log(f"  🔒 File in use / access denied: {fpath}")
            except FileNotFoundError:
                pass  # already gone
            except OSError as exc:
                skipped += 1
                self._log(f"  ⚠️ Error: {exc}")

            # Update progress bar
            self.after(0, lambda p=processed / total_items: self.progress.set(p))

        # ── Delete empty directories ────────────────────────────────────
        for dpath in self._scanned_dirs:
            processed += 1
            try:
                shutil.rmtree(dpath)
                deleted_dirs += 1
                self._log(f"  ✓ Removed folder: {dpath}")
            except PermissionError:
                skipped += 1
                self._log(f"  🔒 Folder in use / access denied: {dpath}")
            except FileNotFoundError:
                pass
            except OSError as exc:
                skipped += 1
                self._log(f"  ⚠️ Error: {exc}")

            self.after(0, lambda p=processed / total_items: self.progress.set(p))

        self.after(0, lambda: self.progress.set(1.0))

        self._log("")
        self._log("━" * 52)
        self._log(f"🎉  Cleaning complete!")
        self._log(f"     Files deleted : {deleted_files}")
        self._log(f"     Folders removed: {deleted_dirs}")
        self._log(f"     Skipped       : {skipped}")
        self._log(f"     Space freed   : {self._fmt_size(freed)}")
        self._log("━" * 52)

        self._set_status(
            f"Done — freed {self._fmt_size(freed)}, "
            f"skipped {skipped} items"
        )

        # Reset state
        self._scanned_files.clear()
        self._scanned_dirs.clear()
        self._total_size = 0
        self.after(0, self._update_stats)
        self.after(0, lambda: self.scan_btn.configure(state="normal"))
        self._is_busy = False

    # ──────────────────────────── Helpers ────────────────────────────────────
    def _update_stats(self) -> None:
        self._stat_files.configure(text=str(len(self._scanned_files)))
        self._stat_dirs.configure(text=str(len(self._scanned_dirs)))
        self._stat_size.configure(text=self._fmt_size(self._total_size))

    @staticmethod
    def _fmt_size(size_bytes: int) -> str:
        """Return a human-readable file size string."""
        for unit in ("B", "KB", "MB", "GB", "TB"):
            if abs(size_bytes) < 1024:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024  # type: ignore[assignment]
        return f"{size_bytes:.1f} PB"


# ──────────────────────────── Entry Point ───────────────────────────────────
if __name__ == "__main__":
    app = TempCleanerApp()
    app.mainloop()
