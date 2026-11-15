import os
from html import escape

from flask import Flask

from Score import ScoreError, read_score

app = Flask(__name__)


def error_page(message):
    return f"""<html>
<head><title>Scores Game</title></head>
<body>
<h1>Error: <span id="score" style="color: red;">{escape(message)}</span></h1>
</body>
</html>"""


@app.route("/")
def home():
    try:
        score = read_score(missing_ok=False)
    except ScoreError as e:
        return error_page(str(e)), 500
    return f"""<html>
<head><title>Scores Game</title></head>
<body>
<h1>The score is <span id="score">{score}</span></h1>
</body>
</html>"""


def score_server(host="127.0.0.1", port=5000):
    app.run(host=host, port=port, debug=False)


if __name__ == "__main__":
    score_server(
        host=os.environ.get("SCORES_HOST", "127.0.0.1"),
        port=int(os.environ.get("SCORES_PORT", "5000")),
    )
