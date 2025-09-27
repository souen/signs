#!/usr/bin/env python3

import os
from dataclasses import dataclass

from slugify import slugify
from git import Repo
from tabulate import tabulate


REPO_URL = "https://git.entrouvert.org/entrouvert/passerelle.git"
REPO_DIR = "passerelle"
MIN_COMMITS = 10
SINCE_DATE = "2025-01-01"
UNTIL_DATE = "2026-01-01"


def is_off_hours(dt):
    """Check if `dt` is during weekend or after 8 AM or after 8 PM."""
    # monday is 0, sunday is 6
    return dt.weekday() >= 5 or dt.hour < 8 or dt.hour >= 20


@dataclass
class CommitterStat:
    """Class for keeping track of a committer's statistics."""

    name: str
    off_hours: int = 0
    total: int = 0

    @property
    def rate(self):
        return (self.off_hours / self.total) * 100 if self.total else 0


def clone_repo(repo_url, repo_dir):
    """
    If `repo_dir` does not exist, clone `repo_url` into it.
    """
    if not os.path.exists(repo_dir):
        print(f"Cloning '{repo_url}' into '{repo_dir}/'...")
        Repo.clone_from(repo_url, repo_dir)
        print("Cloned!")


def extract_committers_stats(repo_dir):
    """
    Given a `repo_dir` (a local git repo), extract a list of CommitterStat instances, sorted
    by rate.
    """
    repo = Repo(repo_dir)
    committers = {}
    for commit in repo.iter_commits("main", since=SINCE_DATE, until=UNTIL_DATE):
        author_id = slugify(commit.author.name)
        if author_id not in committers:
            committers[author_id] = CommitterStat(name=commit.author.name)
        committers[author_id].total += 1
        if is_off_hours(commit.authored_datetime):
            committers[author_id].off_hours += 1
    # ignore occasional committers
    committers = [cs for cs in committers.values() if cs.total >= MIN_COMMITS]
    # sort committers by off hours rate, higher first
    committers.sort(key=lambda x: x.rate, reverse=True)
    return committers


def main():
    repo_url = REPO_URL
    repo_dir = REPO_DIR
    clone_repo(repo_url, repo_dir)
    committers = extract_committers_stats(repo_dir)
    data = [
        (
            f"{committer.name}",
            f"{committer.off_hours}/{committer.total}",
            f"{committer.rate:.1f}%",
        )
        for committer in committers
    ]
    print()
    print(tabulate(data, headers=("Name", "Commits: off hours/total", "Rate")))
    print()


if __name__ == "__main__":
    main()
