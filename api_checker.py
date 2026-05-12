#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=== UNIVERSAL API KEY CHECKER 2026 ===
Cek validitas API key untuk:
  1. OpenAI       (GPT-5.3 Codex / GPT-5.2 / o3 / Sora 2 / TTS)
  2. Google Gemini (Gemini 2.5 Pro / Flash)
  3. ElevenLabs   (TTS / Voice Clone)
  4. Anthropic     (Claude Opus 4.6 / Sonnet 4.6 / Haiku 4.5)
  5. DeepSeek     (V3.2 128K / R1 Reasoner)
  6. OpenRouter   (300+ models aggregator)
  7. Groq         (GPT-OSS 120B / LLaMA 4 / Kimi K2 - Ultra Fast)
  8. Mistral AI   (Large 3 / Devstral 2 / Magistral / Codestral)
  9. Cek Semua    (Input satu per satu)

Zero dependency - hanya pakai library bawaan Python 3.
Kompatibel: Windows (CMD/PowerShell), macOS, Linux, Termux (Android).
"""

import urllib.request
import urllib.error
import json
import ssl
import sys
import os
import platform
import time
import shutil
from datetime import datetime

# ============================================================
# CROSS-PLATFORM SETUP
# ============================================================
_PLATFORM = platform.system().lower()
_IS_WINDOWS = _PLATFORM == "windows"
_IS_ANDROID = hasattr(sys, "getandroidapilevel") or os.path.exists(
    "/data/data/com.termux"
)
_IS_MACOS = _PLATFORM == "darwin"


def _setup_windows_ansi():
    if not _IS_WINDOWS:
        return True
    try:
        import ctypes

        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_ulong()
        kernel32.GetConsoleMode(handle, ctypes.byref(mode))
        kernel32.SetConsoleMode(handle, mode.value | 0x0004)
        return True
    except Exception:
        return False


def _setup_windows_utf8():
    if not _IS_WINDOWS:
        return
    try:
        import ctypes

        ctypes.windll.kernel32.SetConsoleOutputCP(65001)
        ctypes.windll.kernel32.SetConsoleCP(65001)
    except Exception:
        pass
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")


def _detect_color_support():
    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("FORCE_COLOR"):
        return True
    if os.environ.get("TERM") == "dumb":
        return False
    if not hasattr(sys.stdout, "isatty") or not sys.stdout.isatty():
        return False
    if _IS_WINDOWS:
        return _setup_windows_ansi()
    return True


_setup_windows_utf8()
_USE_COLOR = _detect_color_support()


def _detect_unicode_support():
    if os.environ.get("TERM_PROGRAM") in ("mintty", "iTerm.app", "vscode"):
        return True
    if _IS_ANDROID or _IS_MACOS:
        return True
    if _IS_WINDOWS:
        if os.environ.get("WT_SESSION") or os.environ.get("TERM_PROGRAM") == "vscode":
            return True
        try:
            if "utf" in (sys.stdout.encoding or "").lower():
                return True
        except Exception:
            pass
        return False
    try:
        if "utf" in (sys.stdout.encoding or "").lower():
            return True
    except Exception:
        pass
    lang = os.environ.get("LANG", "") + os.environ.get("LC_ALL", "")
    return "utf" in lang.lower()


_USE_UNICODE = _detect_unicode_support()


def _get_terminal_width():
    try:
        return shutil.get_terminal_size((80, 24)).columns
    except Exception:
        return 80


# ============================================================
# SSL FIX - works on ALL platforms
# ============================================================
def _get_ssl_context():
    try:
        import certifi

        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        pass

    cert_paths = []
    if _IS_MACOS:
        cert_paths = [
            "/usr/local/etc/openssl/cert.pem",
            "/usr/local/etc/openssl@3/cert.pem",
            "/opt/homebrew/etc/openssl@3/cert.pem",
            "/opt/homebrew/etc/openssl/cert.pem",
            "/etc/ssl/cert.pem",
        ]
    elif _IS_ANDROID:
        cert_paths = [
            "/data/data/com.termux/files/usr/etc/tls/cert.pem",
            "/data/data/com.termux/files/usr/etc/ssl/certs/ca-certificates.crt",
            "/etc/ssl/certs/ca-certificates.crt",
        ]
    elif _IS_WINDOWS:
        try:
            import _ssl

            p = getattr(_ssl, "get_default_verify_paths", None)
            if p:
                paths = p()
                if paths.cafile and os.path.exists(paths.cafile):
                    cert_paths.append(paths.cafile)
        except Exception:
            pass
    else:
        cert_paths = [
            "/etc/ssl/certs/ca-certificates.crt",
            "/etc/pki/tls/certs/ca-bundle.crt",
            "/etc/ssl/ca-bundle.pem",
            "/etc/pki/ca-trust/extracted/pem/tls-ca-bundle.pem",
            "/usr/local/share/certs/ca-root-nss.crt",
            "/etc/ssl/cert.pem",
        ]

    for cp in cert_paths:
        if os.path.exists(cp):
            try:
                return ssl.create_default_context(cafile=cp)
            except Exception:
                continue

    try:
        return ssl.create_default_context()
    except Exception:
        pass

    print("\n  [!] WARNING: SSL certificate tidak ditemukan.")
    print("      Menggunakan koneksi tanpa verifikasi SSL.")
    print("      Fix: pip3 install certifi\n")
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return ctx


SSL_CTX = _get_ssl_context()


# ============================================================
# WARNA TERMINAL
# ============================================================
class C:
    if _USE_COLOR:
        RESET = "\033[0m"
        BOLD = "\033[1m"
        RED = "\033[91m"
        GREEN = "\033[92m"
        YELLOW = "\033[93m"
        BLUE = "\033[94m"
        MAGENTA = "\033[95m"
        CYAN = "\033[96m"
        WHITE = "\033[97m"
        DIM = "\033[2m"
        BG_GREEN = "\033[42m"
        BG_RED = "\033[41m"
        BG_YELLOW = "\033[43m"
        BG_BLUE = "\033[44m"
    else:
        RESET = BOLD = RED = GREEN = YELLOW = BLUE = ""
        MAGENTA = CYAN = WHITE = DIM = ""
        BG_GREEN = BG_RED = BG_YELLOW = BG_BLUE = ""


def colored(text, color):
    if not _USE_COLOR:
        return str(text)
    return f"{color}{text}{C.RESET}"


def header(text):
    return colored(text, C.BOLD + C.CYAN)


def success(text):
    return colored(text, C.GREEN)


def error(text):
    return colored(text, C.RED)


def warn(text):
    return colored(text, C.YELLOW)


def info(text):
    return colored(text, C.BLUE)


def dim(text):
    return colored(text, C.DIM)


# ============================================================
# UNICODE/ASCII CHARS
# ============================================================
if _USE_UNICODE:
    CH_TL = "\u2554"
    CH_TR = "\u2557"
    CH_BL = "\u255a"
    CH_BR = "\u255d"
    CH_H = "\u2550"
    CH_V = "\u2551"
    CH_DIV = "\u2500"
    CH_BLK = "\u2588"
    CH_LBK = "\u2591"
    CH_ARR = "\u25b8"
    CH_CHECK = "\u2714"
    CH_CROSS = "\u2718"
    CH_WARN = "\u26a0"
    CH_DOT = "\u2022"
else:
    CH_TL = "+"
    CH_TR = "+"
    CH_BL = "+"
    CH_BR = "+"
    CH_H = "="
    CH_V = "|"
    CH_DIV = "-"
    CH_BLK = "#"
    CH_LBK = "."
    CH_ARR = ">"
    CH_CHECK = "v"
    CH_CROSS = "x"
    CH_WARN = "!"
    CH_DOT = "*"


# ============================================================
# HTTP HELPER (with rate-limit header capture)
# ============================================================
def api_request(url, headers=None, method="GET", data=None, timeout=15):
    req = urllib.request.Request(url, method=method)
    if headers:
        for k, v in headers.items():
            req.add_header(k, v)
    if data:
        req.data = json.dumps(data).encode("utf-8")
        if "Content-Type" not in (headers or {}):
            req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as resp:
            raw = resp.read().decode("utf-8")
            return {
                "status": resp.status,
                "data": json.loads(raw) if raw else {},
                "headers": dict(resp.headers),
                "ok": True,
            }
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        try:
            err_data = json.loads(raw)
        except Exception:
            err_data = {"raw": raw}
        return {
            "status": e.code,
            "data": err_data,
            "headers": dict(e.headers) if e.headers else {},
            "ok": False,
        }
    except urllib.error.URLError as e:
        return {
            "status": 0,
            "data": {"error": str(e.reason)},
            "ok": False,
            "headers": {},
        }
    except Exception as e:
        return {"status": 0, "data": {"error": str(e)}, "ok": False, "headers": {}}


# ============================================================
# DISPLAY HELPERS
# ============================================================
def safe_print(text=""):
    try:
        print(text)
    except UnicodeEncodeError:
        if hasattr(text, "encode"):
            print(
                text.encode(sys.stdout.encoding or "ascii", errors="replace").decode(
                    sys.stdout.encoding or "ascii", errors="replace"
                )
            )
        else:
            print(str(text))


def safe_input(prompt):
    try:
        return input(prompt)
    except UnicodeDecodeError:
        sys.stdout.write(prompt)
        sys.stdout.flush()
        return sys.stdin.readline().strip()
    except EOFError:
        return ""


def print_divider():
    safe_print(dim(CH_DIV * 60))


def print_status(label, status, detail=""):
    icons = {"VALID": CH_CHECK, "INVALID": CH_CROSS, "WARNING": CH_WARN}
    if status == "VALID":
        tag = colored(f" {CH_CHECK} VALID ", C.BOLD + C.WHITE + C.BG_GREEN)
    elif status == "INVALID":
        tag = colored(f" {CH_CROSS} INVALID ", C.BOLD + C.WHITE + C.BG_RED)
    elif status == "WARNING":
        tag = colored(f" {CH_WARN} WARNING ", C.BOLD + C.WHITE + C.BG_YELLOW)
    else:
        tag = colored(f" {status} ", C.BOLD)
    safe_print(f"  [{label}] Status: {tag}")
    if detail:
        safe_print(f"  {dim('Detail:')} {detail}")


def print_field(label, value, indent=2):
    safe_print(f"{' ' * indent}{colored(label + ':', C.BOLD)} {value}")


def mask_key(key):
    if not key:
        return ""
    if len(key) <= 12:
        return key[:4] + "*" * (len(key) - 4)
    return key[:8] + "*" * (len(key) - 12) + key[-4:]


def print_rate_limits(resp_headers):
    """Extract & display rate limit info from response headers."""
    rl_info = {}
    for k, v in resp_headers.items():
        kl = k.lower()
        if "ratelimit" in kl or "rate-limit" in kl or "x-ratelimit" in kl:
            clean = k.split("-")[-1].replace("_", " ").title()
            rl_info[clean] = v
    if rl_info:
        parts = [f"{k}: {v}" for k, v in rl_info.items()]
        print_field("Rate Limits", dim(" | ".join(parts)))


def make_progress_bar(used, total, width=30):
    """Create a visual progress bar."""
    if total <= 0:
        return ""
    pct = min((used / total) * 100, 100)
    filled = int(width * used / total)
    filled = min(filled, width)
    bc = C.GREEN if pct < 60 else C.YELLOW if pct < 85 else C.RED
    bar = colored(CH_BLK * filled, bc) + dim(CH_LBK * (width - filled))
    return f"[{bar}] {pct:.1f}%"


# ============================================================
# GECKO (CICAK) ASCII ANIMATION
# ============================================================
GECKO_FRAMES_R = [
    r"   \  /  ",
    r"   _\/_  ",
    r"  / o o\ ",
    r"  \ ~ /  ",
    r"  /|  |\ ",
    r" (_|  |_)",
    r"    ||   ",
    r"   _/\_  ",
]

GECKO_FRAMES_L = [
    r"  \  /   ",
    r"  _\/_   ",
    r" /o o \  ",
    r"  \ ~ /  ",
    r" /|  |\  ",
    r"(_|  |_) ",
    r"   ||    ",
    r"  _/\_   ",
]

BIG_TITLE = [
    r"     _    ____ ___    ____ _   _ _____ ____ _  _______ ____  ",
    r"    / \  |  _ \_ _|  / ___| | | | ____/ ___| |/ / ____|  _ \ ",
    r"   / _ \ | |_) | |  | |   | |_| |  _|| |   | ' /|  _| | |_) |",
    r"  / ___ \|  __/| |  | |___|  _  | |__| |___| . \| |___|  _ < ",
    r" /_/   \_\_|  |___|  \____|_| |_|_____\____|_|\_\_____|_| \_\\",
]


def play_intro_animation():
    """Play gecko + big title animation at startup."""
    if not hasattr(sys.stdout, "isatty") or not sys.stdout.isatty():
        return
    if os.environ.get("NO_ANIMATION") or os.environ.get("TERM") == "dumb":
        return

    tw = _get_terminal_width()
    gecko_w = 10
    title_w = max(len(line) for line in BIG_TITLE) if BIG_TITLE else 60

    # If terminal too narrow, skip animation
    if tw < 40:
        return

    try:
        # Hide cursor
        sys.stdout.write("\033[?25l")
        sys.stdout.flush()

        # Phase 1: Gecko walks in from left carrying the title
        total_frames = min(tw // 2, 30)
        for frame in range(total_frames):
            sys.stdout.write("\033[2J\033[H")  # clear screen + cursor home

            pos = frame * 2
            gecko = GECKO_FRAMES_R if frame % 4 < 2 else GECKO_FRAMES_L

            # Empty top space
            safe_print("")

            # Draw gecko at position
            for i, line in enumerate(gecko):
                padding = " " * min(pos, tw - gecko_w - 1)
                gc = C.GREEN if frame % 2 == 0 else C.CYAN
                safe_print(colored(padding + line, gc))

            sys.stdout.flush()
            time.sleep(0.04)

        # Phase 2: Show big title with color sweep
        sys.stdout.write("\033[2J\033[H")
        safe_print("")

        colors = [C.CYAN, C.BLUE, C.MAGENTA, C.CYAN, C.GREEN]
        for i, line in enumerate(BIG_TITLE):
            # Center the title
            pad = max(0, (tw - len(line)) // 2)
            c = colors[i % len(colors)]
            safe_print(colored(" " * pad + line, C.BOLD + c))
            sys.stdout.flush()
            time.sleep(0.08)

        safe_print("")

        # Subtitle with gecko
        sub = "Universal API Key Validator"
        pad = max(0, (tw - len(sub) - 14) // 2)
        gecko_mini = colored("~(o.o)~", C.GREEN + C.BOLD)
        safe_print(
            f"{' ' * pad}{gecko_mini}  {colored(sub, C.YELLOW + C.BOLD)}  {gecko_mini}"
        )
        safe_print("")

        # Version line
        ver = "v2.0 | 2026 Edition | 8 AI Providers"
        pad = max(0, (tw - len(ver)) // 2)
        safe_print(dim(" " * pad + ver))
        safe_print("")

        time.sleep(0.8)

        # Phase 3: Gecko walks off to the right
        for frame in range(15):
            # Move cursor to line 9 (after title)
            sys.stdout.write(f"\033[9;1H")
            pos = (tw // 2) + frame * 3
            if pos > tw:
                break
            gecko = GECKO_FRAMES_R if frame % 4 < 2 else GECKO_FRAMES_L
            # Just draw one line of gecko walking away
            padding = " " * min(pos, tw - gecko_w - 1)
            line = colored(padding + gecko[2], C.GREEN)  # just the face
            safe_print(f"\033[K{line}")
            sys.stdout.flush()
            time.sleep(0.03)

        # Clean up gecko line
        sys.stdout.write(f"\033[9;1H\033[K")
        sys.stdout.flush()

        # Show cursor again
        sys.stdout.write("\033[?25h")
        sys.stdout.flush()

        time.sleep(0.3)

    except Exception:
        # Restore cursor on any error
        sys.stdout.write("\033[?25h")
        sys.stdout.flush()


# ============================================================
# BANNER (static, shown after animation or on non-TTY)
# ============================================================
def print_banner():
    tw = _get_terminal_width()
    w = min(60, tw - 4)
    safe_print("")
    safe_print(colored(f"  {CH_TL}{CH_H * w}{CH_TR}", C.CYAN + C.BOLD))
    safe_print(
        colored(
            f"  {CH_V}{'UNIVERSAL API KEY CHECKER 2026':^{w}}{CH_V}", C.CYAN + C.BOLD
        )
    )
    safe_print(
        colored(
            f"  {CH_V}{'OpenAI | Gemini | ElevenLabs | Anthropic | DeepSeek':^{w}}{CH_V}",
            C.CYAN + C.BOLD,
        )
    )
    safe_print(
        colored(
            f"  {CH_V}{'OpenRouter | Groq | Mistral AI':^{w}}{CH_V}", C.CYAN + C.BOLD
        )
    )
    safe_print(colored(f"  {CH_BL}{CH_H * w}{CH_BR}", C.CYAN + C.BOLD))

    plat_str = (
        "Android (Termux)"
        if _IS_ANDROID
        else f"{platform.system()} {platform.release()}"
    )
    py_ver = f"Python {sys.version.split()[0]}"
    color_str = "Color: ON" if _USE_COLOR else "Color: OFF"
    uni_str = "Unicode: ON" if _USE_UNICODE else "Unicode: OFF"
    safe_print(dim(f"  {py_ver} | {plat_str} | {color_str} | {uni_str}"))
    safe_print("")


# ============================================================
# 2026 MODEL DATABASE (for tier detection & missing info)
# ============================================================
OPENAI_2026_MODELS = {
    "flagship": [
        "gpt-5.5",
        "gpt-5.5-pro",
        "gpt-5.4",
        "gpt-5.4-mini",
        "gpt-5.4-nano",
        "gpt-5.2",
        "gpt-5.1",
        "gpt-5",
        "gpt-5-mini",
        "gpt-5-nano",
    ],
    "codex": ["gpt-5.3-codex", "gpt-5.2-codex", "gpt-5.1-codex", "gpt-5-codex"],
    "reasoning": [
        "o3",
        "o3-pro",
        "o3-mini",
        "o4-mini",
        "o3-deep-research",
        "o4-mini-deep-research",
    ],
    "gpt4": ["gpt-4.1", "gpt-4.1-mini", "gpt-4.1-nano", "gpt-4o", "gpt-4o-mini"],
    "image": [
        "gpt-image-2",
        "gpt-image-1.5",
        "gpt-image-1",
        "gpt-image-1-mini",
        "sora-2",
        "sora-2-pro",
    ],
    "audio": [
        "gpt-4o-mini-tts",
        "tts-1",
        "tts-1-hd",
        "whisper-1",
        "gpt-4o-transcribe",
        "gpt-4o-mini-transcribe",
    ],
    "realtime": [
        "gpt-realtime-2",
        "gpt-realtime-translate",
        "gpt-realtime-whisper",
        "gpt-realtime-1.5",
        "gpt-realtime-mini",
    ],
    "open_weight": ["gpt-oss-120b", "gpt-oss-20b"],
    "embed": ["text-embedding-3-large", "text-embedding-3-small"],
}

ANTHROPIC_2026_MODELS = {
    "latest": {
        "claude-opus-4-7": "Claude Opus 4.7 — Most capable, agentic coding, $5/$25 per MTok, 1M ctx, 128K out",
        "claude-sonnet-4-6": "Claude Sonnet 4.6 — Best speed+intelligence, $3/$15 per MTok, 1M ctx, 64K out",
        "claude-haiku-4-5": "Claude Haiku 4.5 — Fastest, $1/$5 per MTok, 200K ctx, 64K out",
    },
    "legacy": {
        "claude-opus-4-6": "Claude Opus 4.6 — $5/$25 per MTok, 1M ctx",
        "claude-sonnet-4-5": "Claude Sonnet 4.5",
        "claude-opus-4-5": "Claude Opus 4.5",
        "claude-opus-4-1": "Claude Opus 4.1",
        "claude-sonnet-4-0": "Claude Sonnet 4 (deprecated, retiring Jun 15 2026)",
        "claude-opus-4-0": "Claude Opus 4 (deprecated, retiring Jun 15 2026)",
    },
    "test_models": [
        "claude-opus-4-7",
        "claude-sonnet-4-6",
        "claude-haiku-4-5-20251001",
        "claude-opus-4-6",
        "claude-sonnet-4-5-20250929",
        "claude-opus-4-5-20251101",
        "claude-opus-4-1-20250805",
        "claude-sonnet-4-20250514",
        "claude-opus-4-20250514",
    ],
}

DEEPSEEK_2026_INFO = {
    "deepseek-v4-flash": "DeepSeek V4 Flash — 1M ctx, 384K out, $0.14/M input, $0.28/M output (thinking+non-thinking)",
    "deepseek-v4-pro": "DeepSeek V4 Pro — 1M ctx, 384K out, $1.74/M input, $3.48/M output (75% off until May 31)",
    "deepseek-chat": "DeepSeek Chat (alias deepseek-v4-flash non-thinking, akan deprecated)",
    "deepseek-reasoner": "DeepSeek Reasoner (alias deepseek-v4-flash thinking, akan deprecated)",
}

GROQ_2026_MODELS = {
    "production": [
        "llama-3.1-8b-instant",
        "llama-3.3-70b-versatile",
        "openai/gpt-oss-120b",
        "openai/gpt-oss-20b",
        "whisper-large-v3",
        "whisper-large-v3-turbo",
    ],
    "systems": ["groq/compound", "groq/compound-mini"],
    "preview": [
        "meta-llama/llama-4-scout-17b-16e-instruct",
        "moonshotai/kimi-k2-instruct-0905",
        "qwen/qwen3-32b",
        "openai/gpt-oss-safeguard-20b",
        "canopylabs/orpheus-arabic-saudi",
        "canopylabs/orpheus-v1-english",
        "meta-llama/llama-prompt-guard-2-22m",
        "meta-llama/llama-prompt-guard-2-86m",
    ],
}

MISTRAL_2026_MODELS = {
    "frontier": [
        "mistral-large-latest",
        "mistral-medium-3.5",
        "mistral-medium-latest",
        "mistral-small-latest",
        "mistral-small-4",
        "ministral-3-14b",
        "ministral-3-8b",
        "ministral-3-3b",
    ],
    "reasoning": ["magistral-medium-latest", "magistral-small-latest"],
    "code": ["codestral-latest", "devstral-2", "devstral-small-2", "codestral-embed"],
    "audio": [
        "voxtral-mini-latest",
        "voxtral-small-latest",
        "voxtral-tts",
        "voxtral-mini-transcribe-2",
        "voxtral-mini-transcribe-realtime",
    ],
    "specialist": [
        "mistral-ocr-latest",
        "mistral-moderation-latest",
        "mistral-moderation-2",
        "leanstral",
    ],
}


# ============================================================
# 1. OPENAI CHECKER
# ============================================================
def check_openai(api_key):
    safe_print()
    print_divider()
    safe_print(header(f"  [{CH_DOT}] OpenAI — Checking API Key..."))
    safe_print(f"  Key: {dim(mask_key(api_key))}")
    print_divider()

    resp = api_request(
        "https://api.openai.com/v1/models",
        headers={"Authorization": f"Bearer {api_key}"},
    )

    if not resp["ok"]:
        sc = resp["status"]
        err = resp["data"]
        if sc == 401:
            print_status("OpenAI", "INVALID", "API key tidak valid atau expired.")
            print_field("Error", error(err.get("error", {}).get("message", str(err))))
        elif sc == 429:
            print_status("OpenAI", "WARNING", "Rate limited / quota habis.")
            msg = err.get("error", {}).get("message", str(err))
            print_field("Error", warn(msg))
            if "exceeded" in msg.lower() or "quota" in msg.lower():
                print_field(
                    "Solusi",
                    warn("Top-up billing di platform.openai.com/account/billing"),
                )
        elif sc == 403:
            print_status("OpenAI", "WARNING", "Akses ditolak. Key mungkin restricted.")
            print_field("Error", warn(err.get("error", {}).get("message", str(err))))
        else:
            print_status("OpenAI", "INVALID", f"HTTP {sc}")
            print_field("Error", error(str(err)))
        return

    print_status("OpenAI", "VALID", "Key aktif.")
    print_rate_limits(resp["headers"])

    models_data = resp["data"].get("data", [])
    model_ids = sorted([m["id"] for m in models_data])

    # Categorize
    gpt5 = [m for m in model_ids if "gpt-5" in m and "codex" not in m.lower()]
    codex = [m for m in model_ids if "codex" in m.lower()]
    gpt4 = [
        m
        for m in model_ids
        if ("gpt-4" in m or m.startswith("chatgpt-")) and "gpt-5" not in m
    ]
    reasoning = [m for m in model_ids if m.startswith(("o1", "o3", "o4"))]
    gpt_oss = [m for m in model_ids if "gpt-oss" in m.lower()]
    image = [
        m
        for m in model_ids
        if any(x in m.lower() for x in ["dall-e", "gpt-image", "sora"])
    ]
    audio = [
        m
        for m in model_ids
        if any(
            x in m.lower()
            for x in ["tts", "whisper", "transcribe", "realtime", "gpt-audio"]
        )
    ]
    embed = [m for m in model_ids if "embedding" in m]
    ft = [m for m in model_ids if ":ft-" in m or m.startswith("ft:")]
    moder = [m for m in model_ids if "moderation" in m]
    all_cats = (
        gpt5 + codex + gpt4 + reasoning + gpt_oss + image + audio + embed + ft + moder
    )
    other = [m for m in model_ids if m not in all_cats]

    print_field("Total Model", success(str(len(model_ids))))

    # Tier detection (2026 updated — May 2026)
    has_gpt55 = any("gpt-5.5" in m for m in model_ids)
    has_gpt54 = any("gpt-5.4" in m for m in model_ids)
    has_gpt52 = any("gpt-5.2" in m for m in model_ids)
    has_gpt51 = any("gpt-5.1" in m for m in model_ids)
    has_gpt5 = any("gpt-5" in m for m in model_ids)
    has_codex = any("codex" in m.lower() for m in model_ids)
    has_gpt4 = any("gpt-4" in m for m in model_ids)
    has_o3 = any(m.startswith("o3") for m in model_ids)
    has_o4 = any(m.startswith("o4") for m in model_ids)
    has_sora = any("sora" in m.lower() for m in model_ids)
    has_image = any("gpt-image" in m for m in model_ids)
    has_oss = any("gpt-oss" in m.lower() for m in model_ids)
    has_realtime = any("realtime" in m for m in model_ids)

    if has_gpt55 and has_codex:
        tier = "Tier 5 (Enterprise/Scale) — Full GPT-5.5 + Codex"
    elif has_gpt55:
        tier = "Tier 4-5 (Production+) — GPT-5.5 ($5/$30 MTok)"
    elif has_gpt54 and has_codex:
        tier = "Tier 4-5 (Production+) — GPT-5.4 + Codex"
    elif has_gpt54 and has_o3:
        tier = "Tier 3-4 (Production) — GPT-5.4 + Reasoning"
    elif has_gpt5 and has_o3:
        tier = "Tier 3-4 (Production) — GPT-5 + Reasoning"
    elif has_gpt4 and has_o3:
        tier = "Tier 2-3 (Standard) — GPT-4 + Reasoning"
    elif has_gpt4:
        tier = "Tier 1-2 (Basic Paid) — GPT-4 Access"
    elif any("gpt-4o-mini" in m or "gpt-3.5" in m for m in model_ids):
        tier = "Tier 1 (Starter)"
    else:
        tier = "Free/Limited"
    print_field("Estimated Tier", colored(tier, C.MAGENTA))

    # Features
    features = []
    if has_gpt55:
        features.append("GPT-5.5")
    elif has_gpt54:
        features.append("GPT-5.4")
    elif has_gpt52:
        features.append("GPT-5.2")
    elif has_gpt51:
        features.append("GPT-5.1")
    elif has_gpt5:
        features.append("GPT-5")
    if has_codex:
        features.append("Codex")
    if has_gpt4:
        features.append("GPT-4/4o")
    if has_o3:
        features.append("o3 Reasoning")
    if has_o4:
        features.append("o4-mini")
    if has_sora:
        features.append("Sora 2 Video")
    if has_image:
        features.append("GPT Image")
    if has_oss:
        features.append("GPT-OSS Open Weight")
    if has_realtime:
        features.append("Realtime API")
    if audio:
        features.append("Audio/TTS/STT")
    if embed:
        features.append("Embeddings")
    if ft:
        features.append(f"Fine-tuned ({len(ft)})")
    if features:
        print_field("Fitur", success(" | ".join(features)))

    # Check missing 2026 models
    missing_flagship = [
        m
        for m in OPENAI_2026_MODELS["flagship"]
        if not any(m in mid for mid in model_ids)
    ]
    if missing_flagship:
        print_field("Model 2026 Tidak Tersedia", warn(", ".join(missing_flagship[:5])))
        print_field(
            "Info", dim("Mungkin perlu upgrade tier / billing di platform.openai.com")
        )

    safe_print()
    cats = [
        ("GPT-5.x Flagship", gpt5),
        ("Codex (Agentic Coding)", codex),
        ("GPT-4.x / ChatGPT", gpt4),
        ("Reasoning (o-series)", reasoning),
        ("GPT-OSS Open Weight", gpt_oss),
        ("Image & Video", image),
        ("Audio / TTS / STT / Realtime", audio),
        ("Embeddings", embed),
        ("Moderation", moder),
        ("Fine-tuned", ft),
        ("Other", other),
    ]
    for name, ms in cats:
        if ms:
            safe_print(f"  {colored(name, C.YELLOW)} ({len(ms)}):")
            for m in ms[:12]:
                safe_print(f"    {colored(CH_ARR, C.GREEN)} {m}")
            if len(ms) > 12:
                safe_print(f"    {dim(f'... +{len(ms) - 12} lainnya')}")
            safe_print()

    print_divider()


# ============================================================
# 2. GOOGLE GEMINI CHECKER
# ============================================================
def check_gemini(api_key):
    safe_print()
    print_divider()
    safe_print(header(f"  [{CH_DOT}] Google Gemini — Checking API Key..."))
    safe_print(f"  Key: {dim(mask_key(api_key))}")
    print_divider()

    resp = api_request(
        f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
    )

    if not resp["ok"]:
        sc = resp["status"]
        err = resp["data"]
        if sc == 400:
            print_status("Gemini", "INVALID", "API key tidak valid.")
        elif sc == 403:
            print_status("Gemini", "INVALID", "API key tidak punya akses.")
        else:
            print_status("Gemini", "INVALID", f"HTTP {sc}")
        print_field("Error", error(err.get("error", {}).get("message", str(err))))
        return

    print_status("Gemini", "VALID", "Key aktif.")
    models_list = resp["data"].get("models", [])
    print_field("Total Model", success(str(len(models_list))))

    gemini_models, embedding_models, other_models = [], [], []
    for m in models_list:
        name = m.get("name", "")
        mi = {
            "name": name.replace("models/", ""),
            "display": m.get("displayName", name),
            "input_limit": m.get("inputTokenLimit", "?"),
            "output_limit": m.get("outputTokenLimit", "?"),
            "methods": m.get("supportedGenerationMethods", []),
        }
        if "gemini" in name.lower():
            gemini_models.append(mi)
        elif "embedding" in name.lower():
            embedding_models.append(mi)
        else:
            other_models.append(mi)

    has_25_pro = any("gemini-2.5-pro" in m["name"] for m in gemini_models)
    has_25_flash = any("gemini-2.5-flash" in m["name"] for m in gemini_models)
    has_20 = any("gemini-2.0" in m["name"] for m in gemini_models)
    has_15 = any("gemini-1.5" in m["name"] for m in gemini_models)

    features = []
    if has_25_pro:
        features.append("Gemini 2.5 Pro")
    if has_25_flash:
        features.append("Gemini 2.5 Flash")
    if has_20:
        features.append("Gemini 2.0")
    if has_15:
        features.append("Gemini 1.5")
    if embedding_models:
        features.append("Embeddings")
    if features:
        print_field("Fitur", success(" | ".join(features)))

    plan = (
        "Full Access (Free/Paid)"
        if has_25_pro
        else "Standard"
        if has_25_flash
        else "Free Tier"
    )
    print_field("Estimated Plan", colored(plan, C.MAGENTA))

    safe_print()

    def _pg(title, models):
        if not models:
            return
        safe_print(f"  {colored(title, C.YELLOW)} ({len(models)}):")
        for m in models:
            ms_str = ", ".join(m["methods"]) if m["methods"] else "N/A"
            safe_print(f"    {colored(CH_ARR, C.GREEN)} {colored(m['name'], C.BOLD)}")
            safe_print(
                f"      Token: In={m['input_limit']:,} Out={m['output_limit']:,} | Methods: {dim(ms_str)}"
                if isinstance(m["input_limit"], int)
                else f"      Token: In={m['input_limit']} Out={m['output_limit']} | Methods: {dim(ms_str)}"
            )
        safe_print()

    _pg("Gemini Models", gemini_models)
    _pg("Embedding Models", embedding_models)
    if other_models:
        _pg("Other Models", other_models)

    # Quick test
    safe_print(f"  {colored('Quick Test:', C.YELLOW)} Mencoba generate...")
    test_model = "gemini-2.5-flash"
    for pref in [
        "gemini-2.5-flash",
        "gemini-2.5-pro",
        "gemini-2.0-flash",
        "gemini-1.5-flash",
    ]:
        if any(pref in m["name"] for m in gemini_models):
            test_model = pref
            break

    tr = api_request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{test_model}:generateContent?key={api_key}",
        headers={"Content-Type": "application/json"},
        method="POST",
        data={"contents": [{"parts": [{"text": "Say 'API OK' in 2 words"}]}]},
        timeout=20,
    )
    if tr["ok"]:
        safe_print(
            f"    {success(CH_CHECK + ' Berhasil!')} Model {test_model} berfungsi."
        )
        # Show usage metadata if available
        um = tr["data"].get("usageMetadata", {})
        if um:
            print_field(
                "Tokens Used",
                f"In: {um.get('promptTokenCount', '?')} | Out: {um.get('candidatesTokenCount', '?')} | Total: {um.get('totalTokenCount', '?')}",
                indent=4,
            )
    else:
        em = tr["data"].get("error", {}).get("message", "")
        safe_print(f"    {warn(CH_CROSS + ' Gagal.')} {dim(em[:80])}")

    print_divider()


# ============================================================
# 3. ELEVENLABS CHECKER
# ============================================================
def check_elevenlabs(api_key):
    safe_print()
    print_divider()
    safe_print(header(f"  [{CH_DOT}] ElevenLabs — Checking API Key..."))
    safe_print(f"  Key: {dim(mask_key(api_key))}")
    print_divider()

    resp = api_request(
        "https://api.elevenlabs.io/v1/user", headers={"xi-api-key": api_key}
    )
    if not resp["ok"]:
        if resp["status"] == 401:
            print_status("ElevenLabs", "INVALID", "API key tidak valid.")
        else:
            print_status("ElevenLabs", "INVALID", f"HTTP {resp['status']}")
            print_field("Error", error(str(resp["data"])))
        return

    user = resp["data"]
    sub = user.get("subscription", {})
    print_status("ElevenLabs", "VALID", "Key aktif.")

    fn = user.get("first_name", "")
    if fn:
        print_field("Name", fn)

    tier = sub.get("tier", "unknown")
    status = sub.get("status", "unknown")
    cc = sub.get("character_count", 0)
    cl = sub.get("character_limit", 0)
    vl = sub.get("voice_limit", 0)
    nr = sub.get("next_character_count_reset_unix", 0)
    has_pro = sub.get("professional_voice_limit", 0) > 0

    plan_map = {
        "free": "Free",
        "starter": "Starter ($5/mo)",
        "creator": "Creator ($22/mo)",
        "pro": "Pro ($99/mo)",
        "scale": "Scale ($330/mo)",
        "enterprise": "Enterprise (Custom)",
    }
    print_field("Plan/Tier", colored(plan_map.get(tier, tier.title()), C.MAGENTA))
    print_field("Status", success(status) if status == "active" else warn(status))

    if cl > 0:
        remaining = cl - cc
        bar = make_progress_bar(cc, cl)
        print_field("Char Usage", f"{cc:,} / {cl:,}")
        safe_print(f"    {bar}")
        rc = (
            C.GREEN
            if remaining > (cl * 0.3)
            else C.YELLOW
            if remaining > (cl * 0.1)
            else C.RED
        )
        print_field("Sisa", colored(f"{remaining:,} karakter", rc))
    else:
        print_field("Char Usage", f"{cc:,} / unlimited")

    if nr > 0:
        try:
            reset_dt = datetime.fromtimestamp(nr)
            days_left = (reset_dt - datetime.now()).days
            print_field(
                "Next Reset",
                f"{reset_dt.strftime('%Y-%m-%d %H:%M')} ({days_left}d lagi)",
            )
        except (OSError, ValueError):
            print_field("Next Reset", str(nr))
    print_field("Voice Slots", str(vl))

    feats = []
    if sub.get("can_extend_voice_limit"):
        feats.append("Voice Cloning")
    if has_pro:
        feats.append("Professional Voices")
    if sub.get("can_extend_character_limit"):
        feats.append("Extend Limit")
    if feats:
        print_field("Fitur", success(" | ".join(feats)))

    vr = api_request(
        "https://api.elevenlabs.io/v1/voices", headers={"xi-api-key": api_key}
    )
    if vr["ok"]:
        voices = vr["data"].get("voices", [])
        safe_print(f"\n  {colored('Voices', C.YELLOW)} ({len(voices)}):")
        for v in voices[:10]:
            cat = v.get("category", "?")
            lb = v.get("labels", {})
            meta = " | ".join(
                filter(None, [lb.get("gender", ""), lb.get("accent", "")])
            )
            safe_print(
                f"    {colored(CH_ARR, C.GREEN)} {v.get('name', '?')} {dim(f'[{cat}]')} {dim(meta)}"
            )
        if len(voices) > 10:
            safe_print(f"    {dim(f'... +{len(voices) - 10} lainnya')}")

    mr = api_request(
        "https://api.elevenlabs.io/v1/models", headers={"xi-api-key": api_key}
    )
    if mr["ok"] and isinstance(mr["data"], list):
        safe_print(f"\n  {colored('TTS Models', C.YELLOW)} ({len(mr['data'])}):")
        for m in mr["data"]:
            caps = []
            if m.get("can_do_text_to_speech"):
                caps.append("TTS")
            if m.get("can_do_voice_conversion"):
                caps.append("VC")
            langs = len(m.get("languages", []))
            safe_print(f"    {colored(CH_ARR, C.GREEN)} {m.get('name', '?')}")
            safe_print(
                f"      ID: {dim(m.get('model_id', '?'))} | {', '.join(caps)} | {langs} langs"
            )

    print_divider()


# ============================================================
# 4. ANTHROPIC (CLAUDE) CHECKER — Updated for 2026
# ============================================================
def check_anthropic(api_key):
    safe_print()
    print_divider()
    safe_print(header(f"  [{CH_DOT}] Anthropic / Claude — Checking API Key..."))
    safe_print(f"  Key: {dim(mask_key(api_key))}")
    print_divider()

    resp = api_request(
        "https://api.anthropic.com/v1/models?limit=100",
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
    )

    models_available = []
    models_ok = False

    if resp["ok"]:
        models_ok = True
        for m in resp["data"].get("data", []):
            models_available.append(
                {
                    "id": m.get("id", ""),
                    "display": m.get("display_name", m.get("id", "")),
                    "created": m.get("created_at", ""),
                }
            )
    elif resp["status"] in (401, 403):
        status_text = "tidak valid" if resp["status"] == 401 else "ditolak"
        print_status("Anthropic", "INVALID", f"API key {status_text}.")
        print_field(
            "Error",
            error(resp["data"].get("error", {}).get("message", str(resp["data"]))),
        )
        return

    # Quick test with latest model
    test_model = "claude-sonnet-4-6"
    test_resp = api_request(
        "https://api.anthropic.com/v1/messages",
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        method="POST",
        data={
            "model": test_model,
            "max_tokens": 10,
            "messages": [{"role": "user", "content": "Say OK"}],
        },
        timeout=20,
    )

    if not test_resp["ok"] and not models_ok:
        sc = test_resp["status"]
        msg = test_resp["data"].get("error", {}).get("message", str(test_resp["data"]))
        if sc == 401:
            print_status("Anthropic", "INVALID", "API key tidak valid.")
            print_field("Error", error(msg))
        elif sc == 429:
            print_status("Anthropic", "VALID", "Key valid tapi rate limited.")
            print_field("Info", warn("Tunggu beberapa saat atau upgrade plan."))
        elif sc == 529:
            print_status("Anthropic", "VALID", "Key valid. API sedang overloaded.")
        elif sc == 400:
            if "not found" in msg.lower() or "not available" in msg.lower():
                print_status(
                    "Anthropic", "VALID", "Key valid. Beberapa model restricted."
                )
            else:
                print_status("Anthropic", "VALID", f"Key valid. Error: {msg[:50]}")
        else:
            print_status("Anthropic", "INVALID", f"HTTP {sc}: {msg[:60]}")
        if not models_ok:
            return

    if test_resp["ok"] or models_ok:
        print_status("Anthropic", "VALID", "Key aktif (Akses Claude OK).")
    print_rate_limits(test_resp.get("headers", {}))

    accessible = [m["id"] for m in models_available] if models_ok else []

    if not models_ok:
        safe_print(f"  {dim('Testing model access (2026 models)...')}")
        for model in ANTHROPIC_2026_MODELS["test_models"]:
            r = api_request(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": api_key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                },
                method="POST",
                data={
                    "model": model,
                    "max_tokens": 5,
                    "messages": [{"role": "user", "content": "Hi"}],
                },
                timeout=15,
            )
            if r["ok"] or r["status"] in (429, 529):
                accessible.append(model)
            elif r["status"] == 400:
                em = r["data"].get("error", {}).get("message", "")
                if "not found" not in em.lower() and "not available" not in em.lower():
                    accessible.append(model)

    total_m = len(accessible) if accessible else len(models_available)
    print_field("Total Models", success(str(total_m)))

    # 2026 tier detection (May 2026 — Opus 4.7 is latest)
    has_opus47 = any("opus-4-7" in m or "opus-4.7" in m for m in accessible)
    has_opus46 = any("opus-4-6" in m or "opus-4.6" in m for m in accessible)
    has_sonnet46 = any("sonnet-4-6" in m or "sonnet-4.6" in m for m in accessible)
    has_haiku45 = any("haiku-4-5" in m or "haiku-4.5" in m for m in accessible)
    has_opus45 = any("opus-4-5" in m for m in accessible)
    has_opus41 = any("opus-4-1" in m for m in accessible)
    has_opus4 = any("opus-4" in m for m in accessible)
    has_sonnet4 = any("sonnet-4" in m for m in accessible)

    if has_opus47:
        t = "Enterprise (Opus 4.7 — Latest, $5/$25 MTok, 1M ctx, 128K out)"
    elif has_opus46:
        t = "Scale (Opus 4.6 — $5/$25 MTok, 1M ctx)"
    elif has_sonnet46:
        t = "Build (Sonnet 4.6 — $3/$15 MTok, 1M ctx)"
    elif has_opus45:
        t = "Scale (Opus 4.5)"
    elif has_opus41:
        t = "Standard (Opus 4.1)"
    elif has_opus4:
        t = "Standard (Opus 4)"
    elif has_sonnet4:
        t = "Build (Sonnet 4)"
    elif has_haiku45:
        t = "Starter (Haiku 4.5)"
    else:
        t = "Basic"
    print_field("Estimated Tier", colored(t, C.MAGENTA))

    feats = []
    if has_opus47:
        feats.append("Opus 4.7")
    if has_opus46:
        feats.append("Opus 4.6")
    if has_sonnet46:
        feats.append("Sonnet 4.6")
    if has_haiku45:
        feats.append("Haiku 4.5")
    if has_opus45:
        feats.append("Opus 4.5")
    if has_opus41:
        feats.append("Opus 4.1")
    if has_sonnet4 and not has_sonnet46:
        feats.append("Sonnet 4.x")
    if feats:
        print_field("Fitur", success(" | ".join(feats)))

    # Show what's missing
    latest_ids = list(ANTHROPIC_2026_MODELS["latest"].keys())
    missing = [
        m
        for m in latest_ids
        if not any(m.replace("-", "") in a.replace("-", "") for a in accessible)
    ]
    if missing:
        print_field("Model 2026 Tidak Tersedia", warn(", ".join(missing)))

    safe_print()
    if models_ok and models_available:
        safe_print(f"  {colored('Models (API)', C.YELLOW)} ({len(models_available)}):")
        for m in models_available:
            c = m["created"][:10] if m["created"] else "?"
            # Add pricing info if known
            extra = ""
            for known_id, desc in {
                **ANTHROPIC_2026_MODELS["latest"],
                **ANTHROPIC_2026_MODELS["legacy"],
            }.items():
                if known_id in m["id"]:
                    extra = f" {dim(desc)}"
                    break
            disp = m["display"]
            info_str = dim(f"({disp}) {c}")
            safe_print(
                f"    {colored(CH_ARR, C.GREEN)} {colored(m['id'], C.BOLD)} {info_str}{extra}"
            )
    elif accessible:
        safe_print(f"  {colored('Models Accessible', C.YELLOW)} ({len(accessible)}):")
        for m in accessible:
            extra = ""
            for known_id, desc in ANTHROPIC_2026_MODELS["latest"].items():
                if known_id in m:
                    extra = f" — {dim(desc)}"
                    break
            safe_print(f"    {colored(CH_ARR, C.GREEN)} {m}{extra}")

    if test_resp.get("ok"):
        usage = test_resp["data"].get("usage", {})
        mu = test_resp["data"].get("model", "?")
        safe_print(
            f"\n  {colored('Quick Test:', C.YELLOW)} {success(CH_CHECK + ' Berhasil!')}"
        )
        print_field("Model", mu)
        if usage:
            print_field(
                "Tokens",
                f"In: {usage.get('input_tokens', '?')} | Out: {usage.get('output_tokens', '?')}",
            )
            ct = usage.get("cache_creation_input_tokens", 0)
            cr = usage.get("cache_read_input_tokens", 0)
            if ct or cr:
                print_field("Cache", f"Created: {ct} | Read: {cr}")

    print_divider()


# ============================================================
# 5. DEEPSEEK CHECKER — Updated for V3.2
# ============================================================
def check_deepseek(api_key):
    safe_print()
    print_divider()
    safe_print(header(f"  [{CH_DOT}] DeepSeek — Checking API Key..."))
    safe_print(f"  Key: {dim(mask_key(api_key))}")
    print_divider()

    resp = api_request(
        "https://api.deepseek.com/models",
        headers={"Authorization": f"Bearer {api_key}"},
    )

    if not resp["ok"]:
        sc = resp["status"]
        if sc == 401:
            print_status("DeepSeek", "INVALID", "API key tidak valid.")
            print_field(
                "Error",
                error(resp["data"].get("error", {}).get("message", str(resp["data"]))),
            )
        elif sc == 429:
            print_status("DeepSeek", "WARNING", "Rate limited.")
            print_field("Info", warn("DeepSeek rate limit. Coba lagi nanti."))
        else:
            print_status("DeepSeek", "INVALID", f"HTTP {sc}")
            print_field("Error", error(str(resp["data"])))
        return

    print_status("DeepSeek", "VALID", "Key aktif.")

    models_data = resp["data"].get("data", [])
    model_ids = sorted([m["id"] for m in models_data])
    print_field("Total Model", success(str(len(model_ids))))

    chat_m = [m for m in model_ids if "chat" in m.lower() or "v4-flash" in m.lower()]
    reason_m = [m for m in model_ids if "reasoner" in m.lower() or "r1" in m.lower()]
    pro_m = [m for m in model_ids if "v4-pro" in m.lower()]
    coder_m = [m for m in model_ids if "coder" in m.lower()]
    other_m = [m for m in model_ids if m not in (chat_m + reason_m + pro_m + coder_m)]

    feats = []
    if any("v4-flash" in m for m in model_ids):
        feats.append("DeepSeek V4 Flash (1M ctx)")
    elif chat_m:
        feats.append("DeepSeek Chat")
    if pro_m:
        feats.append("DeepSeek V4 Pro")
    if reason_m:
        feats.append("DeepSeek Reasoner")
    if coder_m:
        feats.append("DeepSeek Coder")
    if feats:
        print_field("Fitur", success(" | ".join(feats)))

    # Show V3.2 details
    for mid in model_ids:
        if mid in DEEPSEEK_2026_INFO:
            print_field(f"  {mid}", dim(DEEPSEEK_2026_INFO[mid]))

    # Balance
    bal = api_request(
        "https://api.deepseek.com/user/balance",
        headers={"Authorization": f"Bearer {api_key}"},
    )

    if bal["ok"]:
        bd = bal["data"]
        avail = bd.get("is_available", False)
        print_field(
            "Balance Available",
            success("Yes") if avail else error("No (HABIS - tidak bisa request!)"),
        )

        for bi in bd.get("balance_infos", []):
            cur = bi.get("currency", "?")
            tot = float(bi.get("total_balance", "0"))
            grt = float(bi.get("granted_balance", "0"))
            top = float(bi.get("topped_up_balance", "0"))

            tc = C.GREEN if tot > 0.5 else C.YELLOW if tot > 0 else C.RED
            print_field(
                f"Balance ({cur})",
                f"Total: {colored(f'{tot:.4f}', tc)} | Granted: {grt:.4f} | Top-up: {top:.4f}",
            )

            # Estimate remaining requests (rough: V4 Flash ~$0.14/M input)
            if cur == "USD" and tot > 0:
                est_tokens = int(tot / 0.14 * 1_000_000)
                print_field(
                    "Est. Tokens Left",
                    dim(f"~{est_tokens:,} input tokens (at $0.14/M V4 Flash)"),
                )

        topped = sum(
            float(bi.get("topped_up_balance", "0"))
            for bi in bd.get("balance_infos", [])
        )
        total = sum(
            float(bi.get("total_balance", "0")) for bi in bd.get("balance_infos", [])
        )

        if not avail:
            plan = "HABIS — Top-up di platform.deepseek.com"
        elif topped > 0:
            plan = "Paid (Topped-up)"
        elif total > 0:
            plan = "Free Trial (Granted)"
        else:
            plan = "Free (No Balance)"
        print_field("Plan", colored(plan, C.MAGENTA if avail else C.RED))
    else:
        print_field("Balance", warn("Tidak bisa cek (endpoint mungkin berubah)"))

    safe_print()
    cats = [
        ("Chat / V4 Flash", chat_m),
        ("V4 Pro", pro_m),
        ("Reasoner", reason_m),
        ("Coder", coder_m),
        ("Other", other_m),
    ]
    for name, ms in cats:
        if ms:
            safe_print(f"  {colored(name, C.YELLOW)} ({len(ms)}):")
            for m in ms:
                extra = ""
                if m in DEEPSEEK_2026_INFO:
                    extra = f" {dim('— ' + DEEPSEEK_2026_INFO[m])}"
                safe_print(f"    {colored(CH_ARR, C.GREEN)} {m}{extra}")
            safe_print()

    print_divider()


# ============================================================
# 6. OPENROUTER CHECKER
# ============================================================
def check_openrouter(api_key):
    safe_print()
    print_divider()
    safe_print(header(f"  [{CH_DOT}] OpenRouter — Checking API Key..."))
    safe_print(f"  Key: {dim(mask_key(api_key))}")
    print_divider()

    key_resp = api_request(
        "https://openrouter.ai/api/v1/auth/key",
        headers={"Authorization": f"Bearer {api_key}"},
    )

    if not key_resp["ok"]:
        sc = key_resp["status"]
        if sc in (401, 403):
            print_status("OpenRouter", "INVALID", "API key tidak valid.")
        else:
            print_status("OpenRouter", "INVALID", f"HTTP {sc}")
        print_field("Error", error(str(key_resp["data"])))
        return

    print_status("OpenRouter", "VALID", "Key aktif.")

    kd = key_resp["data"].get("data", key_resp["data"])
    label = kd.get("label", "")
    usage_val = kd.get("usage", 0)
    limit_val = kd.get("limit", None)
    is_free = kd.get("is_free_tier", True)
    rl = kd.get("rate_limit", {})

    if label:
        print_field("Key Label", label)

    # Credits
    cr = api_request(
        "https://openrouter.ai/api/v1/credits",
        headers={"Authorization": f"Bearer {api_key}"},
    )
    if cr["ok"]:
        cd = cr["data"].get("data", cr["data"])
        tc = cd.get("total_credits", 0)
        tu = cd.get("total_usage", 0)
        rem = (
            tc - tu
            if isinstance(tc, (int, float)) and isinstance(tu, (int, float))
            else 0
        )

        if isinstance(tc, (int, float)):
            print_field("Total Credits", f"${tc:.4f}")
        if isinstance(tu, (int, float)):
            print_field("Total Usage", f"${tu:.4f}")
        if isinstance(rem, (int, float)):
            c = C.GREEN if rem > 0.5 else C.YELLOW if rem > 0 else C.RED
            print_field("Remaining", colored(f"${rem:.4f}", c))
            if rem <= 0:
                print_field("Status", error("HABIS! Top-up di openrouter.ai/credits"))
            bar = make_progress_bar(tu, tc) if tc > 0 else ""
            if bar:
                safe_print(f"    {bar}")
    else:
        if isinstance(usage_val, (int, float)):
            print_field("Usage", f"${usage_val:.4f}")

    if is_free:
        plan = "Free Tier (hanya model :free)"
    elif limit_val and isinstance(limit_val, (int, float)) and limit_val > 0:
        plan = f"Paid (Limit: ${limit_val:.2f})"
    else:
        plan = "Paid (No Limit)"
    print_field("Plan", colored(plan, C.MAGENTA))

    if rl:
        print_field(
            "Rate Limit", f"{rl.get('requests', '?')} req / {rl.get('interval', '?')}"
        )

    # Models
    mr = api_request("https://openrouter.ai/api/v1/models")
    if mr["ok"]:
        models = mr["data"].get("data", [])
        print_field("Total Models", success(str(len(models))))

        providers = {}
        for m in models:
            mid = m.get("id", "")
            parts = mid.split("/")
            prov = parts[0] if len(parts) > 1 else "other"
            providers.setdefault(prov, []).append(mid)

        sp = sorted(providers.items(), key=lambda x: -len(x[1]))

        safe_print(f"\n  {colored('Models by Provider', C.YELLOW)} (top 15):")
        for prov, pms in sp[:15]:
            safe_print(
                f"    {colored(CH_ARR, C.GREEN)} {colored(prov, C.BOLD)}: {len(pms)} models"
            )
        if len(sp) > 15:
            safe_print(f"    {dim(f'... +{len(sp) - 15} providers lainnya')}")

        notable = [
            "openai/",
            "anthropic/",
            "google/",
            "deepseek/",
            "meta-llama/",
            "mistralai/",
        ]
        safe_print(f"\n  {colored('Notable Models', C.YELLOW)}:")
        shown = 0
        for m in models:
            mid = m.get("id", "")
            if any(mid.startswith(n) for n in notable):
                pr = m.get("pricing", {})
                ctx = m.get("context_length", "?")
                safe_print(f"    {colored(CH_ARR, C.GREEN)} {mid}")
                safe_print(
                    f"      Context: {ctx:,} | Prompt: ${pr.get('prompt', '?')} | Completion: ${pr.get('completion', '?')}"
                    if isinstance(ctx, int)
                    else f"      Context: {ctx} | Prompt: ${pr.get('prompt', '?')} | Completion: ${pr.get('completion', '?')}"
                )
                shown += 1
                if shown >= 20:
                    break
        if shown == 0:
            for m in models[:10]:
                safe_print(f"    {colored(CH_ARR, C.GREEN)} {m.get('id', '?')}")

    print_divider()


# ============================================================
# 7. GROQ CHECKER — Updated for 2026
# ============================================================
def check_groq(api_key):
    safe_print()
    print_divider()
    safe_print(header(f"  [{CH_DOT}] Groq — Checking API Key..."))
    safe_print(f"  Key: {dim(mask_key(api_key))}")
    print_divider()

    resp = api_request(
        "https://api.groq.com/openai/v1/models",
        headers={"Authorization": f"Bearer {api_key}"},
    )

    if not resp["ok"]:
        if resp["status"] == 401:
            print_status("Groq", "INVALID", "API key tidak valid.")
            print_field(
                "Error",
                error(resp["data"].get("error", {}).get("message", str(resp["data"]))),
            )
        else:
            print_status("Groq", "INVALID", f"HTTP {resp['status']}")
            print_field("Error", error(str(resp["data"])))
        return

    print_status("Groq", "VALID", "Key aktif (Ultra Fast Inference).")
    print_rate_limits(resp["headers"])

    models_data = resp["data"].get("data", [])
    model_ids = sorted([m["id"] for m in models_data])
    print_field("Total Model", success(str(len(model_ids))))

    # 2026 categories
    llama = [m for m in model_ids if "llama" in m.lower()]
    gpt_oss = [m for m in model_ids if "gpt-oss" in m.lower()]
    compound = [m for m in model_ids if "compound" in m.lower()]
    kimi = [m for m in model_ids if "kimi" in m.lower()]
    qwen = [m for m in model_ids if "qwen" in m.lower()]
    mixtral = [m for m in model_ids if "mixtral" in m.lower() or "mistral" in m.lower()]
    gemma = [m for m in model_ids if "gemma" in m.lower()]
    whisper = [m for m in model_ids if "whisper" in m.lower()]
    orpheus = [m for m in model_ids if "orpheus" in m.lower()]
    ds = [m for m in model_ids if "deepseek" in m.lower()]
    guard = [m for m in model_ids if "guard" in m.lower()]
    all_cats = (
        llama
        + gpt_oss
        + compound
        + kimi
        + qwen
        + mixtral
        + gemma
        + whisper
        + orpheus
        + ds
        + guard
    )
    other = [m for m in model_ids if m not in all_cats]

    feats = []
    if gpt_oss:
        feats.append(f"GPT-OSS ({len(gpt_oss)})")
    if llama:
        feats.append(f"LLaMA ({len(llama)})")
    if compound:
        feats.append("Groq Compound")
    if kimi:
        feats.append("Kimi K2")
    if qwen:
        feats.append("Qwen3")
    if mixtral:
        feats.append(f"Mixtral ({len(mixtral)})")
    if whisper:
        feats.append("Whisper STT")
    if orpheus:
        feats.append("Orpheus TTS")
    if feats:
        print_field("Fitur", success(" | ".join(feats)))

    # Check for production vs preview
    prod_models = [m for m in model_ids if m in GROQ_2026_MODELS.get("production", [])]
    prev_models = [m for m in model_ids if m in GROQ_2026_MODELS.get("preview", [])]
    if prod_models:
        print_field("Production Models", success(str(len(prod_models))))
    if prev_models:
        print_field("Preview Models", dim(str(len(prev_models))))

    print_field(
        "Plan", colored("Free (Rate Limited) — Upgrade: console.groq.com", C.MAGENTA)
    )

    safe_print()
    cats = [
        ("GPT-OSS Open Weight", gpt_oss),
        ("Groq Compound", compound),
        ("LLaMA", llama),
        ("Kimi", kimi),
        ("Qwen", qwen),
        ("Mixtral/Mistral", mixtral),
        ("Gemma", gemma),
        ("DeepSeek", ds),
        ("Whisper/Audio", whisper),
        ("Orpheus TTS", orpheus),
        ("Prompt Guard", guard),
        ("Other", other),
    ]
    for name, ms in cats:
        if ms:
            safe_print(f"  {colored(name, C.YELLOW)} ({len(ms)}):")
            for m in ms[:10]:
                orig = next((x for x in models_data if x["id"] == m), {})
                ow = orig.get("owned_by", "?")
                safe_print(f"    {colored(CH_ARR, C.GREEN)} {m} {dim(f'[{ow}]')}")
            if len(ms) > 10:
                safe_print(f"    {dim(f'... +{len(ms) - 10} lainnya')}")
            safe_print()

    print_divider()


# ============================================================
# 8. MISTRAL AI CHECKER — Updated for 2026
# ============================================================
def check_mistral(api_key):
    safe_print()
    print_divider()
    safe_print(header(f"  [{CH_DOT}] Mistral AI — Checking API Key..."))
    safe_print(f"  Key: {dim(mask_key(api_key))}")
    print_divider()

    resp = api_request(
        "https://api.mistral.ai/v1/models",
        headers={"Authorization": f"Bearer {api_key}"},
    )

    if not resp["ok"]:
        if resp["status"] == 401:
            print_status("Mistral", "INVALID", "API key tidak valid.")
            print_field(
                "Error",
                error(resp["data"].get("error", {}).get("message", str(resp["data"]))),
            )
        else:
            print_status("Mistral", "INVALID", f"HTTP {resp['status']}")
            print_field("Error", error(str(resp["data"])))
        return

    print_status("Mistral", "VALID", "Key aktif.")

    models_data = resp["data"].get("data", [])
    model_ids = sorted([m["id"] for m in models_data])
    print_field("Total Model", success(str(len(model_ids))))

    # 2026 categories
    large = [m for m in model_ids if "large" in m.lower()]
    medium = [
        m for m in model_ids if "medium" in m.lower() and "magistral" not in m.lower()
    ]
    small = [
        m
        for m in model_ids
        if "small" in m.lower()
        and "magistral" not in m.lower()
        and "devstral" not in m.lower()
    ]
    ministral = [m for m in model_ids if "ministral" in m.lower()]
    magistral = [m for m in model_ids if "magistral" in m.lower()]
    codestral = [
        m for m in model_ids if "codestral" in m.lower() and "embed" not in m.lower()
    ]
    devstral = [m for m in model_ids if "devstral" in m.lower()]
    voxtral = [m for m in model_ids if "voxtral" in m.lower()]
    pixtral = [m for m in model_ids if "pixtral" in m.lower()]
    embed = [m for m in model_ids if "embed" in m.lower()]
    ocr = [m for m in model_ids if "ocr" in m.lower()]
    moder = [m for m in model_ids if "moderation" in m.lower()]
    all_cats = (
        large
        + medium
        + small
        + ministral
        + magistral
        + codestral
        + devstral
        + voxtral
        + pixtral
        + embed
        + ocr
        + moder
    )
    other = [m for m in model_ids if m not in all_cats]

    # 2026 tier (May 2026 — Medium 3.5 is frontier)
    has_large3 = any("mistral-large" in m for m in model_ids)
    has_medium35 = any("medium-3.5" in m or "medium-35" in m for m in model_ids)
    has_medium31 = any("mistral-medium" in m for m in model_ids)
    has_devstral2 = any("devstral" in m and "2" in m for m in model_ids)
    has_magistral = bool(magistral)
    has_codestral = bool(codestral)
    has_voxtral = bool(voxtral)

    if has_large3 and has_devstral2 and has_magistral:
        t = "Premium (Full Access — Large 3 + Devstral 2 + Magistral)"
    elif has_medium35 and has_codestral:
        t = "Standard+ (Medium 3.5 + Codestral)"
    elif has_large3 and has_codestral:
        t = "Standard+ (Large 3 + Codestral)"
    elif has_large3:
        t = "Standard (Large 3)"
    elif has_medium35:
        t = "Mid-tier (Medium 3.5)"
    elif has_medium31:
        t = "Mid-tier (Medium 3.1)"
    else:
        t = "Basic"
    print_field("Estimated Tier", colored(t, C.MAGENTA))

    feats = []
    if has_large3:
        feats.append("Large 3")
    if has_medium35:
        feats.append("Medium 3.5")
    elif has_medium31:
        feats.append("Medium 3.1")
    if small:
        feats.append("Small 4")
    if ministral:
        feats.append(f"Ministral ({len(ministral)})")
    if has_magistral:
        feats.append("Magistral Reasoning")
    if has_codestral:
        feats.append("Codestral")
    if has_devstral2:
        feats.append("Devstral 2")
    if has_voxtral:
        feats.append("Voxtral Audio")
    if ocr:
        feats.append("OCR")
    if embed:
        feats.append("Embeddings")
    if feats:
        print_field("Fitur", success(" | ".join(feats)))

    safe_print()
    cats = [
        ("Large", large),
        ("Medium", medium),
        ("Small", small),
        ("Ministral", ministral),
        ("Magistral (Reasoning)", magistral),
        ("Codestral", codestral),
        ("Devstral (Code Agent)", devstral),
        ("Voxtral (Audio)", voxtral),
        ("Pixtral (Vision)", pixtral),
        ("OCR", ocr),
        ("Embeddings", embed),
        ("Moderation", moder),
        ("Other", other),
    ]
    for name, ms in cats:
        if ms:
            safe_print(f"  {colored(name, C.YELLOW)} ({len(ms)}):")
            for m in ms:
                safe_print(f"    {colored(CH_ARR, C.GREEN)} {m}")
            safe_print()

    print_divider()


# ============================================================
# 9. xAI (GROK) CHECKER — May 2026
# ============================================================
XAI_2026_MODELS = {
    "chat": ["grok-4.3", "grok-4.3-fast", "grok-4-1", "grok-4-1-fast", "grok-3", "grok-3-fast"],
    "mini": ["grok-3-mini", "grok-3-mini-fast"],
    "image": ["grok-imagine-image-quality", "grok-imagine-image-pro"],
    "video": ["grok-imagine-video"],
    "embed": ["grok-embedding-v1"],
}


def check_xai(api_key):
    safe_print()
    print_divider()
    safe_print(header(f"  [{CH_DOT}] xAI / Grok — Checking API Key..."))
    safe_print(f"  Key: {dim(mask_key(api_key))}")
    print_divider()

    resp = api_request(
        "https://api.x.ai/v1/models",
        headers={"Authorization": f"Bearer {api_key}"},
    )

    if not resp["ok"]:
        sc = resp["status"]
        if sc == 401:
            print_status("xAI", "INVALID", "API key tidak valid.")
            print_field(
                "Error",
                error(resp["data"].get("error", {}).get("message", str(resp["data"]))),
            )
        elif sc == 403:
            print_status("xAI", "INVALID", "Akses ditolak.")
            print_field("Error", error(str(resp["data"])))
        elif sc == 429:
            print_status("xAI", "WARNING", "Rate limited.")
            print_field("Info", warn("Coba lagi nanti."))
        else:
            print_status("xAI", "INVALID", f"HTTP {sc}")
            print_field("Error", error(str(resp["data"])))
        return

    print_status("xAI", "VALID", "Key aktif.")
    print_rate_limits(resp["headers"])

    models_data = resp["data"].get("data", resp["data"]) if isinstance(resp["data"], dict) else resp["data"]
    if isinstance(models_data, dict):
        models_data = models_data.get("data", [])
    model_ids = sorted([m["id"] if isinstance(m, dict) else m for m in models_data])
    print_field("Total Model", success(str(len(model_ids))))

    # Categorize
    chat_m = [m for m in model_ids if "grok-4" in m or ("grok-3" in m and "mini" not in m)]
    mini_m = [m for m in model_ids if "mini" in m]
    image_m = [m for m in model_ids if "imagine" in m.lower() and "video" not in m.lower()]
    video_m = [m for m in model_ids if "video" in m.lower()]
    embed_m = [m for m in model_ids if "embed" in m.lower()]
    all_cats = chat_m + mini_m + image_m + video_m + embed_m
    other_m = [m for m in model_ids if m not in all_cats]

    # Features
    has_grok43 = any("grok-4.3" in m for m in model_ids)
    has_grok41 = any("grok-4-1" in m or "grok-4.1" in m for m in model_ids)
    has_grok4 = any("grok-4" in m for m in model_ids)
    has_grok3 = any("grok-3" in m for m in model_ids)
    has_imagine = bool(image_m)
    has_video = bool(video_m)

    feats = []
    if has_grok43:
        feats.append("Grok 4.3 (Latest)")
    elif has_grok41:
        feats.append("Grok 4.1")
    elif has_grok4:
        feats.append("Grok 4")
    if has_grok3:
        feats.append("Grok 3")
    if mini_m:
        feats.append("Grok Mini")
    if has_imagine:
        feats.append("Grok Imagine (Image)")
    if has_video:
        feats.append("Grok Imagine (Video)")
    if embed_m:
        feats.append("Embeddings")
    if feats:
        print_field("Fitur", success(" | ".join(feats)))

    # Tier detection
    if has_grok43 and has_imagine:
        t = "Premium (Grok 4.3 + Imagine)"
    elif has_grok43:
        t = "Standard (Grok 4.3)"
    elif has_grok4:
        t = "Standard (Grok 4)"
    elif has_grok3:
        t = "Basic (Grok 3)"
    else:
        t = "Basic"
    print_field("Estimated Tier", colored(t, C.MAGENTA))

    safe_print()
    cats = [
        ("Chat (Grok 4.x / 3.x)", chat_m),
        ("Mini", mini_m),
        ("Image Generation", image_m),
        ("Video Generation", video_m),
        ("Embeddings", embed_m),
        ("Other", other_m),
    ]
    for name, ms in cats:
        if ms:
            safe_print(f"  {colored(name, C.YELLOW)} ({len(ms)}):")
            for m in ms[:10]:
                safe_print(f"    {colored(CH_ARR, C.GREEN)} {m}")
            if len(ms) > 10:
                safe_print(f"    {dim(f'... +{len(ms) - 10} lainnya')}")
            safe_print()

    print_divider()


# ============================================================
# 10. TOGETHER AI CHECKER — May 2026
# ============================================================
def check_together(api_key):
    safe_print()
    print_divider()
    safe_print(header(f"  [{CH_DOT}] Together AI — Checking API Key..."))
    safe_print(f"  Key: {dim(mask_key(api_key))}")
    print_divider()

    resp = api_request(
        "https://api.together.ai/v1/models",
        headers={"Authorization": f"Bearer {api_key}"},
    )

    if not resp["ok"]:
        sc = resp["status"]
        if sc == 401:
            print_status("Together", "INVALID", "API key tidak valid.")
            print_field(
                "Error",
                error(resp["data"].get("error", {}).get("message", str(resp["data"]))),
            )
        elif sc == 429:
            print_status("Together", "WARNING", "Rate limited.")
        else:
            print_status("Together", "INVALID", f"HTTP {sc}")
            print_field("Error", error(str(resp["data"])))
        return

    print_status("Together", "VALID", "Key aktif (Open Source Inference).")
    print_rate_limits(resp["headers"])

    models_data = resp["data"] if isinstance(resp["data"], list) else resp["data"].get("data", resp["data"])
    if not isinstance(models_data, list):
        models_data = []
    print_field("Total Model", success(str(len(models_data))))

    # Categorize by type
    chat_m, code_m, image_m, embed_m, moder_m, lang_m, other_m = [], [], [], [], [], [], []
    for m in models_data:
        mid = m.get("id", "") if isinstance(m, dict) else str(m)
        mtype = m.get("type", "") if isinstance(m, dict) else ""
        if mtype == "chat":
            chat_m.append(mid)
        elif mtype == "code":
            code_m.append(mid)
        elif mtype == "image":
            image_m.append(mid)
        elif mtype == "embedding":
            embed_m.append(mid)
        elif mtype == "moderation" or mtype == "rerank":
            moder_m.append(mid)
        elif mtype == "language":
            lang_m.append(mid)
        else:
            other_m.append(mid)

    # Count by org
    orgs = {}
    for m in models_data:
        mid = m.get("id", "") if isinstance(m, dict) else str(m)
        org = m.get("organization", mid.split("/")[0] if "/" in mid else "other") if isinstance(m, dict) else "other"
        orgs.setdefault(org, []).append(mid)

    feats = []
    if chat_m:
        feats.append(f"Chat ({len(chat_m)})")
    if code_m:
        feats.append(f"Code ({len(code_m)})")
    if image_m:
        feats.append(f"Image ({len(image_m)})")
    if embed_m:
        feats.append(f"Embedding ({len(embed_m)})")
    if lang_m:
        feats.append(f"Language ({len(lang_m)})")
    if feats:
        print_field("Fitur", success(" | ".join(feats)))

    print_field("Plan", colored("API Key Active — together.ai/settings", C.MAGENTA))

    safe_print()
    # Show notable models
    notable_orgs = ["meta-llama", "deepseek-ai", "moonshotai", "Qwen", "google", "mistralai", "nvidia"]
    shown = 0
    safe_print(f"  {colored('Notable Models', C.YELLOW)}:")
    for m in sorted(models_data, key=lambda x: x.get("id", "") if isinstance(x, dict) else ""):
        if not isinstance(m, dict):
            continue
        mid = m.get("id", "")
        org = m.get("organization", "")
        if org in notable_orgs or any(n in mid.lower() for n in ["llama", "deepseek", "kimi", "qwen", "gemma"]):
            ctx = m.get("context_length", "?")
            pr = m.get("pricing", {})
            inp = pr.get("input", "?") if isinstance(pr, dict) else "?"
            out = pr.get("output", "?") if isinstance(pr, dict) else "?"
            ctx_str = f"{ctx:,}" if isinstance(ctx, int) else str(ctx)
            safe_print(f"    {colored(CH_ARR, C.GREEN)} {mid}")
            safe_print(f"      Context: {ctx_str} | In: ${inp} | Out: ${out}")
            shown += 1
            if shown >= 15:
                break
    if shown == 0:
        for m in (models_data[:10] if models_data else []):
            mid = m.get("id", "?") if isinstance(m, dict) else str(m)
            safe_print(f"    {colored(CH_ARR, C.GREEN)} {mid}")

    # Show orgs
    sp = sorted(orgs.items(), key=lambda x: -len(x[1]))
    safe_print(f"\n  {colored('By Organization', C.YELLOW)} (top 10):")
    for org, pms in sp[:10]:
        safe_print(f"    {colored(CH_ARR, C.GREEN)} {colored(org, C.BOLD)}: {len(pms)} models")
    if len(sp) > 10:
        safe_print(f"    {dim(f'... +{len(sp) - 10} orgs lainnya')}")

    print_divider()


# ============================================================
# MAIN MENU
# ============================================================
def get_key_input(service_name, prefix_hint=""):
    hint = f" ({prefix_hint})" if prefix_hint else ""
    key = safe_input(f"\n  Masukkan {service_name} API Key{hint}: ").strip()
    if not key:
        safe_print(error(f"  {CH_CROSS} Key tidak boleh kosong!"))
        return None
    return key


def main():
    play_intro_animation()
    print_banner()

    while True:
        safe_print(f"""
  {colored("Pilih layanan:", C.BOLD)}

    {colored("1.", C.CYAN)} OpenAI       {dim("(GPT-5.5 / Codex / o3 / Sora 2 / TTS)")}
    {colored("2.", C.CYAN)} Gemini       {dim("(Gemini 2.5 Pro / Flash)")}
    {colored("3.", C.CYAN)} ElevenLabs   {dim("(TTS / Voice Clone)")}
    {colored("4.", C.CYAN)} Anthropic    {dim("(Claude Opus 4.7 / Sonnet 4.6 / Haiku 4.5)")}
    {colored("5.", C.CYAN)} DeepSeek     {dim("(V4 Flash 1M / V4 Pro + Balance)")}
    {colored("6.", C.CYAN)} OpenRouter   {dim("(300+ Models + Credits)")}
    {colored("7.", C.CYAN)} Groq         {dim("(GPT-OSS 120B / LLaMA 4 / Kimi K2)")}
    {colored("8.", C.CYAN)} Mistral AI   {dim("(Large 3 / Medium 3.5 / Devstral 2)")}
    {colored("9.", C.CYAN)} xAI / Grok   {dim("(Grok 4.3 / Imagine Image & Video)")}
    {colored("10.", C.CYAN)} Together AI  {dim("(200+ Open Source Models)")}
    {colored("11.", C.CYAN)} Cek Semua    {dim("(Input satu per satu, skip = Enter)")}
    {colored("0.", C.RED)} Keluar
""")

        choice = safe_input("  Pilih (0-11): ").strip()

        if choice == "0":
            safe_print(f"\n  {success(CH_CHECK + ' Terima kasih! Goodbye.')}\n")
            break
        elif choice == "1":
            key = get_key_input("OpenAI", "sk-...")
            if key:
                check_openai(key)
        elif choice == "2":
            key = get_key_input("Google Gemini", "AIza...")
            if key:
                check_gemini(key)
        elif choice == "3":
            key = get_key_input("ElevenLabs", "xi-...")
            if key:
                check_elevenlabs(key)
        elif choice == "4":
            key = get_key_input("Anthropic", "sk-ant-...")
            if key:
                check_anthropic(key)
        elif choice == "5":
            key = get_key_input("DeepSeek", "sk-...")
            if key:
                check_deepseek(key)
        elif choice == "6":
            key = get_key_input("OpenRouter", "sk-or-...")
            if key:
                check_openrouter(key)
        elif choice == "7":
            key = get_key_input("Groq", "gsk_...")
            if key:
                check_groq(key)
        elif choice == "8":
            key = get_key_input("Mistral AI")
            if key:
                check_mistral(key)
        elif choice == "9":
            key = get_key_input("xAI / Grok", "xai-...")
            if key:
                check_xai(key)
        elif choice == "10":
            key = get_key_input("Together AI")
            if key:
                check_together(key)
        elif choice == "11":
            safe_print(f"\n  {header('=== CEK SEMUA API KEYS ===')}")
            safe_print(f"  {dim('(Kosongkan/Enter untuk skip)')}\n")

            services = [
                ("OpenAI", "sk-...", check_openai),
                ("Google Gemini", "AIza...", check_gemini),
                ("ElevenLabs", "xi-...", check_elevenlabs),
                ("Anthropic", "sk-ant-...", check_anthropic),
                ("DeepSeek", "sk-...", check_deepseek),
                ("OpenRouter", "sk-or-...", check_openrouter),
                ("Groq", "gsk_...", check_groq),
                ("Mistral AI", "", check_mistral),
                ("xAI / Grok", "xai-...", check_xai),
                ("Together AI", "", check_together),
            ]

            for svc_name, hint, checker in services:
                hint_str = f" ({hint})" if hint else ""
                key = safe_input(f"  {svc_name} API Key{hint_str}: ").strip()
                if key:
                    checker(key)
                else:
                    safe_print(f"  {dim(f'[{svc_name}] Skipped')}")
        else:
            safe_print(error(f"  {CH_CROSS} Pilihan tidak valid!"))

        safe_print()
        cont = (
            safe_input(f"  {colored('Cek key lain? (y/n): ', C.BOLD)}").strip().lower()
        )
        if cont != "y":
            safe_print(f"\n  {success(CH_CHECK + ' Terima kasih! Goodbye.')}\n")
            break


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.stdout.write("\033[?25h")  # restore cursor
        safe_print(f"\n\n  {warn('Interrupted. Goodbye!')}\n")
        sys.exit(0)
    except EOFError:
        sys.stdout.write("\033[?25h")
        safe_print(f"\n\n  {warn('Input closed. Goodbye!')}\n")
        sys.exit(0)
