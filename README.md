Test file
New Test Notes.

## Merged PR report

`fetch_merged_prs.py` fetches merged pull requests from the GitHub API
and writes `merged_prs.csv` with author, merger, additions, deletions,
PR creation and merge timestamps, and the time from creation to merge.

Usage: `python3 fetch_merged_prs.py [owner] [repo]`
(defaults to root-kevin/atl-sandbox; uses GITHUB_TOKEN if set)
