# API Checker

Universal API Key Checker — cek validitas API key untuk 10 provider AI populer langsung dari terminal. Updated May 2026.

![Python](https://img.shields.io/badge/Python-3.7%2B-blue)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux%20%7C%20Termux-green)
![Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen)
![License](https://img.shields.io/badge/License-MIT-green)

## Supported Providers

| # | Provider | Models & Detail |
|---|----------|-----------------|
| 1 | **OpenAI** | GPT-5.5 / 5.4 / Codex, o3/o4 Reasoning, GPT Image 2, Sora 2, Realtime 2, TTS, Whisper, Embeddings |
| 2 | **Google Gemini** | Gemini 2.5 Pro / Flash, 2.0, 1.5 + Quick Test |
| 3 | **ElevenLabs** | TTS, Voice Clone, character usage bar, voice list, TTS models |
| 4 | **Anthropic** | Claude Opus 4.7, Sonnet 4.6, Haiku 4.5 + legacy (Opus 4.6/4.5/4.1/4) |
| 5 | **DeepSeek** | V4 Flash (1M ctx), V4 Pro + balance (CNY/USD) |
| 6 | **OpenRouter** | 300+ models aggregator, credits, providers breakdown, pricing |
| 7 | **Groq** | GPT-OSS 120B/20B, LLaMA 4 Scout, Kimi K2, Qwen3, Whisper, Orpheus TTS |
| 8 | **Mistral AI** | Large 3, Medium 3.5, Small 4, Devstral 2, Magistral, Codestral, OCR 3, Voxtral TTS |
| 9 | **xAI / Grok** | Grok 4.3, Grok Imagine (Image & Video), Embeddings |
| 10 | **Together AI** | 200+ open source models (LLaMA, DeepSeek, Kimi, Qwen, Gemma, etc.) |
| 11 | **Cek Semua** | Input semua key sekaligus, skip dengan Enter |

## What It Shows

- API key validity (VALID / INVALID / WARNING)
- Plan/tier detection & estimation
- Available models — categorized by type
- Balance & credits (DeepSeek, OpenRouter, ElevenLabs)
- Features supported per key
- Quick test (Gemini, Anthropic)
- Rate limit headers

## Quick Start

```bash
# Clone
git clone https://github.com/madaldho/checker-API.git
cd checker-API

# Run (no install needed)
python3 api_checker.py
```

> **Windows**: gunakan `python api_checker.py` jika `python3` tidak tersedia.

## Cross-Platform Compatibility

| Platform | Status | Notes |
|----------|--------|-------|
| **macOS** | Tested | Intel & Apple Silicon, SSL auto-fix |
| **Windows 10/11** | Supported | CMD, PowerShell, Windows Terminal — ANSI color auto-enabled |
| **Linux** | Supported | Ubuntu, Debian, Fedora, Arch, etc. |
| **Termux (Android)** | Supported | SSL cert path auto-detected |

### Platform Features

- **Zero dependency** — hanya pakai library bawaan Python 3 (`urllib`, `json`, `ssl`)
- **Auto-detect color support** — ANSI on/off berdasarkan terminal capability
- **Unicode fallback** — box-drawing chars otomatis fallback di terminal tanpa Unicode
- **SSL auto-fix** — cari certificate di semua lokasi umum per OS, fallback graceful
- **Safe I/O** — handle encoding issues di Windows CMD

## Requirements

- **Python 3.7+** (tested up to 3.14)
- Internet connection
- No pip install needed

## Screenshots

```
  +============================================================+
  |               UNIVERSAL API KEY CHECKER 2026               |
  |  OpenAI | Gemini | ElevenLabs | Anthropic | DeepSeek       |
  |  OpenRouter | Groq | Mistral AI | xAI | Together AI       |
  +============================================================+
  Python 3.14.0 | Darwin 25.3.0 | Color: ON | Unicode: ON

  Pilih layanan:

    1.  OpenAI       (GPT-5.5 / Codex / o3 / Sora 2 / TTS)
    2.  Gemini       (Gemini 2.5 Pro / Flash)
    3.  ElevenLabs   (TTS / Voice Clone)
    4.  Anthropic    (Claude Opus 4.7 / Sonnet 4.6 / Haiku 4.5)
    5.  DeepSeek     (V4 Flash 1M / V4 Pro + Balance)
    6.  OpenRouter   (300+ Models + Credits)
    7.  Groq         (GPT-OSS 120B / LLaMA 4 / Kimi K2)
    8.  Mistral AI   (Large 3 / Medium 3.5 / Devstral 2)
    9.  xAI / Grok   (Grok 4.3 / Imagine Image & Video)
    10. Together AI  (200+ Open Source Models)
    11. Cek Semua    (Input satu per satu, skip = Enter)
    0.  Keluar
```

## Support the Developer

API Checker is free, open source, and built with love. If this tool helped you, consider supporting:

<a href="https://saweria.co/madaldho">
  <img src="https://img.shields.io/badge/Saweria-Support%20Developer-orange?style=for-the-badge&logo=data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0id2hpdGUiPjxwYXRoIGQ9Ik0yMSA4LjI1YzAtMi40ODUtMi4wOTktNC41LTQuNjg4LTQuNS0xLjkzNSAwLTMuNTk3IDEuMTI2LTQuMzEyIDIuNzMzLS43MTUtMS42MDctMi4zNzctMi43MzMtNC4zMTMtMi43MzNDNS4xIDMuNzUgMyA1Ljc2NSAzIDguMjVjMCA3LjIyIDkgMTIgOSAxMnM5LTQuNzggOS0xMloiLz48L3N2Zz4=" alt="Support via Saweria">
</a>

## Author

**Muhamad Ali Ridho** ([@madaldho](https://github.com/madaldho))

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
