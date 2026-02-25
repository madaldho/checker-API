#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=== UNIVERSAL API KEY CHECKER 2026 ===
Cek validitas API key untuk:
  1. OpenAI       (GPT-5.2 / o3 / o4 / DALL-E / Whisper / TTS)
  2. Google Gemini (Gemini 2.5 Pro / Flash)
  3. ElevenLabs   (TTS / Voice Clone)
  4. Anthropic     (Claude Opus 4 / Sonnet 4)
  5. DeepSeek     (V3.2 / R1 / Coder)
  6. OpenRouter   (300+ models aggregator)
  7. Groq         (LLaMA / Mixtral - Ultra Fast)
  8. Mistral AI   (Large / Codestral / Pixtral)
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
from datetime import datetime

# ============================================================
# CROSS-PLATFORM SETUP
# ============================================================
_PLATFORM = platform.system().lower()  # 'windows', 'linux', 'darwin'
_IS_WINDOWS = _PLATFORM == "windows"
_IS_ANDROID = hasattr(sys, "getandroidapilevel") or os.path.exists(
    "/data/data/com.termux"
)
_IS_MACOS = _PLATFORM == "darwin"


def _setup_windows_ansi():
    """Enable ANSI/VT100 escape codes on Windows 10+ CMD/PowerShell."""
    if not _IS_WINDOWS:
        return True
    try:
        import ctypes

        kernel32 = ctypes.windll.kernel32
        # STD_OUTPUT_HANDLE = -11
        handle = kernel32.GetStdHandle(-11)
        # Get current mode
        mode = ctypes.c_ulong()
        kernel32.GetConsoleMode(handle, ctypes.byref(mode))
        # ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004
        kernel32.SetConsoleMode(handle, mode.value | 0x0004)
        return True
    except Exception:
        return False


def _setup_windows_utf8():
    """Set Windows console to UTF-8 codepage."""
    if not _IS_WINDOWS:
        return
    try:
        import ctypes

        ctypes.windll.kernel32.SetConsoleOutputCP(65001)
        ctypes.windll.kernel32.SetConsoleCP(65001)
    except Exception:
        pass
    # Also set env for subprocess
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")


def _detect_color_support():
    """Detect if terminal supports ANSI colors."""
    # Force color off
    if os.environ.get("NO_COLOR"):
        return False
    # Force color on
    if os.environ.get("FORCE_COLOR"):
        return True
    # Dumb terminal
    if os.environ.get("TERM") == "dumb":
        return False
    # Not a TTY (piped output)
    if not hasattr(sys.stdout, "isatty") or not sys.stdout.isatty():
        return False
    # Windows: try enable VT100
    if _IS_WINDOWS:
        return _setup_windows_ansi()
    # Unix/Termux: always supports ANSI
    return True


# Setup
_setup_windows_utf8()
_USE_COLOR = _detect_color_support()


# Detect if terminal can handle Unicode box-drawing characters
def _detect_unicode_support():
    """Check if terminal supports Unicode (box-drawing, block chars)."""
    if os.environ.get("TERM_PROGRAM") in ("mintty", "iTerm.app", "vscode"):
        return True
    if _IS_ANDROID:  # Termux supports Unicode well
        return True
    if _IS_MACOS:
        return True
    if _IS_WINDOWS:
        # Windows Terminal supports Unicode, old CMD may not
        if os.environ.get("WT_SESSION"):  # Windows Terminal
            return True
        if os.environ.get("TERM_PROGRAM") == "vscode":
            return True
        # Try encoding check
        try:
            encoding = sys.stdout.encoding or ""
            if "utf" in encoding.lower():
                return True
        except Exception:
            pass
        return False
    # Linux: check encoding
    try:
        encoding = sys.stdout.encoding or ""
        if "utf" in encoding.lower():
            return True
    except Exception:
        pass
    # Check LANG
    lang = os.environ.get("LANG", "") + os.environ.get("LC_ALL", "")
    return "utf" in lang.lower()


_USE_UNICODE = _detect_unicode_support()


# ============================================================
# SSL FIX - works on ALL platforms
# ============================================================
def _get_ssl_context():
    """Buat SSL context yang works di semua OS."""
    # 1. Coba pakai certifi (pip install certifi)
    try:
        import certifi

        ctx = ssl.create_default_context(cafile=certifi.where())
        return ctx
    except ImportError:
        pass

    # 2. Coba cari cert file di lokasi yang umum per OS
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
            "/system/etc/security/cacerts-removed",
            "/etc/ssl/certs/ca-certificates.crt",
        ]
    elif _IS_WINDOWS:
        # Windows Python biasanya sudah handle SSL dengan baik
        # tapi kita coba beberapa lokasi umum
        cert_paths = []
        # Python's own cert bundle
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
        # Linux umum
        cert_paths = [
            "/etc/ssl/certs/ca-certificates.crt",
            "/etc/pki/tls/certs/ca-bundle.crt",
            "/etc/ssl/ca-bundle.pem",
            "/etc/pki/ca-trust/extracted/pem/tls-ca-bundle.pem",
            "/usr/local/share/certs/ca-root-nss.crt",  # FreeBSD
            "/etc/ssl/cert.pem",
        ]

    for cp in cert_paths:
        if os.path.exists(cp):
            try:
                ctx = ssl.create_default_context(cafile=cp)
                return ctx
            except Exception:
                continue

    # 3. Coba default context (works on most properly configured systems)
    try:
        ctx = ssl.create_default_context()
        return ctx
    except Exception:
        pass

    # 4. FALLBACK: disable SSL verify (last resort)
    _print_ssl_warning()
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return ctx


def _print_ssl_warning():
    """Print SSL warning - called before color system is fully ready."""
    print("")
    print("  [!] WARNING: SSL certificate tidak ditemukan.")
    print("      Menggunakan koneksi tanpa verifikasi SSL.")
    print("      Fix: pip3 install certifi")
    if _IS_MACOS:
        print("      Atau: /Applications/Python\\ 3.x/Install\\ Certificates.command")
    print("")


SSL_CTX = _get_ssl_context()


# ============================================================
# WARNA TERMINAL (dengan fallback no-color)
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
    else:
        RESET = BOLD = RED = GREEN = YELLOW = BLUE = ""
        MAGENTA = CYAN = WHITE = DIM = ""
        BG_GREEN = BG_RED = BG_YELLOW = ""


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
# UNICODE/ASCII CHARS (fallback for old terminals)
# ============================================================
if _USE_UNICODE:
    CH_TL = "\u2554"  # ╔
    CH_TR = "\u2557"  # ╗
    CH_BL = "\u255a"  # ╚
    CH_BR = "\u255d"  # ╝
    CH_H = "\u2550"  # ═
    CH_V = "\u2551"  # ║
    CH_DIV = "\u2500"  # ─
    CH_BLK = "\u2588"  # █
    CH_LBK = "\u2591"  # ░
    CH_ARR = ">"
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


# ============================================================
# HTTP HELPER
# ============================================================
def api_request(url, headers=None, method="GET", data=None, timeout=15):
    """HTTP request pakai SSL context yang sudah di-fix."""
    req = urllib.request.Request(url, method=method)
    if headers:
        for k, v in headers.items():
            req.add_header(k, v)
    if data:
        body = json.dumps(data).encode("utf-8")
        req.data = body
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
    """Print with encoding fallback for Windows."""
    try:
        print(text)
    except UnicodeEncodeError:
        # Fallback: replace unencodable chars
        if hasattr(text, "encode"):
            print(
                text.encode(sys.stdout.encoding or "ascii", errors="replace").decode(
                    sys.stdout.encoding or "ascii", errors="replace"
                )
            )
        else:
            print(str(text))


def print_banner():
    w = 60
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

    # Platform info
    plat_str = f"{platform.system()} {platform.release()}"
    if _IS_ANDROID:
        plat_str = "Android (Termux)"
    py_ver = f"Python {sys.version.split()[0]}"
    color_str = "Color: ON" if _USE_COLOR else "Color: OFF"
    uni_str = "Unicode: ON" if _USE_UNICODE else "Unicode: OFF"

    safe_print(dim(f"  {py_ver} | {plat_str} | {color_str} | {uni_str}"))
    safe_print("")


def print_divider():
    safe_print(dim(CH_DIV * 60))


def print_status(label, status, detail=""):
    if status == "VALID":
        tag = colored(f" VALID ", C.BOLD + C.WHITE + C.BG_GREEN)
    elif status == "INVALID":
        tag = colored(f" INVALID ", C.BOLD + C.WHITE + C.BG_RED)
    elif status == "WARNING":
        tag = colored(f" WARNING ", C.BOLD + C.WHITE + C.BG_YELLOW)
    else:
        tag = colored(f" {status} ", C.BOLD)
    safe_print(f"  [{label}] Status: {tag}")
    if detail:
        safe_print(f"  {dim('Detail:')} {detail}")


def print_field(label, value, indent=2):
    prefix = " " * indent
    safe_print(f"{prefix}{colored(label + ':', C.BOLD)} {value}")


def mask_key(key):
    if not key:
        return ""
    if len(key) <= 12:
        return key[:4] + "*" * (len(key) - 4)
    return key[:8] + "*" * (len(key) - 12) + key[-4:]


def safe_input(prompt):
    """Input with encoding fallback."""
    try:
        return input(prompt)
    except UnicodeDecodeError:
        # Fallback for terminals with weird encoding
        sys.stdout.write(prompt)
        sys.stdout.flush()
        return sys.stdin.readline().strip()
    except EOFError:
        return ""


# ============================================================
# 1. OPENAI CHECKER
# ============================================================
def check_openai(api_key):
    safe_print()
    print_divider()
    safe_print(header("  [OpenAI] Checking API Key..."))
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
            print_field("Error", warn(err.get("error", {}).get("message", str(err))))
        elif sc == 403:
            print_status("OpenAI", "WARNING", "Akses ditolak. Key mungkin restricted.")
            print_field("Error", warn(err.get("error", {}).get("message", str(err))))
        else:
            print_status("OpenAI", "INVALID", f"HTTP {sc}")
            print_field("Error", error(str(err)))
        return

    print_status("OpenAI", "VALID", "Key aktif (Akses Model OK).")
    models_data = resp["data"].get("data", [])
    model_ids = sorted([m["id"] for m in models_data])

    gpt = [m for m in model_ids if m.startswith(("gpt-", "chatgpt-"))]
    reasoning = [m for m in model_ids if m.startswith(("o1", "o3", "o4"))]
    dalle = [m for m in model_ids if "dall-e" in m]
    tts = [m for m in model_ids if m.startswith("tts")]
    whisper = [m for m in model_ids if "whisper" in m]
    embed = [m for m in model_ids if "embedding" in m]
    ft = [m for m in model_ids if ":ft-" in m or m.startswith("ft:")]
    moder = [m for m in model_ids if "moderation" in m]
    other = [
        m
        for m in model_ids
        if m not in (gpt + reasoning + dalle + tts + whisper + embed + ft + moder)
    ]

    print_field("Total Model", success(str(len(model_ids))))

    has_gpt5 = any("gpt-5" in m for m in model_ids)
    has_gpt4 = any("gpt-4" in m for m in model_ids)
    has_o3 = any(m.startswith("o3") for m in model_ids)
    has_o4 = any(m.startswith("o4") for m in model_ids)
    has_dalle3 = any("dall-e-3" in m for m in model_ids)
    has_realtime = any("realtime" in m for m in model_ids)

    tier = "Free"
    if has_gpt5 or has_o4:
        tier = "Tier 5 (Enterprise/Scale)"
    elif has_o3 and has_gpt4:
        tier = "Tier 3-4 (Production)"
    elif has_gpt4 and has_dalle3:
        tier = "Tier 2-3 (Standard)"
    elif has_gpt4:
        tier = "Tier 1-2 (Basic Paid)"
    elif any("gpt-3.5" in m or "gpt-4o-mini" in m for m in model_ids):
        tier = "Tier 1 (Starter)"
    print_field("Estimated Tier", colored(tier, C.MAGENTA))

    features = []
    if has_gpt5:
        features.append("GPT-5.x")
    if has_gpt4:
        features.append("GPT-4/4o")
    if has_o3:
        features.append("o3 Reasoning")
    if has_o4:
        features.append("o4 Reasoning")
    if has_dalle3:
        features.append("DALL-E 3")
    if has_realtime:
        features.append("Realtime API")
    if tts:
        features.append("TTS")
    if whisper:
        features.append("Whisper STT")
    if embed:
        features.append("Embeddings")
    if ft:
        features.append(f"Fine-tuned ({len(ft)})")
    if features:
        print_field("Fitur", success(" | ".join(features)))

    safe_print()
    cats = [
        ("GPT Models", gpt),
        ("Reasoning (o-series)", reasoning),
        ("DALL-E", dalle),
        ("TTS", tts),
        ("Whisper", whisper),
        ("Embeddings", embed),
        ("Moderation", moder),
        ("Fine-tuned", ft),
        ("Other", other),
    ]
    for name, ms in cats:
        if ms:
            safe_print(f"  {colored(name, C.YELLOW)} ({len(ms)}):")
            for m in ms[:15]:
                safe_print(f"    {colored(CH_ARR, C.GREEN)} {m}")
            if len(ms) > 15:
                safe_print(f"    {dim(f'... +{len(ms) - 15} lainnya')}")
            safe_print()

    print_divider()


# ============================================================
# 2. GOOGLE GEMINI CHECKER
# ============================================================
def check_gemini(api_key):
    safe_print()
    print_divider()
    safe_print(header("  [Google Gemini] Checking API Key..."))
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
            print_field("Error", error(err.get("error", {}).get("message", str(err))))
        elif sc == 403:
            print_status("Gemini", "INVALID", "API key tidak punya akses.")
            print_field("Error", error(err.get("error", {}).get("message", str(err))))
        else:
            print_status("Gemini", "INVALID", f"HTTP {sc}")
            print_field("Error", error(str(err)))
        return

    print_status("Gemini", "VALID", "Key aktif dan bisa akses Gemini API.")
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
    has_20_flash = any(
        "gemini-2.0" in m["name"] and "flash" in m["name"] for m in gemini_models
    )
    has_15 = any("gemini-1.5" in m["name"] for m in gemini_models)

    features = []
    if has_25_pro:
        features.append("Gemini 2.5 Pro")
    if has_25_flash:
        features.append("Gemini 2.5 Flash")
    if has_20_flash:
        features.append("Gemini 2.0 Flash")
    if has_15:
        features.append("Gemini 1.5")
    if embedding_models:
        features.append("Embeddings")
    if features:
        print_field("Fitur", success(" | ".join(features)))

    plan = (
        "Full Access (Free/Paid)"
        if has_25_pro
        else "Standard Access"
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
                f"      Token: In={m['input_limit']} Out={m['output_limit']} | Methods: {dim(ms_str)}"
            )
        safe_print()

    _pg("Gemini Models", gemini_models)
    _pg("Embedding Models", embedding_models)
    _pg("Other Models", other_models)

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
        safe_print(f"    {success('Berhasil!')} Model {test_model} berfungsi.")
    else:
        em = tr["data"].get("error", {}).get("message", "")
        safe_print(f"    {warn('Gagal.')} {dim(em[:80])}")

    print_divider()


# ============================================================
# 3. ELEVENLABS CHECKER
# ============================================================
def check_elevenlabs(api_key):
    safe_print()
    print_divider()
    safe_print(header("  [ElevenLabs] Checking API Key..."))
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
        pct = (cc / cl) * 100
        blen = 30
        filled = int(blen * cc / cl)
        bc = C.GREEN if pct < 70 else C.YELLOW if pct < 90 else C.RED
        bar = colored(CH_BLK * filled, bc) + dim(CH_LBK * (blen - filled))
        print_field("Char Usage", f"{cc:,}/{cl:,} ({pct:.1f}%)")
        safe_print(f"    [{bar}]")
    else:
        print_field("Char Usage", f"{cc:,}/unlimited")

    if nr > 0:
        try:
            print_field(
                "Next Reset", datetime.fromtimestamp(nr).strftime("%Y-%m-%d %H:%M")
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
# 4. ANTHROPIC (CLAUDE) CHECKER
# ============================================================
def check_anthropic(api_key):
    safe_print()
    print_divider()
    safe_print(header("  [Anthropic / Claude] Checking API Key..."))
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
    elif resp["status"] == 401:
        print_status("Anthropic", "INVALID", "API key tidak valid.")
        print_field(
            "Error",
            error(resp["data"].get("error", {}).get("message", str(resp["data"]))),
        )
        return
    elif resp["status"] == 403:
        print_status("Anthropic", "INVALID", "Akses ditolak.")
        print_field(
            "Error",
            error(resp["data"].get("error", {}).get("message", str(resp["data"]))),
        )
        return

    test_resp = api_request(
        "https://api.anthropic.com/v1/messages",
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        method="POST",
        data={
            "model": "claude-sonnet-4-20250514",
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
        elif sc == 529:
            print_status("Anthropic", "VALID", "Key valid. API overloaded.")
        elif sc == 400 and (
            "not found" in msg.lower() or "not available" in msg.lower()
        ):
            print_status("Anthropic", "VALID", "Key valid. Beberapa model restricted.")
        else:
            print_status("Anthropic", "INVALID", f"HTTP {sc}: {msg[:60]}")
        if not models_ok:
            return

    if test_resp["ok"] or models_ok:
        print_status("Anthropic", "VALID", "Key aktif (Akses Claude OK).")

    accessible = [m["id"] for m in models_available] if models_ok else []

    if not models_ok:
        safe_print(f"  {dim('Testing model access...')}")
        for model in [
            "claude-opus-4-20250514",
            "claude-sonnet-4-20250514",
            "claude-haiku-3-5-20241022",
            "claude-3-5-sonnet-20241022",
            "claude-3-opus-20240229",
            "claude-3-haiku-20240307",
        ]:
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

    has_opus4 = any("opus-4" in m for m in accessible)
    has_sonnet4 = any("sonnet-4" in m for m in accessible)
    has_opus3 = any("opus" in m and "3" in m for m in accessible)

    if has_opus4:
        t = "Scale/Enterprise (Opus 4)"
    elif has_sonnet4:
        t = "Build/Standard (Sonnet 4)"
    elif has_opus3:
        t = "Standard (Opus 3)"
    else:
        t = "Basic (Haiku/Sonnet)"
    print_field("Estimated Tier", colored(t, C.MAGENTA))

    feats = []
    if has_opus4:
        feats.append("Claude Opus 4")
    if has_sonnet4:
        feats.append("Claude Sonnet 4")
    if has_opus3:
        feats.append("Claude 3 Opus")
    if any("haiku" in m for m in accessible):
        feats.append("Claude Haiku")
    if feats:
        print_field("Fitur", success(" | ".join(feats)))

    safe_print()
    if models_ok and models_available:
        safe_print(f"  {colored('Models (API)', C.YELLOW)} ({len(models_available)}):")
        for m in models_available:
            c = m["created"][:10] if m["created"] else "?"
            disp = m["display"]
            safe_print(
                f"    {colored(CH_ARR, C.GREEN)} {colored(m['id'], C.BOLD)} {dim(f'({disp}) {c}')}"
            )
    elif accessible:
        safe_print(f"  {colored('Models Accessible', C.YELLOW)} ({len(accessible)}):")
        for m in accessible:
            safe_print(f"    {colored(CH_ARR, C.GREEN)} {m}")

    if test_resp["ok"]:
        usage = test_resp["data"].get("usage", {})
        mu = test_resp["data"].get("model", "?")
        safe_print(f"\n  {colored('Quick Test:', C.YELLOW)} {success('Berhasil!')}")
        print_field("Model", mu)
        if usage:
            print_field(
                "Tokens",
                f"In: {usage.get('input_tokens', '?')} | Out: {usage.get('output_tokens', '?')}",
            )

    print_divider()


# ============================================================
# 5. DEEPSEEK CHECKER
# ============================================================
def check_deepseek(api_key):
    safe_print()
    print_divider()
    safe_print(header("  [DeepSeek] Checking API Key..."))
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
        else:
            print_status("DeepSeek", "INVALID", f"HTTP {sc}")
            print_field("Error", error(str(resp["data"])))
        return

    print_status("DeepSeek", "VALID", "Key aktif (Akses Model OK).")

    models_data = resp["data"].get("data", [])
    model_ids = sorted([m["id"] for m in models_data])
    print_field("Total Model", success(str(len(model_ids))))

    chat_m = [m for m in model_ids if "chat" in m.lower()]
    reason_m = [m for m in model_ids if "reasoner" in m.lower() or "r1" in m.lower()]
    coder_m = [m for m in model_ids if "coder" in m.lower()]
    other_m = [m for m in model_ids if m not in (chat_m + reason_m + coder_m)]

    feats = []
    if chat_m:
        feats.append("DeepSeek Chat (V3.2)")
    if reason_m:
        feats.append("DeepSeek Reasoner (R1)")
    if coder_m:
        feats.append("DeepSeek Coder")
    if feats:
        print_field("Fitur", success(" | ".join(feats)))

    # Balance
    bal = api_request(
        "https://api.deepseek.com/user/balance",
        headers={"Authorization": f"Bearer {api_key}"},
    )

    if bal["ok"]:
        bd = bal["data"]
        avail = bd.get("is_available", False)
        print_field("Balance OK", success("Yes") if avail else error("No (habis)"))

        for bi in bd.get("balance_infos", []):
            cur = bi.get("currency", "?")
            tot = bi.get("total_balance", "0")
            grt = bi.get("granted_balance", "0")
            top = bi.get("topped_up_balance", "0")
            print_field(
                f"Balance ({cur})",
                f"Total: {colored(tot, C.GREEN)} | Granted: {grt} | Top-up: {top}",
            )

        topped = sum(
            float(bi.get("topped_up_balance", "0"))
            for bi in bd.get("balance_infos", [])
        )
        total = sum(
            float(bi.get("total_balance", "0")) for bi in bd.get("balance_infos", [])
        )

        if topped > 0:
            plan = "Paid (Topped-up)"
        elif total > 0:
            plan = "Free Trial (Granted)"
        else:
            plan = "Free (No Balance)"
        print_field("Plan", colored(plan, C.MAGENTA))

    safe_print()
    cats = [
        ("Chat", chat_m),
        ("Reasoner", reason_m),
        ("Coder", coder_m),
        ("Other", other_m),
    ]
    for name, ms in cats:
        if ms:
            safe_print(f"  {colored(name, C.YELLOW)} ({len(ms)}):")
            for m in ms:
                orig = next((x for x in models_data if x["id"] == m), {})
                ow = orig.get("owned_by", "deepseek")
                safe_print(f"    {colored(CH_ARR, C.GREEN)} {m} {dim(f'[{ow}]')}")
            safe_print()

    print_divider()


# ============================================================
# 6. OPENROUTER CHECKER
# ============================================================
def check_openrouter(api_key):
    safe_print()
    print_divider()
    safe_print(header("  [OpenRouter] Checking API Key..."))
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
            c = C.GREEN if rem > 0 else C.RED
            print_field("Remaining", colored(f"${rem:.4f}", c))
    else:
        if isinstance(usage_val, (int, float)):
            print_field("Usage", f"${usage_val:.4f}")

    if is_free:
        plan = "Free Tier"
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
                    f"      Context: {ctx} | Prompt: ${pr.get('prompt', '?')} | Completion: ${pr.get('completion', '?')}"
                )
                shown += 1
                if shown >= 20:
                    break
        if shown == 0:
            for m in models[:10]:
                safe_print(f"    {colored(CH_ARR, C.GREEN)} {m.get('id', '?')}")

    print_divider()


# ============================================================
# 7. GROQ CHECKER
# ============================================================
def check_groq(api_key):
    safe_print()
    print_divider()
    safe_print(header("  [Groq] Checking API Key..."))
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

    models_data = resp["data"].get("data", [])
    model_ids = sorted([m["id"] for m in models_data])
    print_field("Total Model", success(str(len(model_ids))))

    llama = [m for m in model_ids if "llama" in m.lower()]
    mixtral = [m for m in model_ids if "mixtral" in m.lower() or "mistral" in m.lower()]
    gemma = [m for m in model_ids if "gemma" in m.lower()]
    whisper = [m for m in model_ids if "whisper" in m.lower()]
    ds = [m for m in model_ids if "deepseek" in m.lower()]
    other = [m for m in model_ids if m not in (llama + mixtral + gemma + whisper + ds)]

    feats = []
    if llama:
        feats.append(f"LLaMA ({len(llama)})")
    if mixtral:
        feats.append(f"Mixtral ({len(mixtral)})")
    if gemma:
        feats.append(f"Gemma ({len(gemma)})")
    if ds:
        feats.append(f"DeepSeek ({len(ds)})")
    if whisper:
        feats.append("Whisper STT")
    if feats:
        print_field("Fitur", success(" | ".join(feats)))
    print_field("Plan", colored("Free (Rate Limited)", C.MAGENTA))

    safe_print()
    cats = [
        ("LLaMA", llama),
        ("Mixtral/Mistral", mixtral),
        ("Gemma", gemma),
        ("DeepSeek", ds),
        ("Whisper", whisper),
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
# 8. MISTRAL AI CHECKER
# ============================================================
def check_mistral(api_key):
    safe_print()
    print_divider()
    safe_print(header("  [Mistral AI] Checking API Key..."))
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

    large = [m for m in model_ids if "large" in m.lower()]
    medium = [m for m in model_ids if "medium" in m.lower()]
    small = [m for m in model_ids if "small" in m.lower()]
    codestral = [m for m in model_ids if "codestral" in m.lower()]
    pixtral = [m for m in model_ids if "pixtral" in m.lower()]
    embed = [m for m in model_ids if "embed" in m.lower()]
    moder = [m for m in model_ids if "moderation" in m.lower()]
    other = [
        m
        for m in model_ids
        if m not in (large + medium + small + codestral + pixtral + embed + moder)
    ]

    if large and codestral:
        t = "Premium (Full Access)"
    elif large:
        t = "Standard"
    else:
        t = "Basic"
    print_field("Estimated Tier", colored(t, C.MAGENTA))

    feats = []
    if large:
        feats.append("Mistral Large")
    if small:
        feats.append("Mistral Small")
    if codestral:
        feats.append("Codestral")
    if pixtral:
        feats.append("Pixtral")
    if embed:
        feats.append("Embeddings")
    if feats:
        print_field("Fitur", success(" | ".join(feats)))

    safe_print()
    cats = [
        ("Large", large),
        ("Medium", medium),
        ("Small", small),
        ("Codestral", codestral),
        ("Pixtral", pixtral),
        ("Embeddings", embed),
        ("Moderation", moder),
        ("Other", other),
    ]
    for name, ms in cats:
        if ms:
            safe_print(f"  {colored(name, C.YELLOW)} ({len(ms)}):")
            for m in ms:
                orig = next((x for x in models_data if x["id"] == m), {})
                ow = orig.get("owned_by", "?")
                safe_print(f"    {colored(CH_ARR, C.GREEN)} {m} {dim(f'[{ow}]')}")
            safe_print()

    print_divider()


# ============================================================
# MAIN MENU
# ============================================================
def get_key_input(service_name, prefix_hint=""):
    hint = f" ({prefix_hint})" if prefix_hint else ""
    key = safe_input(f"\n  Masukkan {service_name} API Key{hint}: ").strip()
    if not key:
        safe_print(error("  Key tidak boleh kosong!"))
        return None
    return key


def clear_screen():
    """Cross-platform clear screen."""
    if _IS_WINDOWS:
        os.system("cls")
    else:
        os.system("clear")


def main():
    # Optional: clear screen on start
    # clear_screen()
    print_banner()

    while True:
        safe_print(f"""
  {colored("Pilih layanan:", C.BOLD)}

    {colored("1.", C.CYAN)} OpenAI       (GPT-5 / o3 / DALL-E / TTS)
    {colored("2.", C.CYAN)} Gemini       (Gemini 2.5 Pro / Flash)
    {colored("3.", C.CYAN)} ElevenLabs   (TTS / Voice Clone)
    {colored("4.", C.CYAN)} Anthropic    (Claude Opus 4 / Sonnet 4)
    {colored("5.", C.CYAN)} DeepSeek     (V3.2 / R1 Reasoner)
    {colored("6.", C.CYAN)} OpenRouter   (300+ Models Aggregator)
    {colored("7.", C.CYAN)} Groq         (LLaMA / Mixtral - Ultra Fast)
    {colored("8.", C.CYAN)} Mistral AI   (Large / Codestral / Pixtral)
    {colored("9.", C.CYAN)} Cek Semua    (Input satu per satu)
    {colored("0.", C.RED)} Keluar
""")

        choice = safe_input("  Pilih (0-9): ").strip()

        if choice == "0":
            safe_print(f"\n  {success('Terima kasih! Goodbye.')}\n")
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
            safe_print(f"\n  {header('=== CEK SEMUA API KEYS ===')}")
            safe_print(f"  {dim('(Kosongkan/enter untuk skip)')}\n")

            services = [
                ("OpenAI", "sk-...", check_openai),
                ("Google Gemini", "AIza...", check_gemini),
                ("ElevenLabs", "xi-...", check_elevenlabs),
                ("Anthropic", "sk-ant-...", check_anthropic),
                ("DeepSeek", "sk-...", check_deepseek),
                ("OpenRouter", "sk-or-...", check_openrouter),
                ("Groq", "gsk_...", check_groq),
                ("Mistral AI", "", check_mistral),
            ]

            for svc_name, hint, checker in services:
                hint_str = f" ({hint})" if hint else ""
                key = safe_input(f"  {svc_name} API Key{hint_str}: ").strip()
                if key:
                    checker(key)
                else:
                    safe_print(f"  {dim(f'[{svc_name}] Skipped')}")
        else:
            safe_print(error("  Pilihan tidak valid!"))

        safe_print()
        cont = (
            safe_input(f"  {colored('Cek key lain? (y/n): ', C.BOLD)}").strip().lower()
        )
        if cont != "y":
            safe_print(f"\n  {success('Terima kasih! Goodbye.')}\n")
            break


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        safe_print(f"\n\n  {warn('Interrupted. Goodbye!')}\n")
        sys.exit(0)
    except EOFError:
        safe_print(f"\n\n  {warn('Input closed. Goodbye!')}\n")
        sys.exit(0)
