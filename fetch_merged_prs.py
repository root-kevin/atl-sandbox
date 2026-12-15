#!/usr/bin/env python3
"""Fetch merged pull requests from the GitHub API and write them to CSV."""
import csv
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone

OWNER = sys.argv[1] if len(sys.argv) > 1 else "root-kevin"
REPO = sys.argv[2] if len(sys.argv) > 2 else "atl-sandbox"
OUTPUT = "merged_prs.csv"
TOKEN = os.environ.get("GITHUB_TOKEN")

def api_get(url):
    req = urllib.request.Request(url)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "merged-pr-report")
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode("utf-8"))

def parse_time(value):
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)

def human_duration(seconds):
    seconds = int(seconds)
    hours, remainder = divmod(seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{hours}h {minutes}m {secs}s"

def main():
    rows = []
    page = 1
    while True:
        url = (f"https://api.github.com/repos/{OWNER}/{REPO}/pulls"
               f"?state=closed&per_page=100&page={page}")
        prs = api_get(url)
        if not prs:
            break
        for pr in prs:
            if not pr.get("merged_at"):
                continue
            detail = api_get(pr["url"])
            created = parse_time(detail["created_at"])
            merged = parse_time(detail["merged_at"])
            diff_seconds = (merged - created).total_seconds()
            author = detail.get("user") or {}
            merger = detail.get("merged_by") or {}
            rows.append({
                "pr_number": detail["number"],
                "title": detail["title"],
                "author": author.get("login", ""),
                "author_url": author.get("html_url", ""),
                "merged_by": merger.get("login", ""),
                "merged_by_url": merger.get("html_url", ""),
                "additions": detail.get("additions", ""),
                "deletions": detail.get("deletions", ""),
                "created_at": detail["created_at"],
                "merged_at": detail["merged_at"],
                "time_to_merge": human_duration(diff_seconds),
                "time_to_merge_seconds": int(diff_seconds),
            })
        page += 1

    fieldnames = ["pr_number", "title", "author", "author_url",
                  "merged_by", "merged_by_url", "additions", "deletions",
                  "created_at", "merged_at", "time_to_merge",
                  "time_to_merge_seconds"]
    with open(OUTPUT, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} merged PR(s) to {OUTPUT}")

if __name__ == "__main__":
    main()
