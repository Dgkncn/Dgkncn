#!/usr/bin/env python3
"""
Generate grand flagship bright-theme GitHub Profile SVGs from live GitHub REST API data.
Zero third-party dependencies (Python 3.9+ stdlib only).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import unicodedata
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

FONT_SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif"
FONT_MONO = "'JetBrains Mono', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

LANG_COLORS: dict[str, str] = {
    "Python": "#2563eb",
    "JavaScript": "#f59e0b",
    "TypeScript": "#0284c7",
    "Batchfile": "#10b981",
    "Shell": "#10b981",
    "HTML": "#e34c26",
    "CSS": "#6366f1",
}


def github_get(url: str, token: str | None) -> Any:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "Dgkncn-Profile-Generator/3.0",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:300]
        raise RuntimeError(f"GitHub API HTTP {exc.code} for {url}: {body}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"GitHub API network error for {url}: {exc}") from exc


def fetch_profile_data(username: str, token: str | None) -> dict[str, Any]:
    user = github_get(f"https://api.github.com/users/{username}", token)
    repos = github_get(
        f"https://api.github.com/users/{username}/repos?per_page=100&type=owner&sort=updated",
        token,
    )
    if not isinstance(repos, list):
        raise RuntimeError("Unexpected repos payload from GitHub API")
    return {
        "fetched_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"),
        "user": user,
        "repos": repos,
    }


def char_visual_width(ch: str) -> int:
    return 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1


def wrap_visual_text(text: str, max_units: int, max_lines: int) -> list[str]:
    clean = " ".join((text or "").split())
    if not clean:
        return ["开源自动化与效率工具项目"]

    lines: list[str] = []
    current = ""
    current_units = 0
    idx = 0
    n = len(clean)

    while idx < n:
        ch = clean[idx]
        w = char_visual_width(ch)
        if current_units + w > max_units:
            if len(lines) == max_lines - 1:
                trimmed = current.rstrip()
                while trimmed and sum(char_visual_width(c) for c in trimmed) > max_units - 2:
                    trimmed = trimmed[:-1]
                lines.append(trimmed.rstrip() + "…")
                return lines

            break_pos = current.rfind(" ")
            if break_pos > len(current) // 2 and char_visual_width(ch) == 1 and ch != " ":
                head = current[:break_pos].rstrip()
                tail = current[break_pos + 1 :]
                lines.append(head)
                current = tail
                current_units = sum(char_visual_width(c) for c in current)
                continue

            lines.append(current.rstrip())
            current = ""
            current_units = 0
            if ch == " ":
                idx += 1
                continue

        if current == "" and ch == " ":
            idx += 1
            continue

        current += ch
        current_units += w
        idx += 1

    if current.strip():
        lines.append(current.strip())
    return lines[:max_lines]


def format_count(n: int) -> str:
    if n >= 10_000:
        return f"{n / 1000:.1f}k"
    return f"{n:,}"


def slugify_repo(name: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]+", "-", name).strip("-").lower()


def render_banner_svg(summary: dict[str, Any]) -> str:
    handle = escape(summary["username"])
    twitter = escape(summary["twitter"] or "zixunclub")
    total_stars = format_count(summary["total_stars"])
    total_forks = format_count(summary["total_forks"])
    public_repos = format_count(summary["public_repos"])

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="896" height="248" viewBox="0 0 896 248" role="img" aria-label="nnnnbbbplus Flagship Hero Banner">
  <defs>
    <filter id="hero-shadow" x="-3%" y="-4%" width="106%" height="112%">
      <feDropShadow dx="0" dy="6" stdDeviation="7" flood-color="#0f172a" flood-opacity="0.06" />
    </filter>
    <linearGradient id="hero-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ffffff" />
      <stop offset="55%" stop-color="#f8fbff" />
      <stop offset="100%" stop-color="#eef6ff" />
    </linearGradient>
    <linearGradient id="hero-top-bar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0284c7" />
      <stop offset="45%" stop-color="#2563eb" />
      <stop offset="100%" stop-color="#10b981" />
    </linearGradient>
    <linearGradient id="brand-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0f172a" />
      <stop offset="100%" stop-color="#1e3a8a" />
    </linearGradient>
    <radialGradient id="hero-aura-1" cx="85%" cy="20%" r="48%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.20" />
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="hero-aura-2" cx="15%" cy="95%" r="45%">
      <stop offset="0%" stop-color="#6366f1" stop-opacity="0.12" />
      <stop offset="100%" stop-color="#6366f1" stop-opacity="0" />
    </radialGradient>
    <pattern id="arch-grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M 32 0 L 0 0 0 32" fill="none" stroke="#0284c7" stroke-width="0.6" stroke-opacity="0.08" />
    </pattern>
    <clipPath id="hero-clip">
      <rect x="6" y="4" width="884" height="232" rx="22" />
    </clipPath>
  </defs>

  <rect x="6" y="4" width="884" height="232" rx="22" fill="#ffffff" filter="url(#hero-shadow)" />

  <g clip-path="url(#hero-clip)">
    <rect x="6" y="4" width="884" height="232" fill="url(#hero-bg)" />
    <rect x="6" y="4" width="884" height="232" fill="url(#arch-grid)" />
    <rect x="6" y="4" width="884" height="232" fill="url(#hero-aura-1)" />
    <rect x="6" y="4" width="884" height="232" fill="url(#hero-aura-2)" />
    <rect x="6" y="4" width="884" height="5" fill="url(#hero-top-bar)" />
    <!-- Subtle Giant Architectural Watermark -->
    <text x="510" y="218" fill="#0284c7" fill-opacity="0.045" font-family="{FONT_SANS}" font-size="96" font-weight="900" letter-spacing="-2">DGKNCN</text>
  </g>
  <rect x="6" y="4" width="884" height="232" rx="22" fill="none" stroke="#cbd5e1" stroke-width="1.3" />

  <!-- Top Crest Pill -->
  <rect x="42" y="32" width="268" height="28" rx="14" fill="#eff6ff" stroke="#93c5fd" stroke-width="1.1" />
  <circle cx="59" cy="46" r="4" fill="#0284c7" />
  <text x="72" y="50" fill="#1d4ed8" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="0.6">AI EXPLORER · OPEN-SOURCE BUILDER</text>

  <!-- Grand Display Headline -->
  <text x="42" y="112">
    <tspan fill="url(#brand-grad)" font-family="{FONT_SANS}" font-size="44" font-weight="900" letter-spacing="-1">nnnnbbbplus</tspan>
    <tspan dx="14" fill="#64748b" font-family="{FONT_MONO}" font-size="15" font-weight="600">@{handle} · Doğukan CAN</tspan>
  </text>

  <!-- Confident Tagline -->
  <text x="42" y="148" fill="#1e293b" font-family="{FONT_SANS}" font-size="15.5" font-weight="600">一个 AI 重度试用者  ·  专注 AI 智能体工作流与自动化效率工具</text>

  <!-- Bottom Identity Badges -->
  <rect x="42" y="174" width="218" height="34" rx="10" fill="#0284c7" />
  <text x="151" y="196" text-anchor="middle" fill="#ffffff" font-family="{FONT_SANS}" font-size="13" font-weight="700">𝕏  官方推特 @{twitter}  ↗</text>

  <rect x="272" y="174" width="224" height="34" rx="10" fill="#ecfdf5" stroke="#6ee7b7" stroke-width="1.2" />
  <text x="384" y="196" text-anchor="middle" fill="#047857" font-family="{FONT_SANS}" font-size="13" font-weight="700">✦  AI 商店 51xueai.org</text>

  <!-- Right Floating Glass Monolith (Metrics) -->
  <g transform="translate(548, 32)">
    <rect x="0" y="0" width="308" height="176" rx="18" fill="#ffffff" fill-opacity="0.92" stroke="#bae6fd" stroke-width="1.4" />
    <text x="24" y="29" fill="#0369a1" font-family="{FONT_MONO}" font-size="11" font-weight="800" letter-spacing="1">GITHUB LIVE IMPACT</text>
    <circle cx="272" cy="25" r="3.5" fill="#10b981" />
    <text x="262" y="29" text-anchor="end" fill="#059669" font-family="{FONT_MONO}" font-size="10.5" font-weight="700">VERIFIED</text>
    <line x1="24" y1="42" x2="284" y2="42" stroke="#e2e8f0" stroke-width="1" />

    <!-- 3 Grand KPI Columns -->
    <text x="58" y="92" text-anchor="middle" fill="#d97706" font-family="{FONT_MONO}" font-size="32" font-weight="900">{total_stars}</text>
    <text x="58" y="116" text-anchor="middle" fill="#64748b" font-family="{FONT_SANS}" font-size="12" font-weight="700">★ 累计标星</text>

    <line x1="108" y1="58" x2="108" y2="124" stroke="#f1f5f9" stroke-width="1.5" />

    <text x="156" y="92" text-anchor="middle" fill="#0284c7" font-family="{FONT_MONO}" font-size="32" font-weight="900">{total_forks}</text>
    <text x="156" y="116" text-anchor="middle" fill="#64748b" font-family="{FONT_SANS}" font-size="12" font-weight="700">开源 Forks</text>

    <line x1="206" y1="58" x2="206" y2="124" stroke="#f1f5f9" stroke-width="1.5" />

    <text x="252" y="92" text-anchor="middle" fill="#4f46e5" font-family="{FONT_MONO}" font-size="32" font-weight="900">{public_repos}</text>
    <text x="252" y="116" text-anchor="middle" fill="#64748b" font-family="{FONT_SANS}" font-size="12" font-weight="700">公开仓库</text>

    <rect x="20" y="136" width="268" height="26" rx="8" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1" />
    <text x="154" y="153" text-anchor="middle" fill="#475569" font-family="{FONT_MONO}" font-size="11" font-weight="600">Python · JavaScript · Browser / Mobile</text>
  </g>
</svg>
"""


def render_cta_x_svg(summary: dict[str, Any]) -> str:
    twitter = escape(summary["twitter"] or "zixunclub")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="896" height="132" viewBox="0 0 896 132" role="img" aria-label="关注官方推特 @{twitter}">
  <defs>
    <filter id="x-shadow" x="-3%" y="-6%" width="106%" height="118%">
      <feDropShadow dx="0" dy="5" stdDeviation="6" flood-color="#0284c7" flood-opacity="0.10" />
    </filter>
    <linearGradient id="x-banner-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#f0f9ff" />
      <stop offset="50%" stop-color="#e0f2fe" />
      <stop offset="100%" stop-color="#dbeafe" />
    </linearGradient>
    <linearGradient id="x-icon-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0284c7" />
      <stop offset="100%" stop-color="#1d4ed8" />
    </linearGradient>
    <linearGradient id="x-btn-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0284c7" />
      <stop offset="50%" stop-color="#2563eb" />
      <stop offset="100%" stop-color="#1d4ed8" />
    </linearGradient>
  </defs>

  <rect x="6" y="4" width="884" height="116" rx="20" fill="url(#x-banner-bg)" stroke="#38bdf8" stroke-width="1.6" filter="url(#x-shadow)" />

  <!-- Left Giant X Emblem -->
  <rect x="34" y="28" width="68" height="68" rx="18" fill="url(#x-icon-grad)" />
  <path transform="translate(51, 45) scale(1.42)" fill="#ffffff" d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z" />

  <!-- Center Grand Headline & Copy -->
  <text x="122" y="55" fill="#0f172a" font-family="{FONT_SANS}" font-size="23" font-weight="900" letter-spacing="-0.3">关注官方推特  ·  @{twitter}</text>
  <rect x="464" y="34" width="118" height="26" rx="13" fill="#0284c7" />
  <text x="523" y="51" text-anchor="middle" fill="#ffffff" font-family="{FONT_SANS}" font-size="12" font-weight="800">★ 关注走一波</text>

  <text x="122" y="86" fill="#1e3a8a" font-family="{FONT_SANS}" font-size="14" font-weight="600">大家来了都是朋友 · 第一时间分享前沿 AI 实测玩法、福利与开源工具动态</text>

  <!-- Right Giant High-Contrast CTA Button -->
  <rect x="638" y="34" width="222" height="56" rx="14" fill="url(#x-btn-grad)" />
  <text x="749" y="68" text-anchor="middle" fill="#ffffff" font-family="{FONT_SANS}" font-size="16" font-weight="800" letter-spacing="0.4">+ 立即关注 @{twitter} ↗</text>
</svg>
"""


def render_cta_store_svg() -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="896" height="236" viewBox="0 0 896 236" role="img" aria-label="AI 商店 51xueai.org">
  <defs>
    <filter id="store-shadow" x="-3%" y="-4%" width="106%" height="112%">
      <feDropShadow dx="0" dy="6" stdDeviation="7" flood-color="#059669" flood-opacity="0.08" />
    </filter>
    <linearGradient id="store-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ffffff" />
      <stop offset="55%" stop-color="#f2fdf9" />
      <stop offset="100%" stop-color="#ecfdf5" />
    </linearGradient>
    <linearGradient id="store-top-bar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#059669" />
      <stop offset="50%" stop-color="#10b981" />
      <stop offset="100%" stop-color="#f59e0b" />
    </linearGradient>
    <linearGradient id="store-btn" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#059669" />
      <stop offset="100%" stop-color="#0d9488" />
    </linearGradient>
    <clipPath id="store-clip">
      <rect x="6" y="4" width="884" height="220" rx="22" />
    </clipPath>
  </defs>

  <rect x="6" y="4" width="884" height="220" rx="22" fill="#ffffff" filter="url(#store-shadow)" />

  <g clip-path="url(#store-clip)">
    <rect x="6" y="4" width="884" height="220" fill="url(#store-bg)" />
    <rect x="6" y="4" width="884" height="5" fill="url(#store-top-bar)" />
  </g>
  <rect x="6" y="4" width="884" height="220" rx="22" fill="none" stroke="#6ee7b7" stroke-width="1.6" />

  <!-- Top Flagship Header Row -->
  <rect x="34" y="28" width="54" height="54" rx="15" fill="#059669" />
  <g transform="translate(47, 41) scale(1.55)" fill="none" stroke="#ffffff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
    <path d="M2 5.5L3.8 1.5h10.4L16 5.5" />
    <path d="M2 5.5v10a1.5 1.5 0 0 0 1.5 1.5h11A1.5 1.5 0 0 0 16 15.5v-10" />
    <path d="M2 5.5h14" />
    <path d="M6.2 9.5a2.8 2.8 0 0 0 5.6 0" />
  </g>

  <text x="104" y="52" fill="#0f172a" font-family="{FONT_SANS}" font-size="25" font-weight="900" letter-spacing="-0.4">AI 商店 · 51xueai.org</text>
  <rect x="406" y="30" width="204" height="27" rx="13.5" fill="#fef3c7" stroke="#f59e0b" stroke-width="1.2" />
  <text x="508" y="48" text-anchor="middle" fill="#b45309" font-family="{FONT_SANS}" font-size="12" font-weight="800">★ 欢迎各大中转站 · 批发商采购</text>

  <text x="104" y="78" fill="#047857" font-family="{FONT_SANS}" font-size="14" font-weight="700">主营 GPT · Claude · Gemini 成品号与代充服务，批发采购一站直达</text>

  <!-- Right Flagship Store CTA Button -->
  <rect x="638" y="28" width="222" height="54" rx="14" fill="url(#store-btn)" />
  <text x="749" y="61" text-anchor="middle" fill="#ffffff" font-family="{FONT_SANS}" font-size="16" font-weight="800" letter-spacing="0.4">进入 AI 商店  ↗</text>

  <!-- Bottom 3 Flagship Product Showcase Cards -->
  <!-- Card 1: GPT -->
  <g transform="translate(34, 102)">
    <rect x="0" y="0" width="262" height="98" rx="15" fill="#ffffff" stroke="#a7f3d0" stroke-width="1.3" />
    <rect x="18" y="16" width="76" height="23" rx="7" fill="#ecfdf5" />
    <text x="56" y="32" text-anchor="middle" fill="#059669" font-family="{FONT_MONO}" font-size="11.5" font-weight="800">OpenAI GPT</text>
    <text x="242" y="32" text-anchor="end" fill="#10b981" font-family="{FONT_SANS}" font-size="11.5" font-weight="700">● 稳定直发</text>
    <text x="18" y="62" fill="#0f172a" font-family="{FONT_SANS}" font-size="18" font-weight="800">GPT 成品号 · 代充</text>
    <text x="18" y="83" fill="#64748b" font-family="{FONT_SANS}" font-size="12.5" font-weight="500">ChatGPT Plus / Pro 独享号与代充</text>
  </g>

  <!-- Card 2: Claude -->
  <g transform="translate(317, 102)">
    <rect x="0" y="0" width="262" height="98" rx="15" fill="#ffffff" stroke="#fde68a" stroke-width="1.3" />
    <rect x="18" y="16" width="90" height="23" rx="7" fill="#fffbeb" />
    <text x="63" y="32" text-anchor="middle" fill="#d97706" font-family="{FONT_MONO}" font-size="11.5" font-weight="800">Anthropic</text>
    <text x="242" y="32" text-anchor="end" fill="#d97706" font-family="{FONT_SANS}" font-size="11.5" font-weight="700">● 稳定直发</text>
    <text x="18" y="62" fill="#0f172a" font-family="{FONT_SANS}" font-size="18" font-weight="800">Claude 成品号 · 代充</text>
    <text x="18" y="83" fill="#64748b" font-family="{FONT_SANS}" font-size="12.5" font-weight="500">Claude Pro / Max 成品号与代充</text>
  </g>

  <!-- Card 3: Gemini -->
  <g transform="translate(598, 102)">
    <rect x="0" y="0" width="262" height="98" rx="15" fill="#ffffff" stroke="#bae6fd" stroke-width="1.3" />
    <rect x="18" y="16" width="90" height="23" rx="7" fill="#f0f9ff" />
    <text x="63" y="32" text-anchor="middle" fill="#0284c7" font-family="{FONT_MONO}" font-size="11.5" font-weight="800">Google AI</text>
    <text x="242" y="32" text-anchor="end" fill="#0284c7" font-family="{FONT_SANS}" font-size="11.5" font-weight="700">● 稳定直发</text>
    <text x="18" y="62" fill="#0f172a" font-family="{FONT_SANS}" font-size="18" font-weight="800">Gemini 成品号 · 代充</text>
    <text x="18" y="83" fill="#64748b" font-family="{FONT_SANS}" font-size="12.5" font-weight="500">Gemini Advanced 成品号与代充</text>
  </g>
</svg>
"""


def render_project_card_svg(repo: dict[str, Any]) -> str:
    name = str(repo.get("name", ""))
    desc = str(repo.get("description") or "")
    lang = repo.get("language") or "Automation"
    stars = int(repo.get("stargazers_count") or 0)
    forks = int(repo.get("forks_count") or 0)
    lang_color = LANG_COLORS.get(lang, "#0284c7")

    wrapped = wrap_visual_text(desc, max_units=48, max_lines=2)
    desc_nodes = []
    for idx, line in enumerate(wrapped):
        y = 74 + idx * 22
        desc_nodes.append(
            f'  <text x="30" y="{y}" fill="#475569" font-family="{FONT_SANS}" font-size="13" font-weight="500">{escape(line)}</text>'
        )

    if stars > 0:
        badge_node = (
            f'<rect x="334" y="21" width="76" height="26" rx="13" fill="#fffbeb" stroke="#fcd34d" stroke-width="1" />'
            f'<text x="372" y="38" text-anchor="middle" fill="#b45309" font-family="{FONT_MONO}" font-size="12.5" font-weight="800">★ {format_count(stars)}</text>'
        )
    else:
        badge_node = (
            f'<rect x="334" y="21" width="76" height="26" rx="13" fill="#f1f5f9" stroke="#cbd5e1" stroke-width="1" />'
            f'<text x="372" y="38" text-anchor="middle" fill="#475569" font-family="{FONT_SANS}" font-size="11.5" font-weight="700">开源项目</text>'
        )

    meta_left = f"{lang}  ·  {format_count(forks)} Forks" if forks > 0 else lang

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="438" height="154" viewBox="0 0 438 154" role="img" aria-label="{escape(name)}">
  <defs>
    <filter id="p-shadow-{slugify_repo(name)}" x="-3%" y="-5%" width="106%" height="114%">
      <feDropShadow dx="0" dy="4" stdDeviation="5" flood-color="#0f172a" flood-opacity="0.05" />
    </filter>
  </defs>

  <rect x="6" y="4" width="426" height="142" rx="18" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.3" filter="url(#p-shadow-{slugify_repo(name)})" />
  <rect x="6" y="26" width="5" height="98" rx="2.5" fill="{lang_color}" />

  <!-- Title & Star Pill -->
  <text x="30" y="40" fill="#0f172a" font-family="{FONT_MONO}" font-size="16.5" font-weight="800">{escape(name)}</text>
  {badge_node}

  <!-- Description -->
{chr(10).join(desc_nodes)}

  <!-- Footer -->
  <circle cx="35" cy="122" r="4.5" fill="{lang_color}" />
  <text x="47" y="126" fill="#64748b" font-family="{FONT_MONO}" font-size="12" font-weight="600">{escape(meta_left)}</text>
  <text x="410" y="126" text-anchor="end" fill="#0284c7" font-family="{FONT_SANS}" font-size="12.5" font-weight="700">访问仓库 ↗</text>
</svg>
"""


def build_summary(raw: dict[str, Any], username: str) -> dict[str, Any]:
    user = raw["user"]
    repos = raw["repos"]

    total_stars = sum(int(r.get("stargazers_count") or 0) for r in repos)
    total_forks = sum(int(r.get("forks_count") or 0) for r in repos)
    public_repos = int(user.get("public_repos") or len(repos))
    followers = int(user.get("followers") or 0)
    twitter = user.get("twitter_username") or "zixunclub"

    original_repos = [
        r
        for r in repos
        if not r.get("fork") and str(r.get("name", "")).lower() != username.lower()
    ]
    featured_repos = sorted(
        original_repos,
        key=lambda r: (
            int(r.get("stargazers_count") or 0),
            int(r.get("forks_count") or 0),
            str(r.get("updated_at") or ""),
        ),
        reverse=True,
    )[:4]

    return {
        "username": user.get("login") or username,
        "twitter": twitter,
        "total_stars": total_stars,
        "total_forks": total_forks,
        "public_repos": public_repos,
        "followers": followers,
        "featured_repos": featured_repos,
    }


def render_projects_markdown(featured_repos: list[dict[str, Any]]) -> str:
    rows: list[str] = []
    for i in range(0, len(featured_repos), 2):
        pair = featured_repos[i : i + 2]
        items: list[str] = []
        for repo in pair:
            name = repo["name"]
            slug = slugify_repo(name)
            url = repo["html_url"]
            items.append(
                f'  <a href="{url}">\n'
                f'    <img alt="{escape(name)}" src="./assets/project-{slug}-light.svg" width="49%" />\n'
                f'  </a>'
            )
        rows.append('<p align="center">\n' + "\n  &nbsp;\n".join(items) + "\n</p>")
    return "\n\n".join(rows)


def replace_block(content: str, marker: str, replacement: str) -> str:
    start_tag = f"<!-- {marker}:START -->"
    end_tag = f"<!-- {marker}:END -->"
    pattern = re.compile(
        re.escape(start_tag) + r".*?" + re.escape(end_tag),
        re.DOTALL,
    )
    if not pattern.search(content):
        return content
    new_block = f"{start_tag}\n{replacement}\n{end_tag}" if replacement else f"{start_tag}\n{end_tag}"
    return pattern.sub(lambda _: new_block, content, count=1)


def validate_svg_xml(svg_text: str, path: Path) -> None:
    try:
        root = ET.fromstring(svg_text)
    except ET.ParseError as exc:
        raise RuntimeError(f"Generated invalid SVG XML for {path}: {exc}") from exc
    if not root.tag.endswith("svg"):
        raise RuntimeError(f"Root tag is not <svg> in {path}: {root.tag}")


def write_svg(path: Path, svg_text: str) -> None:
    validate_svg_xml(svg_text, path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg_text, encoding="utf-8", newline="\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate grand flagship bright GitHub profile SVGs.")
    parser.add_argument("--username", default="Dgkncn", help="GitHub username (default: Dgkncn)")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent), help="Repository root directory")
    parser.add_argument("--input-json", default=None, help="Optional cached JSON fixture")
    args = parser.parse_args()

    root = Path(args.root)
    assets_dir = root / "assets"
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")

    if args.input_json:
        raw = json.loads(Path(args.input_json).read_text(encoding="utf-8"))
    else:
        raw = fetch_profile_data(args.username, token)

    summary = build_summary(raw, args.username)

    generated: list[Path] = []
    for suffix in ("light", "dark"):
        banner_path = assets_dir / f"banner-{suffix}.svg"
        write_svg(banner_path, render_banner_svg(summary))
        generated.append(banner_path)

        cta_x_path = assets_dir / f"cta-x-{suffix}.svg"
        write_svg(cta_x_path, render_cta_x_svg(summary))
        generated.append(cta_x_path)

        cta_store_path = assets_dir / f"cta-store-{suffix}.svg"
        write_svg(cta_store_path, render_cta_store_svg())
        generated.append(cta_store_path)

        for repo in summary["featured_repos"]:
            slug = slugify_repo(repo["name"])
            card_path = assets_dir / f"project-{slug}-{suffix}.svg"
            write_svg(card_path, render_project_card_svg(repo))
            generated.append(card_path)

    readme_path = root / "README.md"
    if readme_path.exists():
        readme_text = readme_path.read_text(encoding="utf-8")
        projects_md = render_projects_markdown(summary["featured_repos"])
        readme_text = replace_block(readme_text, "PROJECTS", projects_md)

        snake_light = assets_dir / "snake-light.svg"
        if snake_light.exists():
            snake_md = (
                '<p align="center">\n'
                '  <img alt="GitHub Contribution Snake" src="./assets/snake-light.svg" width="100%" />\n'
                "</p>"
            )
            readme_text = replace_block(readme_text, "SNAKE", snake_md)

        readme_path.write_text(readme_text, encoding="utf-8", newline="\n")

    print(
        f"Generated {len(generated)} flagship bright SVG files for @{summary['username']} "
        f"(stars={summary['total_stars']}, forks={summary['total_forks']}, repos={summary['public_repos']})."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
