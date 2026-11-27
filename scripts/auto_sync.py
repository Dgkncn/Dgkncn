#!/usr/bin/env python3
"""
Silent Auto-Sync Watcher for Dgkncn/Dgkncn GitHub Profile.

Polls live GitHub REST API using the saved token in `scratch/github-token-config`.
Whenever any repository's stars, forks, description, or total repo count changes,
it regenerates the flagship SVG cards and pushes the updated SVGs to GitHub.
If counts have not changed since the last sync, it exits immediately (<0.5s) with zero commits.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import subprocess
import sys

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
STATE_FILE = SCRIPT_DIR / ".last_sync_state.json"
LOG_FILE = SCRIPT_DIR / ".auto_sync.log"
TOKEN_CONFIG_DIR = REPO_ROOT.parent / "github-token-config"

sys.path.insert(0, str(SCRIPT_DIR))
sys.path.insert(0, str(TOKEN_CONFIG_DIR))

import generate_assets  # noqa: E402
import github_auth  # noqa: E402


def compute_live_state(username: str, token: str) -> tuple[dict, dict, str]:
    raw = generate_assets.fetch_profile_data(username, token)
    summary = generate_assets.build_summary(raw, username)

    snapshot = {
        "username": summary["username"],
        "total_stars": summary["total_stars"],
        "total_forks": summary["total_forks"],
        "public_repos": summary["public_repos"],
        "featured": [
            {
                "name": r.get("name"),
                "stars": int(r.get("stargazers_count") or 0),
                "forks": int(r.get("forks_count") or 0),
                "language": r.get("language"),
                "description": r.get("description"),
            }
            for r in summary["featured_repos"]
        ],
    }
    digest = hashlib.sha256(
        json.dumps(snapshot, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()
    return raw, summary, digest


def sync_once(force: bool = False) -> bool:
    creds = github_auth.load_github_credentials()
    username = creds["username"]
    token = creds["token"]

    raw, summary, digest = compute_live_state(username, token)

    if not force and STATE_FILE.exists():
        try:
            prev = json.loads(STATE_FILE.read_text(encoding="utf-8"))
            if prev.get("digest") == digest:
                print(
                    f"[NO_CHANGE] @{username}: stars={summary['total_stars']}, "
                    f"forks={summary['total_forks']}, repos={summary['public_repos']}"
                )
                return False
        except Exception:
            pass

    # Regenerate all SVGs and README blocks using already-fetched raw payload
    assets_dir = REPO_ROOT / "assets"
    for suffix in ("light", "dark"):
        generate_assets.write_svg(
            assets_dir / f"banner-{suffix}.svg",
            generate_assets.render_banner_svg(summary),
        )
        generate_assets.write_svg(
            assets_dir / f"cta-x-{suffix}.svg",
            generate_assets.render_cta_x_svg(summary),
        )
        generate_assets.write_svg(
            assets_dir / f"cta-store-{suffix}.svg",
            generate_assets.render_cta_store_svg(),
        )
        for repo in summary["featured_repos"]:
            slug = generate_assets.slugify_repo(repo["name"])
            generate_assets.write_svg(
                assets_dir / f"project-{slug}-{suffix}.svg",
                generate_assets.render_project_card_svg(repo),
            )

    readme_path = REPO_ROOT / "README.md"
    if readme_path.exists():
        readme_text = readme_path.read_text(encoding="utf-8")
        projects_md = generate_assets.render_projects_markdown(summary["featured_repos"])
        readme_text = generate_assets.replace_block(readme_text, "PROJECTS", projects_md)
        readme_path.write_text(readme_text, encoding="utf-8", newline="\n")

    # Stage and commit if git working tree changed
    subprocess.run(["git", "add", "assets/", "README.md"], cwd=str(REPO_ROOT), check=True)
    diff_res = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=str(REPO_ROOT))
    if diff_res.returncode != 0:
        msg = (
            f"chore(stats): auto-sync live metrics "
            f"(stars={summary['total_stars']}, forks={summary['total_forks']})"
        )
        subprocess.run(["git", "commit", "-m", msg], cwd=str(REPO_ROOT), check=True)
        push_url = f"https://{username}:{token}@github.com/{username}/{username}.git"
        push_res = subprocess.run(
            ["git", "push", push_url, "main"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
        )
        if push_res.returncode != 0:
            err = push_res.stderr.replace(token, "***")
            raise RuntimeError(f"git push failed: {err}")
        print(
            f"[SYNCED_AND_PUSHED] @{username}: stars={summary['total_stars']}, "
            f"forks={summary['total_forks']}, repos={summary['public_repos']}"
        )
    else:
        print(
            f"[UP_TO_DATE] @{username}: stars={summary['total_stars']}, "
            f"forks={summary['total_forks']}, repos={summary['public_repos']}"
        )

    STATE_FILE.write_text(
        json.dumps(
            {
                "digest": digest,
                "total_stars": summary["total_stars"],
                "total_forks": summary["total_forks"],
                "public_repos": summary["public_repos"],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Auto-sync Dgkncn GitHub profile metrics.")
    parser.add_argument("--force", action="store_true", help="Force regenerate and push even if state digest matches")
    args = parser.parse_args()
    try:
        sync_once(force=args.force)
        return 0
    except Exception as exc:
        LOG_FILE.write_text(f"ERROR: {exc}\n", encoding="utf-8")
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
