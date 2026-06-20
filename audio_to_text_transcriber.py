#!/usr/bin/env python3
"""
audio_to_text_transcriber.py — Audio/Video → Text transcriber with
sentence-level timestamps, drag & drop, and a small dark-themed GUI.

Open-source tools used:
  • faster-whisper  https://github.com/SYSTRAN/faster-whisper   (MIT)
      A fast re-implementation of OpenAI's Whisper speech model using
      CTranslate2. Runs fully offline on CPU (or GPU if CUDA is
      available) and decodes audio internally via PyAV — there is NO
      need to separately install FFmpeg as a system tool.
  • tkinter         built into Python stdlib                    (PSF)
  • tkinterdnd2     https://github.com/pmgagne/tkinterdnd2        (MIT)
      Enables drag & drop. Optional — the app still works without it,
      you'd just use the "Add File(s)" button instead.

How sentences are built:
  faster-whisper gives word-level timestamps. This script walks the
  words in order and closes a "sentence" whenever a word ends in
  . ! or ? — skipping common abbreviations (Mr., Dr., etc.) and single
  letter initials (e.g. "J.") so it isn't fooled by every period.

Dependency self-healing (Windows, macOS, Linux):
  • tkinter is verified; an OS-appropriate fix is suggested if missing.
  • pip itself is upgraded first, since an old pip is a common cause of
    install failures.
  • faster-whisper and tkinterdnd2 are installed via pip automatically,
    with retries + backoff. An internet check runs first so failures
    give a clear "you're offline" message instead of a cryptic pip error.
  • If a pip install still fails (most often because a native dependency
    couldn't load), the script attempts a one-time platform repair:
      - Windows: downloads & silently installs the Microsoft Visual C++
        Redistributable (a very common missing piece for compiled
        Python wheels like ctranslate2), then retries the install.
      - macOS: triggers the Xcode Command Line Tools installer (needed
        if a package has no prebuilt wheel and must compile from source),
        then retries.
      - Linux: installs build-essential / Development Tools / base-devel
        via apt-get/dnf/pacman/zypper, then retries.
  • If everything above still fails (e.g. genuinely offline), the app
    launches anyway with a warning banner and an "Install Now" button
    that retries the whole process on demand — it's never a dead end.
  • The first time you transcribe with a given model size, its weights
    (tens of MB to ~3GB depending on size) download from Hugging Face
    and are cached locally — that needs internet once, then it's offline
    after that.

Run:  python audio_to_text_transcriber.py
"""

import importlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from pathlib import Path


# ── Dependency bootstrap (runs BEFORE tkinter / faster_whisper are imported) ──

REQUIRED_PIP_PACKAGES: list[tuple[str, str]] = [
    ("faster_whisper", "faster-whisper"),
]

DND_AVAILABLE = False        # populated by _bootstrap_dependencies()
FASTER_WHISPER_OK = False    # populated by _bootstrap_dependencies()


def has_internet(timeout: float = 5) -> bool:
    try:
        urllib.request.urlopen("https://pypi.org", timeout=timeout)
        return True
    except Exception:
        return False


def _upgrade_pip() -> None:
    try:
        print("[setup] Making sure pip itself is up to date...")
        # Use shell=True on Windows to avoid path issues
        if platform.system() == "Windows":
            subprocess.run(
                f'"{sys.executable}" -m pip install --disable-pip-version-check --upgrade pip',
                shell=True, timeout=120, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
        else:
            subprocess.run(
                [sys.executable, "-m", "pip", "install", "--disable-pip-version-check", "--upgrade", "pip"],
                timeout=120, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
        print("[setup] ✓ pip upgraded successfully.")
    except Exception as e:
        print(f"[setup] Couldn't upgrade pip — continuing anyway ({e})")


def _pip_install_with_retry(pip_name: str, attempts: int = 3) -> None:
    """Install a pip package with verbose output to show download/install progress."""
    last_err = None
    for i in range(1, attempts + 1):
        try:
            print(f"[setup] Installing '{pip_name}' (attempt {i}/{attempts})...")
            print(f"[setup] Downloading and installing - this may take several minutes...")
            
            # Use -v for verbose output to see download/install progress
            # Use shell=True on Windows to avoid path issues
            if platform.system() == "Windows":
                subprocess.check_call(
                    f'"{sys.executable}" -m pip install --disable-pip-version-check -v "{pip_name}"',
                    shell=True, timeout=600,
                )
            else:
                subprocess.check_call(
                    [sys.executable, "-m", "pip", "install", 
                     "--disable-pip-version-check", "-v", pip_name],
                    timeout=600,
                )
            print(f"[setup] ✓ '{pip_name}' installed successfully.")
            return
        except Exception as e:
            last_err = e
            if i < attempts:
                wait = 3 * i
                print(f"[setup] ✗ Install attempt {i}/{attempts} for '{pip_name}' failed "
                      f"({e}) — retrying in {wait}s...")
                time.sleep(wait)
    raise last_err


def _attempt_platform_prereqs_fix() -> None:
    """Last-resort repair of native build/runtime prerequisites, used only
    when a plain pip install + import has already failed once."""
    system = platform.system()
    try:
        if system == "Windows":
            print("[setup] Attempting to repair native dependencies on Windows "
                  "(Microsoft Visual C++ Redistributable — a common missing "
                  "piece for compiled Python wheels)...")
            tmp = Path(tempfile.gettempdir()) / "vc_redist.x64.exe"
            urllib.request.urlretrieve("https://aka.ms/vs/17/release/vc_redist.x64.exe", tmp)
            subprocess.run([str(tmp), "/install", "/quiet", "/norestart"], timeout=300)
            print("[setup] ✓ Visual C++ Redistributable installation attempted.")
        elif system == "Darwin":
            print("[setup] Attempting to install Xcode Command Line Tools "
                  "(needed if a package has to compile from source)...")
            subprocess.run(["xcode-select", "--install"], timeout=30)
        elif system == "Linux":
            print("[setup] Attempting to install Linux build tools "
                  "(needed if a package has to compile from source)...")
            if shutil.which("apt-get"):
                subprocess.run(["sudo", "apt-get", "update"], timeout=300)
                subprocess.run(["sudo", "apt-get", "install", "-y", "build-essential", "python3-dev"], timeout=300)
            elif shutil.which("dnf"):
                subprocess.run(["sudo", "dnf", "groupinstall", "-y", "Development Tools"], timeout=300)
            elif shutil.which("yum"):
                subprocess.run(["sudo", "yum", "groupinstall", "-y", "Development Tools"], timeout=300)
            elif shutil.which("pacman"):
                subprocess.run(["sudo", "pacman", "-S", "--noconfirm", "base-devel"], timeout=300)
            elif shutil.which("zypper"):
                subprocess.run(["sudo", "zypper", "install", "-y", "-t", "pattern", "devel_basis"], timeout=300)
    except Exception as e:
        print(f"[setup] Native prerequisite repair failed or was skipped: {e}")


def ensure_python_package(import_name: str, pip_name: str | None = None,
                           allow_native_fix: bool = True) -> bool:
    """Import a package, installing it via pip (with retries) if missing.
    If that still fails, attempt a one-time platform prerequisite repair
    and try once more."""
    pip_name = pip_name or import_name
    try:
        importlib.import_module(import_name)
        print(f"[setup] ✓ '{import_name}' is already installed.")
        return True
    except ImportError:
        pass

    if not has_internet():
        print(f"[setup] ✗ No internet connection detected — can't install '{import_name}' "
              f"automatically. Connect to the internet and retry.")
        return False

    print(f"[setup] '{import_name}' not found — installing via pip "
          f"(downloads can be 50–400MB the first time, please wait)...")
    try:
        _pip_install_with_retry(pip_name)
        importlib.import_module(import_name)
        print(f"[setup] ✓ '{import_name}' installed and imported successfully.")
        return True
    except Exception as e:
        print(f"[setup] ✗ Install of '{import_name}' failed: {e}")
        if not allow_native_fix:
            return False
        _attempt_platform_prereqs_fix()
        try:
            _pip_install_with_retry(pip_name)
            importlib.import_module(import_name)
            print(f"[setup] ✓ '{import_name}' installed successfully after repairing prerequisites.")
            return True
        except Exception as e2:
            print(f"[setup] ✗ Still failed after prerequisite repair: {e2}")
            return False


def ensure_tkinter() -> bool:
    """Make sure tkinter is importable, attempting a system install if not."""
    try:
        import tkinter  # noqa: F401
        print("[setup] ✓ tkinter is available.")
        return True
    except ImportError:
        system = platform.system()
        print("[setup] tkinter not found — attempting to install the system package...")
        try:
            if system == "Linux":
                if shutil.which("apt-get"):
                    subprocess.check_call(["sudo", "apt-get", "update"])
                    subprocess.check_call(["sudo", "apt-get", "install", "-y", "python3-tk"])
                elif shutil.which("dnf"):
                    subprocess.check_call(["sudo", "dnf", "install", "-y", "python3-tkinter"])
                elif shutil.which("yum"):
                    subprocess.check_call(["sudo", "yum", "install", "-y", "tkinter"])
                elif shutil.which("pacman"):
                    subprocess.check_call(["sudo", "pacman", "-S", "--noconfirm", "tk"])
                elif shutil.which("zypper"):
                    subprocess.check_call(["sudo", "zypper", "install", "-y", "python3-tk"])
                else:
                    print("[setup] No known Linux package manager found for tkinter.")
            elif system == "Darwin":
                if shutil.which("brew"):
                    subprocess.check_call(["brew", "install", "python-tk"])
                else:
                    print("[setup] Homebrew not found. Install from https://brew.sh , "
                          "then run: brew install python-tk")
            elif system == "Windows":
                print("[setup] tkinter ships with the official python.org installer. "
                      "Please reinstall Python from https://python.org and make sure "
                      "the 'tcl/tk and IDLE' option is checked.")
        except Exception as e:
            print(f"[setup] Automatic tkinter install failed: {e}")
        try:
            import tkinter  # noqa: F401
            print("[setup] ✓ tkinter installed successfully.")
            return True
        except ImportError:
            print("[setup] ✗ tkinter could not be installed.")
            return False


def _try_import_whisper_model() -> bool:
    """(Re)import faster_whisper.WhisperModel into the module globals."""
    global WhisperModel
    try:
        if "faster_whisper" in sys.modules:
            importlib.reload(sys.modules["faster_whisper"])
        module = importlib.import_module("faster_whisper")
        WhisperModel = module.WhisperModel
        print("[setup] ✓ faster_whisper.WhisperModel imported successfully.")
        return True
    except Exception as e:
        print(f"[setup] ✗ Still can't import faster_whisper: {e}")
        return False


def _bootstrap_dependencies() -> None:
    global DND_AVAILABLE, FASTER_WHISPER_OK
    print("🔍 Checking dependencies (Windows / macOS / Linux)...")

    if not ensure_tkinter():
        sys.exit(
            "❌ tkinter is required but could not be installed automatically.\n"
            "Please install it manually (e.g. 'sudo apt-get install python3-tk' on "
            "Debian/Ubuntu, or reinstall Python with tcl/tk on Windows/macOS) and re-run."
        )

    _upgrade_pip()

    for import_name, pip_name in REQUIRED_PIP_PACKAGES:
        ok = ensure_python_package(import_name, pip_name)
        if import_name == "faster_whisper":
            FASTER_WHISPER_OK = ok
        if not ok:
            print(f"⚠️  '{import_name}' could not be installed automatically. "
                  "The app will still launch — use the 'Install Now' banner to retry.")

    DND_AVAILABLE = ensure_python_package("tkinterdnd2", "tkinterdnd2", allow_native_fix=False)
    if not DND_AVAILABLE:
        print("⚠️  tkinterdnd2 could not be installed — drag & drop disabled, "
              "'Add File(s)' still works fine.")

    if FASTER_WHISPER_OK and DND_AVAILABLE:
        print("✓ All dependencies are ready.")


_bootstrap_dependencies()

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

if DND_AVAILABLE:
    try:
        from tkinterdnd2 import DND_FILES, TkinterDnD
        _BaseTk = TkinterDnD.Tk
    except Exception as e:
        print(f"[setup] tkinterdnd2 failed to import ({e}); drag & drop disabled.")
        DND_AVAILABLE = False
        _BaseTk = tk.Tk
else:
    _BaseTk = tk.Tk

WhisperModel = None
if FASTER_WHISPER_OK:
    _try_import_whisper_model()


# ── Sentence building from word-level timestamps ──────────────────────────────

_ABBREVIATIONS = {
    "mr", "mrs", "ms", "dr", "prof", "sr", "jr", "vs", "etc",
    "st", "mt", "gen", "rev", "capt", "col", "maj", "sgt", "no",
}


def is_sentence_end(word_text: str) -> bool:
    w = word_text.strip()
    if not w or w[-1] not in ".!?":
        return False
    core = w.rstrip(".!?").lower()
    if core in _ABBREVIATIONS:
        return False
    if len(core) == 1 and core.isalpha():
        return False
    return True


def finalize_sentence(words: list) -> dict:
    text = "".join(w.word for w in words)
    text = re.sub(r"\s+", " ", text).strip()
    return {"start": words[0].start, "end": words[-1].end, "text": text}


def format_timestamp(seconds: float, comma: bool = False) -> str:
    if seconds is None or seconds < 0:
        seconds = 0
    total_ms = int(round(seconds * 1000))
    h, total_ms = divmod(total_ms, 3_600_000)
    m, total_ms = divmod(total_ms, 60_000)
    s, ms = divmod(total_ms, 1000)
    sep = "," if comma else "."
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"


def format_size(b: int) -> str:
    if b < 1024 * 1024:
        return f"{b/1024:.1f} KB"
    return f"{b/(1024*1024):.1f} MB"


# ── Reference data for the option dropdowns ───────────────────────────────────

MODEL_SIZES = ["tiny", "base", "small", "medium", "large-v3"]

LANGUAGE_CODES = {
    "Auto-detect": None,
    "English": "en", "Spanish": "es", "French": "fr", "German": "de",
    "Italian": "it", "Portuguese": "pt", "Dutch": "nl", "Russian": "ru",
    "Chinese": "zh", "Japanese": "ja", "Korean": "ko", "Arabic": "ar",
    "Hindi": "hi",
}

DEVICE_MAP = {"Auto": "auto", "CPU": "cpu", "GPU (CUDA)": "cuda"}


# ── Main App ──────────────────────────────────────────────────────────────────

class TranscriberApp(_BaseTk):
    BG        = "#1E1E2E"
    PANEL     = "#2A2A3E"
    ACCENT    = "#7C6AF7"
    ACCENT2   = "#5A9CF5"
    TEXT      = "#E0E0F0"
    MUTED     = "#888AAA"
    SUCCESS   = "#50FA7B"
    ERROR     = "#FF5555"
    WARN      = "#FFB86C"
    BORDER    = "#3A3A5A"
    BTN_FG    = "#FFFFFF"
    ENTRY_BG  = "#252538"

    INPUT_EXTS = (".mp3", ".wav", ".m4a", ".flac", ".ogg", ".aac", ".wma",
                  ".opus", ".aiff", ".mp4", ".mov", ".mkv", ".webm")

    def __init__(self):
        super().__init__()
        self.title("Audio → Text Transcriber")
        self.geometry("760x800")
        self.resizable(False, False)
        self.configure(bg=self.BG)

        self.input_files: list[Path] = []
        self.output_dir: Path | None = None
        self.transcribing = False
        self.cancel_flag = threading.Event()
        self._model = None
        self._model_cache_key = None

        self._build_ui()
        self._setup_drag_and_drop()

    # ── UI construction ───────────────────────────────────────────────────────

    def _build_ui(self):
        self._build_header()
        self._build_dependency_banner()
        self._build_import_section()
        self._build_output_section()
        self._build_options_section()
        self._build_progress_section()
        self._build_action_buttons()
        self._build_transcript_section()
        self._build_log_section()

    def _label(self, parent, text, size=11, color=None, bold=False, **kw):
        font = ("Segoe UI", size, "bold" if bold else "normal")
        return tk.Label(parent, text=text, bg=parent["bg"],
                        fg=color or self.TEXT, font=font, **kw)

    def _frame(self, parent, **kw):
        return tk.Frame(parent, bg=self.PANEL,
                        highlightbackground=self.BORDER,
                        highlightthickness=1, **kw)

    def _build_header(self):
        hdr = tk.Frame(self, bg=self.PANEL, height=60)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text="🎙️  Audio → Text Transcriber",
                 bg=self.PANEL, fg=self.ACCENT,
                 font=("Segoe UI", 16, "bold")).pack(side="left", padx=20, pady=14)
        tk.Label(hdr, text="faster-whisper · Tkinter · auto dependency check",
                 bg=self.PANEL, fg=self.MUTED,
                 font=("Segoe UI", 9)).pack(side="right", padx=20, pady=14)

    def _build_dependency_banner(self):
        self.dep_banner = tk.Frame(self, bg=self.WARN)
        msg = "⚠️  faster-whisper isn't installed yet — transcription won't work until it is."
        tk.Label(self.dep_banner, text=msg, bg=self.WARN, fg="#1E1E2E",
                 font=("Segoe UI", 9, "bold")).pack(side="left", padx=12, pady=6)
        self._btn(self.dep_banner, "Install Now", self._retry_dependency_install,
                  "#1E1E2E", width=12).pack(side="right", padx=12, pady=4)
        if WhisperModel is None:
            self.dep_banner.pack(fill="x")

    def _build_import_section(self):
        outer = tk.Frame(self, bg=self.BG, padx=16, pady=10)
        outer.pack(fill="x")
        self._label(outer, "📂  Import", 10, self.MUTED, bold=True).pack(anchor="w")

        frm = self._frame(outer)
        frm.pack(fill="x", pady=(4, 0))
        inner = tk.Frame(frm, bg=self.PANEL)
        inner.pack(fill="x", padx=12, pady=10)

        self.import_var = tk.StringVar(value="No files selected")
        tk.Label(inner, textvariable=self.import_var, bg=self.PANEL,
                 fg=self.TEXT, font=("Segoe UI", 10),
                 anchor="w", width=52).pack(side="left")

        btn_frame = tk.Frame(inner, bg=self.PANEL)
        btn_frame.pack(side="right")
        self._btn(btn_frame, "Add File(s)", self._browse_files,
                  self.ACCENT).pack(side="left", padx=(0, 6))
        self._btn(btn_frame, "Clear", self._clear_files,
                  self.BORDER).pack(side="left")

        hint = ("📥  Drag & drop audio or video files (or whole folders) anywhere in this window"
                if DND_AVAILABLE else
                "Drag & drop unavailable on this install — use 'Add File(s)' instead")
        tk.Label(outer, text=hint, bg=self.BG,
                 fg=self.MUTED if DND_AVAILABLE else self.WARN,
                 font=("Segoe UI", 9, "italic")).pack(anchor="w", pady=(4, 0))

        list_frm = self._frame(outer)
        list_frm.pack(fill="x", pady=(6, 0))
        self.file_listbox = tk.Listbox(
            list_frm, bg=self.ENTRY_BG, fg=self.TEXT,
            font=("Segoe UI", 9), selectbackground=self.ACCENT,
            relief="flat", bd=0, height=3, activestyle="none"
        )
        self.file_listbox.pack(fill="x", padx=2, pady=2)

    def _build_output_section(self):
        outer = tk.Frame(self, bg=self.BG, padx=16, pady=4)
        outer.pack(fill="x")
        self._label(outer, "💾  Output Folder (.txt / .srt / .json saved here)", 10, self.MUTED, bold=True).pack(anchor="w")

        frm = self._frame(outer)
        frm.pack(fill="x", pady=(4, 0))
        inner = tk.Frame(frm, bg=self.PANEL)
        inner.pack(fill="x", padx=12, pady=10)

        self.output_var = tk.StringVar(value="Same folder as input file(s)")
        tk.Label(inner, textvariable=self.output_var, bg=self.PANEL,
                 fg=self.TEXT, font=("Segoe UI", 10),
                 anchor="w", width=52).pack(side="left")

        btn_f = tk.Frame(inner, bg=self.PANEL)
        btn_f.pack(side="right")
        self._btn(btn_f, "Choose Folder", self._browse_output,
                  self.ACCENT2).pack(side="left", padx=(0, 6))
        self._btn(btn_f, "Reset", self._reset_output,
                  self.BORDER).pack(side="left")

    def _build_options_section(self):
        outer = tk.Frame(self, bg=self.BG, padx=16, pady=8)
        outer.pack(fill="x")
        self._label(outer, "⚙️  Model & Language", 10, self.MUTED, bold=True).pack(anchor="w")

        frm = self._frame(outer)
        frm.pack(fill="x", pady=(4, 0))
        grid = tk.Frame(frm, bg=self.PANEL)
        grid.pack(fill="x", padx=12, pady=10)

        def combo(parent, values, default, width=16):
            var = tk.StringVar(value=default)
            cb = ttk.Combobox(parent, textvariable=var, values=values,
                              state="readonly", width=width, font=("Segoe UI", 10))
            return cb, var

        self._label(grid, "Model Size", 9, self.MUTED).grid(row=0, column=0, sticky="w", padx=(0,8), pady=3)
        self.model_box, self.model_var = combo(grid, MODEL_SIZES, "base")
        self.model_box.grid(row=0, column=1, sticky="w", padx=(0,20))

        self._label(grid, "Language", 9, self.MUTED).grid(row=0, column=2, sticky="w", padx=(0,8))
        self.lang_box, self.lang_var = combo(grid, list(LANGUAGE_CODES.keys()), "Auto-detect")
        self.lang_box.grid(row=0, column=3, sticky="w")

        self._label(grid, "Device", 9, self.MUTED).grid(row=1, column=0, sticky="w", padx=(0,8), pady=(8,0))
        self.device_box, self.device_var = combo(grid, list(DEVICE_MAP.keys()), "Auto")
        self.device_box.grid(row=1, column=1, sticky="w", pady=(8,0))

        self._label(grid, "tiny/base = fastest · large-v3 = most accurate", 8, self.MUTED)\
            .grid(row=1, column=2, columnspan=2, sticky="w", pady=(8,0))

    def _build_progress_section(self):
        outer = tk.Frame(self, bg=self.BG, padx=16, pady=4)
        outer.pack(fill="x")
        self._label(outer, "📊  Progress", 10, self.MUTED, bold=True).pack(anchor="w")

        frm = self._frame(outer)
        frm.pack(fill="x", pady=(4, 0))
        inner = tk.Frame(frm, bg=self.PANEL)
        inner.pack(fill="x", padx=12, pady=10)

        self.prog_var = tk.DoubleVar(value=0)
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Custom.Horizontal.TProgressbar",
                        troughcolor=self.ENTRY_BG, background=self.ACCENT, thickness=14)
        pb = ttk.Progressbar(inner, variable=self.prog_var, maximum=100,
                             length=600, style="Custom.Horizontal.TProgressbar")
        pb.pack(fill="x")

        stat_row = tk.Frame(inner, bg=self.PANEL)
        stat_row.pack(fill="x", pady=(6, 0))
        self.status_var = tk.StringVar(value="Ready")
        tk.Label(stat_row, textvariable=self.status_var, bg=self.PANEL,
                 fg=self.MUTED, font=("Segoe UI", 9), anchor="w").pack(side="left")
        self.pct_var = tk.StringVar(value="0%")
        tk.Label(stat_row, textvariable=self.pct_var, bg=self.PANEL,
                 fg=self.ACCENT, font=("Segoe UI", 9, "bold")).pack(side="right")

    def _build_action_buttons(self):
        outer = tk.Frame(self, bg=self.BG, padx=16, pady=8)
        outer.pack(fill="x")
        self.transcribe_btn = self._btn(outer, "▶  Transcribe", self._start_transcribe, self.ACCENT, width=18, size=12)
        self.transcribe_btn.pack(side="left", padx=(0, 10))
        self.cancel_btn = self._btn(outer, "✖  Cancel", self._cancel, self.ERROR, width=12, size=12)
        self.cancel_btn.pack(side="left")
        self.cancel_btn.config(state="disabled")
        self._btn(outer, "Copy Transcript", self._copy_transcript, self.BORDER, width=14).pack(side="right", padx=(6,0))
        self._btn(outer, "Open Output", self._open_output_folder, self.BORDER, width=14).pack(side="right")

    def _build_transcript_section(self):
        outer = tk.Frame(self, bg=self.BG, padx=16, pady=4)
        outer.pack(fill="both", expand=True)
        self._label(outer, "📝  Transcript Preview", 10, self.MUTED, bold=True).pack(anchor="w")
        frm = self._frame(outer)
        frm.pack(fill="both", expand=True, pady=(4, 8))
        self.transcript_text = tk.Text(
            frm, bg=self.ENTRY_BG, fg=self.TEXT, font=("Segoe UI", 9),
            relief="flat", bd=0, state="disabled", height=10, wrap="word"
        )
        self.transcript_text.pack(fill="both", expand=True, padx=2, pady=2)
        sb = tk.Scrollbar(frm, command=self.transcript_text.yview, bg=self.PANEL)
        self.transcript_text.configure(yscrollcommand=sb.set)

    def _build_log_section(self):
        outer = tk.Frame(self, bg=self.BG, padx=16, pady=4)
        outer.pack(fill="x")
        self._label(outer, "📋  Log", 10, self.MUTED, bold=True).pack(anchor="w")
        frm = self._frame(outer)
        frm.pack(fill="x", pady=(4, 10))
        self.log_text = tk.Text(
            frm, bg=self.ENTRY_BG, fg=self.MUTED, font=("Courier New", 8),
            relief="flat", bd=0, state="disabled", height=5, wrap="word"
        )
        self.log_text.pack(fill="both", expand=True, padx=2, pady=2)
        sb = tk.Scrollbar(frm, command=self.log_text.yview, bg=self.PANEL)
        self.log_text.configure(yscrollcommand=sb.set)

    def _btn(self, parent, text, cmd, color, width=10, size=10):
        return tk.Button(
            parent, text=text, command=cmd, bg=color, fg=self.BTN_FG,
            font=("Segoe UI", size, "bold"), relief="flat", bd=0, padx=12, pady=7,
            activebackground=color, activeforeground=self.BTN_FG,
            cursor="hand2", width=width
        )

    # ── Dependency retry ──────────────────────────────────────────────────────

    def _retry_dependency_install(self):
        self._log("Retrying faster-whisper installation…")
        self._log("Check the console/terminal for detailed download progress...")
        threading.Thread(target=self._retry_dependency_install_worker, daemon=True).start()

    def _retry_dependency_install_worker(self):
        ok = ensure_python_package("faster_whisper", "faster-whisper")
        if ok:
            ok = _try_import_whisper_model()
        self.after(0, self._on_dependency_retry_done, ok)

    def _on_dependency_retry_done(self, ok: bool):
        if ok:
            self._log("✓ faster-whisper is ready.", color="green")
            self.dep_banner.pack_forget()
            messagebox.showinfo("Ready", "faster-whisper installed successfully — you can transcribe now!")
        else:
            self._log("✗ Still couldn't install faster-whisper.", color="red")
            messagebox.showwarning(
                "Installation failed",
                "Please check your internet connection, or run manually:\n\n"
                "pip install faster-whisper\n\n"
                "Check the terminal/console for detailed error messages."
            )

    # ── Drag & drop ───────────────────────────────────────────────────────────

    def _setup_drag_and_drop(self):
        if not DND_AVAILABLE:
            return
        self.drop_target_register(DND_FILES)
        self.dnd_bind("<<DropEnter>>", self._on_drag_enter)
        self.dnd_bind("<<DropLeave>>", self._on_drag_leave)
        self.dnd_bind("<<Drop>>", self._on_drop)

    def _on_drag_enter(self, event):
        self.file_listbox.config(bg=self.ACCENT2)
        return event.action

    def _on_drag_leave(self, event):
        self.file_listbox.config(bg=self.ENTRY_BG)
        return event.action

    def _on_drop(self, event):
        self.file_listbox.config(bg=self.ENTRY_BG)
        raw_paths = self.tk.splitlist(event.data)
        self._add_files([Path(p) for p in raw_paths])
        return event.action

    # ── File handling ─────────────────────────────────────────────────────────

    def _browse_files(self):
        files = filedialog.askopenfilenames(
            title="Select audio or video file(s)",
            filetypes=[
                ("Audio/Video files", "*.mp3 *.wav *.m4a *.flac *.ogg *.aac *.wma "
                                       "*.opus *.aiff *.mp4 *.mov *.mkv *.webm"),
                ("Audio files", "*.mp3 *.wav *.m4a *.flac *.ogg *.aac *.wma *.opus *.aiff"),
                ("Video files", "*.mp4 *.mov *.mkv *.webm"),
                ("All files", "*.*"),
            ]
        )
        if files:
            self._add_files([Path(f) for f in files])

    def _expand_dropped_paths(self, paths: list[Path]) -> list[Path]:
        expanded: list[Path] = []
        for p in paths:
            if p.is_dir():
                for ext in self.INPUT_EXTS:
                    expanded.extend(sorted(p.rglob(f"*{ext}")))
            elif p.is_file():
                expanded.append(p)
        return expanded

    def _add_files(self, paths: list[Path]):
        paths = self._expand_dropped_paths(paths)
        existing = {p.resolve() for p in self.input_files}
        added = skipped = duplicates = 0
        for p in paths:
            if p.suffix.lower() not in self.INPUT_EXTS:
                skipped += 1
                continue
            resolved = p.resolve()
            if resolved in existing:
                duplicates += 1
                continue
            self.input_files.append(p)
            existing.add(resolved)
            added += 1

        self._refresh_file_list_ui()

        parts = []
        if added:
            parts.append(f"Added {added} file(s)")
        if duplicates:
            parts.append(f"skipped {duplicates} already in the list")
        if skipped:
            parts.append(f"skipped {skipped} unsupported file(s)")
        if parts:
            self._log(", ".join(parts) + ".")
        elif not added:
            messagebox.showwarning("No supported files",
                                    "Only common audio/video formats are supported.")

    def _refresh_file_list_ui(self):
        self.import_var.set(
            f"{len(self.input_files)} file(s) selected" if self.input_files else "No files selected"
        )
        self.file_listbox.delete(0, "end")
        for f in self.input_files:
            try:
                size = format_size(f.stat().st_size)
            except OSError:
                size = "?"
            self.file_listbox.insert("end", f"  {f.name}  ({size})")

    def _clear_files(self):
        self.input_files = []
        self._refresh_file_list_ui()
        self.prog_var.set(0)
        self.status_var.set("Ready")
        self.pct_var.set("0%")

    def _browse_output(self):
        d = filedialog.askdirectory(title="Select output folder")
        if d:
            self.output_dir = Path(d)
            self.output_var.set(str(self.output_dir))
            self._log(f"Output folder: {self.output_dir}")

    def _reset_output(self):
        self.output_dir = None
        self.output_var.set("Same folder as input file(s)")

    # ── Transcription logic ──────────────────────────────────────────────────

    def _get_model(self):
        if WhisperModel is None:
            raise RuntimeError("faster-whisper isn't installed. Click 'Install Now' above, "
                                "or run: pip install faster-whisper")
        model_size = self.model_var.get()
        device = DEVICE_MAP[self.device_var.get()]
        key = (model_size, device)
        if self._model is None or self._model_cache_key != key:
            self._log(f"Loading '{model_size}' model on {device}… "
                      f"(first use downloads the weights — may take a while)")
            self._model = WhisperModel(model_size, device=device, compute_type="default")
            self._model_cache_key = key
            self._log("✓ Model ready.", color="green")
        return self._model

    def _start_transcribe(self):
        if WhisperModel is None:
            messagebox.showwarning("Not ready", "faster-whisper isn't installed yet — "
                                                 "click 'Install Now' in the banner above.")
            return
        if not self.input_files:
            messagebox.showwarning("No input", "Please add at least one audio or video file.")
            return
        if self.transcribing:
            return
        self.transcribing = True
        self.cancel_flag.clear()
        self.transcribe_btn.config(state="disabled")
        self.cancel_btn.config(state="normal")
        threading.Thread(target=self._transcribe_all, daemon=True).start()

    def _transcribe_all(self):
        total = len(self.input_files)
        for idx, src in enumerate(self.input_files, 1):
            if self.cancel_flag.is_set():
                break
            self._set_status(f"[{idx}/{total}] {src.name}")
            self._log(f"\n── File {idx}/{total}: {src.name} ──")
            self._clear_transcript_preview()
            self.after(0, self._set_progress, 0)
            result = self._transcribe_one(src)
            if result is not None:
                sentences, info = result
                self._save_outputs(src, sentences, info)
        self.after(0, self._finish)

    def _transcribe_one(self, src: Path):
        try:
            model = self._get_model()
        except Exception as e:
            self._log(f"✗ Couldn't load model: {e}", color="red")
            return None

        self._log(f"Transcribing {src.name}…")
        lang = LANGUAGE_CODES.get(self.lang_var.get())
        try:
            segments, info = model.transcribe(
                str(src), language=lang, word_timestamps=True, vad_filter=True
            )
        except Exception as e:
            self._log(f"✗ Transcription failed to start: {e}", color="red")
            return None

        duration = getattr(info, "duration", 0) or 0
        word_buffer = []
        sentences = []
        try:
            for segment in segments:
                if self.cancel_flag.is_set():
                    self._log("✖ Cancelled.", color="red")
                    return None
                for w in (segment.words or []):
                    word_buffer.append(w)
                    if is_sentence_end(w.word):
                        sentence = finalize_sentence(word_buffer)
                        sentences.append(sentence)
                        self._append_transcript_line(sentence)
                        word_buffer = []
                if duration > 0:
                    self.after(0, self._set_progress, min(segment.end / duration * 100, 100))
        except Exception as e:
            self._log(f"✗ Error while transcribing: {e}", color="red")
            return None

        if word_buffer:
            sentence = finalize_sentence(word_buffer)
            sentences.append(sentence)
            self._append_transcript_line(sentence)

        self.after(0, self._set_progress, 100)
        lang_detected = getattr(info, "language", lang or "?")
        prob = getattr(info, "language_probability", None)
        prob_txt = f" ({prob:.0%} confidence)" if prob is not None else ""
        self._log(f"Detected language: {lang_detected}{prob_txt}")
        return sentences, info

    def _save_outputs(self, src: Path, sentences: list, info):
        if not sentences:
            self._log("⚠️  No speech detected — nothing to save.", color="orange")
            return
        out_dir = self.output_dir or src.parent
        out_dir.mkdir(parents=True, exist_ok=True)
        base = out_dir / src.stem

        txt_path = base.with_suffix(".txt")
        txt_path.write_text(" ".join(s["text"] for s in sentences), encoding="utf-8")

        srt_path = base.with_suffix(".srt")
        with open(srt_path, "w", encoding="utf-8") as f:
            for i, s in enumerate(sentences, 1):
                f.write(f"{i}\n{format_timestamp(s['start'], comma=True)} --> "
                        f"{format_timestamp(s['end'], comma=True)}\n{s['text']}\n\n")

        json_path = base.with_suffix(".json")
        payload = {
            "audio_file": src.name,
            "language": getattr(info, "language", None),
            "duration_seconds": getattr(info, "duration", None),
            "sentences": sentences,
        }
        json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

        self._log(f"✓ Saved {txt_path.name}, {srt_path.name}, {json_path.name}", color="green")

    def _cancel(self):
        self.cancel_flag.set()
        self.cancel_btn.config(state="disabled")
        self._log("Cancelling…", color="orange")

    def _finish(self):
        self.transcribing = False
        self.transcribe_btn.config(state="normal")
        self.cancel_btn.config(state="disabled")
        if not self.cancel_flag.is_set():
            self._set_status("All done! ✓")
            messagebox.showinfo("Done", f"Transcribed {len(self.input_files)} file(s) successfully!")
        else:
            self._set_status("Cancelled.")
            self._set_progress(0)

    # ── Utility ───────────────────────────────────────────────────────────────

    def _set_progress(self, pct: float):
        self.prog_var.set(pct)
        self.pct_var.set(f"{int(pct)}%")

    def _set_status(self, msg: str):
        self.status_var.set(msg)

    def _append_transcript_line(self, sentence: dict):
        line = (f"[{format_timestamp(sentence['start'])} → "
                f"{format_timestamp(sentence['end'])}]  {sentence['text']}\n")

        def _do():
            self.transcript_text.config(state="normal")
            self.transcript_text.insert("end", line)
            self.transcript_text.see("end")
            self.transcript_text.config(state="disabled")
        self.after(0, _do)

    def _clear_transcript_preview(self):
        def _do():
            self.transcript_text.config(state="normal")
            self.transcript_text.delete("1.0", "end")
            self.transcript_text.config(state="disabled")
        self.after(0, _do)

    def _copy_transcript(self):
        text = self.transcript_text.get("1.0", "end").strip()
        if not text:
            messagebox.showinfo("Nothing to copy", "Transcribe a file first.")
            return
        self.clipboard_clear()
        self.clipboard_append(text)
        self._log("Transcript copied to clipboard.")

    def _log(self, msg: str, color: str = ""):
        def _do():
            self.log_text.config(state="normal")
            ts = time.strftime("%H:%M:%S")
            self.log_text.insert("end", f"[{ts}] {msg}\n")
            self.log_text.see("end")
            self.log_text.config(state="disabled")
        self.after(0, _do)

    def _open_output_folder(self):
        d = self.output_dir or (self.input_files[0].parent if self.input_files else None)
        if not (d and d.exists()):
            messagebox.showinfo("Output folder", "No output folder set yet.")
            return
        if sys.platform == "win32":
            os.startfile(d)
        elif sys.platform == "darwin":
            subprocess.run(["open", str(d)])
        else:
            subprocess.run(["xdg-open", str(d)])


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = TranscriberApp()
    app.mainloop()
