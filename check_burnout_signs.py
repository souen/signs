#!/usr/bin/env python3

import os
from collections import defaultdict

from slugify import slugify
from git import Repo


def get_repo(repo_url, repo_dir):
    if not os.path.exists(repo_dir):
        print(f"Cloning '{repo_url}' into '{repo_dir}/'...")
        Repo.clone_from(repo_url, repo_dir)
        print("Cloned!")


def extract_commits_stats(repo_dir):
    repo = Repo(repo_dir)
    stats = defaultdict(lambda: {"total": 0, "name": ""})
    for commit in repo.iter_commits("main"):
        author_id = slugify(commit.author.name)
        stats[author_id]["total"] += 1
        stats[author_id]["name"] = commit.author.name
    return stats


def main():
    repo_url = "https://git.entrouvert.org/entrouvert/passerelle.git"
    repo_dir = "passerelle"
    get_repo(repo_url, repo_dir)
    stats = extract_commits_stats(repo_dir)
    for k, v in stats.items():
        print(k, v["name"], v["total"])


if __name__ == "__main__":
    main()
