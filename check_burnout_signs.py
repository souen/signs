#!/usr/bin/env python3

import os

from git import Repo


def get_repo():
    repo_url = "https://git.entrouvert.org/entrouvert/passerelle.git"
    repo_dir = "passerelle"
    if not os.path.exists(repo_dir):
        print(f"Cloning '{repo_url}' into '{repo_dir}/'...")
        Repo.clone_from(repo_url, repo_dir)
        print("Cloned!")


def main():
    get_repo()


if __name__ == "__main__":
    main()
