#!/usr/bin/env python3

import os
from dataclasses import dataclass

import click
from slugify import slugify
from git import Repo
from tabulate import tabulate


DEFAULT_REPO_URL = "https://git.entrouvert.org/entrouvert/passerelle.git"
REPOS_DIR = "repos"
MIN_COMMITS = 10


def is_off_hours(dt):
    """Check if datetime instance`dt` is during weekend or after 8 AM or after 8 PM."""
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


def get_repo_dir(repo_url):
    # extract repo name: "https://example.org/user/passerelle.git" -> "passerelle"
    repo_name = repo_url.split("/")[-1].removesuffix(".git")
    return f"{REPOS_DIR}/{repo_name}"


def clone_repo(repo_url, repo_dir):
    """
    If `repo_dir` does not exist, clone `repo_url` into it.
    """
    if not os.path.exists(repo_dir):
        print(f"Cloning '{repo_url}' into '{repo_dir}/'...")
        Repo.clone_from(repo_url, repo_dir)
        print("Cloned!")


def extract_committers_stats(repo_dir, since, until, min_commits):
    """
    Given a `repo_dir` (a local git repo), extract a list of CommitterStat instances, sorted
    by rate.
    """
    repo = Repo(repo_dir)
    committers = {}
    for commit in repo.iter_commits("main", since=since, until=until):
        author_id = slugify(commit.author.name)
        if author_id not in committers:
            committers[author_id] = CommitterStat(name=commit.author.name)
        committers[author_id].total += 1
        if is_off_hours(commit.authored_datetime):
            committers[author_id].off_hours += 1
    # ignore occasional committers
    committers = [cs for cs in committers.values() if cs.total >= min_commits]
    # sort committers by off hours rate, higher first
    committers.sort(key=lambda x: x.rate, reverse=True)
    return committers


@click.command()
@click.option("--repo_url", type=str, default=DEFAULT_REPO_URL)
@click.option("--since", type=click.DateTime(formats=("%Y-%m-%d",)))
@click.option("--until", type=click.DateTime(formats=("%Y-%m-%d",)))
@click.option("--min-commits", type=int, default=MIN_COMMITS)
def main(repo_url, since, until, min_commits):
    repo_dir = get_repo_dir(repo_url)
    clone_repo(repo_url, repo_dir)
    committers = extract_committers_stats(repo_dir, since, until, min_commits)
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
