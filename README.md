# World of Games

Console games in Python, plus a small Flask service that shows the saved score.
Parts 1 and 2 of the DevOps project.

## Components

| File | What it does |
|---|---|
| MainGame.py | Entry point. Asks for a name, prints the welcome message, starts the menu |
| Live.py | Welcome message, menu, input validation. Calls add_score after a win |
| GuessGame.py, MemoryGame.py, CurrencyRouletteGame.py | One game each. play(difficulty) returns True for a win, False for a loss |
| Score.py | Reads and writes the score file. A win gives (difficulty * 3) + 5 points |
| Utils.py | Shared constants (score file name and path, BAD_RETURN_CODE) and Screen_cleaner |
| MainScores.py | Flask service. GET / shows the score in `<span id="score">` |
| Dockerfile, docker-compose.yml | Package and run the score service |
| tests/e2e.py | Selenium test for the score page |

## Requirements

- Python 3
- Packages in requirements.txt: requests (Currency Roulette), flask (score service), selenium (browser test)
- Google Chrome for the browser test
- Docker for the container

Install: `pip install -r requirements.txt`

## Score file

- The console game and the score service use the same file: `Scores.txt` in the project folder.
  The path is built in Utils.py, so the working directory does not matter.
- Inside the container the file is `/Scores.txt`. The image includes one with the value 100.
- For the browser test, `tests/test_scores.txt` (value 250) is mounted over `/Scores.txt`,
  so the test never touches the real score.
- `Scores.txt` is not committed (see .gitignore).

## Configuration

| Variable | Default | Meaning |
|---|---|---|
| SCORES_FILE_PATH | Scores.txt next to the code | Score file location |
| SCORES_HOST | 127.0.0.1 | Address the service listens on (0.0.0.0 in the container) |
| SCORES_PORT | 5000 | Port the service listens on |

## Run

Console game:

    python3 MainGame.py

Score service on your machine, at http://127.0.0.1:5000:

    python3 MainScores.py

Score service in a container. The service listens on port 5000 inside the container
and is published on http://localhost:8777:

    docker compose up -d
    docker compose down

The image is `sunandmoon90/world-of-games:0.6` on Docker Hub.
The direct `docker run` command is in docker-run-command.txt.

## Browser test

Start the container with the test score file mounted:

    docker run --rm --name wog-scores-test -p 8777:5000 \
      --mount type=bind,source="$PWD/tests/test_scores.txt",target=/Scores.txt,readonly \
      sunandmoon90/world-of-games:0.6

Then run the test in another terminal:

    python3 tests/e2e.py

An optional URL can be passed as the first argument. The test passes (exit code 0)
if the score element holds a whole number from 1 to 1000. Otherwise it prints FAIL
and exits with -1 (shown as 255 on some systems).