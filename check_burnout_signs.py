#!/usr/bin/env python3

import os
from collections import defaultdict

from slugify import slugify
from git import Repo


MIN_COMMITS = 10


def is_off_hours(dt):
    """Check if `dt` is during weekend or after 8 AM or after 8 PM."""
    # monday is 0, sunday is 6
    return dt.weekday() >= 5 or dt.hour < 8 or dt.hour >= 20


def get_repo(repo_url, repo_dir):
    if not os.path.exists(repo_dir):
        print(f"Cloning '{repo_url}' into '{repo_dir}/'...")
        Repo.clone_from(repo_url, repo_dir)
        print("Cloned!")


def extract_commits_stats(repo_dir):
    repo = Repo(repo_dir)
    stats = defaultdict(lambda: {"name": "", "off_hours": 0, "total": 0})
    for commit in repo.iter_commits("main"):
        author_id = slugify(commit.author.name)
        author_stats = stats[author_id]
        author_stats["name"] = commit.author.name
        author_stats["total"] += 1
        if is_off_hours(commit.authored_datetime):
            author_stats["off_hours"] += 1
    # ignore occasional committers
    stats = {k: v for (k, v) in stats.items() if v["total"] >= MIN_COMMITS}
    return stats


def main():
    repo_url = "https://git.entrouvert.org/entrouvert/passerelle.git"
    repo_dir = "passerelle"
    get_repo(repo_url, repo_dir)
    stats = extract_commits_stats(repo_dir)
    for k, v in stats.items():
        name, off_hours, total = v["name"], v["off_hours"], v["total"]
        rate = (off_hours / total) * 100
        print(f"{name} : {rate:.1f}% [{off_hours} / {total}]")


if __name__ == "__main__":
    main()
