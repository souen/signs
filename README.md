# Signs

Signs provides a python script that intends to look for possible burnout signs among a git project's committers.

The command analyzes the times of day when commits are made and displays, for each author, their rate of __off hours commits__*, highest first.

__off-hours commits__* meanings contributions that occured during one of the following moment:
* during weekend
* before 8 AM
* after 8 PM

## Requirements

* Git (1.7.x or newer)
* Python >= 3.7

## Installation

1. Download code or clone project:

```bash
git clone git@gitlab.com:souen/signs.git
```
2. Create and activate a virtual environment:

```bash
python -m venv {your-env}
source {your-env}/bin/activate
```

3. Install dependancies:

```bash
cd signs
pip install -r requirements.txt
```

## Usage

```bash
python check_burnout_signs.py
```

### Options

`--repo-url` : a git repository's URL to analyse. Format: `https://example.org/some/path/to/repo.git`. Default is Entr'ouvert's [passerelle URL](https://git.entrouvert.org/entrouvert/passerelle.git).

`--since` : start date for retrieving commits. Format: `YYYY-MM-DD`. Default is `None`.

`--until` : end date for retrieving commits. Format: `YYYY-MM-DD`. Default is `None`.

`--min-commits`: minimal amount of commits for contributers to appear in analysis. Default is `10`.

Example :

```bash
python check_burnout_signs.py --repo-url=https://github.com/django/django.git --since=2025-01-01 --min-commits=20
```

## Output

The script displays a table with, for each selected contributer, their name, the amount of off hours and total commits, and the rate between both.

Example :

![Output example](docs/output_example.png)