#!/usr/bin/env python3

from pathlib import Path
from dataclasses import dataclass

import click
import plotext as plt
from slugify import slugify
from git import Repo
from tabulate import tabulate


DEFAULT_REPO_URL = "https://git.entrouvert.org/entrouvert/passerelle.git"
REPOS_DIR = "repos"
MIN_COMMITS = 10


def is_off_hours(dt):
    """Check if datetime instance`dt` is during weekend or before 8 AM or after 8 PM."""
    # monday is 0, sunday is 6
    return dt.weekday() >= 5 or dt.hour < 8 or dt.hour >= 20


@dataclass
class CommitterStat:
    """Class for keeping track of a committer's statistics."""

    name: str
    days: list
    hours: list
    off_hours: int = 0
    total: int = 0

    @property
    def rate(self):
        return (self.off_hours / self.total) * 100 if self.total else 0


def get_repo_dir(repo_url):
    """Given a git repository's URL, build a path to local directory."""
    # extract repo name: "https://example.org/user/passerelle.git" -> "passerelle"
    repo_name = Path(repo_url).name.removesuffix(".git")
    return f"{REPOS_DIR}/{repo_name}"


def clone_repo(repo_url, repo_dir):
    """
    Clone git repository in local directory, unless it already exists.
    """
    if not Path(repo_dir).exists():
        print(f"Cloning '{repo_url}' into '{repo_dir}/'...")
        Repo.clone_from(repo_url, repo_dir)
        print("Cloned!")


def extract_committers_stats(repo_dir, since, until):
    """
    Given a local git repo `repo_dir`, extract a list of CommitterStat instances.
    """
    repo = Repo(repo_dir)
    committers = {}
    for commit in repo.iter_commits(repo.active_branch, since=since, until=until):
        author_id = slugify(commit.author.name)
        if author_id not in committers:
            committers[author_id] = CommitterStat(name=commit.author.name, days=[], hours=[])
        committers[author_id].total += 1
        dt = commit.authored_datetime
        committers[author_id].days.append(dt.strftime("%d/%m/%Y"))
        committers[author_id].hours.append(dt.hour + dt.minute / 60)

        if is_off_hours(commit.authored_datetime):
            committers[author_id].off_hours += 1
    return committers.values()


@click.command()
@click.option("--repo-url", type=str, default=DEFAULT_REPO_URL)
@click.option("--since", type=click.DateTime(formats=("%Y-%m-%d",)))
@click.option("--until", type=click.DateTime(formats=("%Y-%m-%d",)))
@click.option("--min-commits", type=int, default=MIN_COMMITS)
def main(repo_url, since, until, min_commits):
    repo_dir = get_repo_dir(repo_url)
    clone_repo(repo_url, repo_dir)
    committers = extract_committers_stats(repo_dir, since, until)
    # ignore occasional committers
    committers = [cs for cs in committers if cs.total >= min_commits]
    # sort committers by off hours rate, higher first
    committers.sort(key=lambda x: x.rate, reverse=True)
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

    # more graphic display
    for committer in committers:
        plt.scatter(committer.days, committer.hours, marker="dot")
        plt.title(f"Commits de {committer.name}")
        plt.xlabel("Date")
        plt.ylabel("Heure")
        plt.ylim(0, 24)
        plt.hline(8, color="red")
        plt.hline(20, color="red")
        plt.show()
        plt.clf()


if __name__ == "__main__":
    main()
