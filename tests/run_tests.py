import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def run(script, *args):
    command = [sys.executable, os.path.join(HERE, script), *args]
    completed = subprocess.run(command)
    return completed.returncode


def main():
    score_url = os.environ.get("SCORE_URL", "http://localhost:8777")
    score_code = run("e2e.py", score_url)
    game_code = run("browser_games.py")
    if score_code != 0 or game_code != 0:
        print("FAIL")
        sys.exit(1)
    print("PASS")
    sys.exit(0)


if __name__ == "__main__":
    main()
