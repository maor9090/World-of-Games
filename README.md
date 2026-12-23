# World of Games

Browser games with a shared score stored in MySQL. This is Part 3 of the DevOps project.

## Components

| Component | Responsibility |
|---|---|
| `games` | Flask site on port 8080. Introduction, game selection, and one page per game |
| `scores` | Flask score service on port 5000, published on host port 8777 |
| `mysql` | MySQL 8. Schema `games`, tables `users_scores` and `rounds` |
| `migrate` | Waits for MySQL, applies Alembic migrations, inserts the shared score row if it is missing |
| GuessGame.py, MemoryGame.py, CurrencyRouletteGame.py | Game rules. They do not read or write the score |
| Score.py | Reads the score and adds `(difficulty * 3) + 5` with one atomic increment |
| rounds.py | Stores each round in MySQL so a replaced games container can still finish it once |

MySQL is the source of truth. The application does not fall back to `Scores.txt`.

## Settings

Copy `.env.example` to `.env` and set the database passwords.

| Variable | Meaning |
|---|---|
| MYSQL_HOST | Database host. Compose and Helm use the MySQL service name, not localhost |
| MYSQL_PORT | Database port, default 3306 |
| MYSQL_DATABASE | Schema name, `games` |
| MYSQL_USER / MYSQL_PASSWORD | Application database account |
| MYSQL_ROOT_PASSWORD | MySQL root password, used by the database health check |
| SCORE_URL | Score page linked from the result screen |
| WOG_TEST_MODE | Set to `1` only in the isolated test environment |

## Database initialization

Order:

1. MySQL becomes ready. On a fresh volume, `MYSQL_DATABASE=games` creates the empty schema.
2. `migrate.py` waits for a connection.
3. Alembic `upgrade head` creates `users_scores` and `rounds`. Running it again does not recreate tables or reset the score.
4. The shared row `users_scores.id = 1` is inserted with score 0 only when it is missing.
5. The games and score services start.

Test data is not part of the migration. The test Compose file seeds score 250 after migration.

## Local startup

```bash
docker compose up -d --build
```

- Games: http://localhost:8080
- Score: http://localhost:8777

The score is in the element `<span id="score">`.

Stop the environment:

```bash
docker compose down
```

`docker compose down` keeps the MySQL volume. `docker compose down -v` deletes it and resets the score.

## Tests

The isolated test stack uses its own volume and fixed game values:

```bash
docker compose -f docker-compose.test.yml up -d --build --wait
docker compose -f docker-compose.test.yml --profile test run --rm tester
docker compose -f docker-compose.test.yml --profile test down -v
```

`tests/e2e.py` checks the score page. `tests/browser_games.py` plays all three games, checks invalid input, and confirms that a refresh does not add points again.

## Jenkins

`Jenkinsfile` stages:

1. **Build** builds the scores, games, and test images tagged with the build number.
2. **Run** starts the isolated Compose project, applies migrations, and waits until the services are healthy. The score service is published on host port 8777.
3. **Test** runs the browser tests inside the Compose network, so the test container reaches `scores` and `games` by service name.
4. **Finalize** always runs `docker compose down -v`. Images are pushed to Docker Hub only when the build and tests succeed.

Store the Docker Hub username and token in the Jenkins credential `dockerhub`.

A failed test fails the pipeline, skips the push, and still removes the test containers and volume.

## Helm

This chart runs MySQL inside the cluster with a PersistentVolumeClaim. Connection passwords come from a Secret. Image names, tags, ports, and database settings are in `values.yaml`.

A Helm hook Job applies migrations before the application Pods serve traffic. Application replicas do not run migrations themselves.

```bash
helm upgrade --install wog ./helm/world-of-games \
  --set mysql.password=change-me \
  --set mysql.rootPassword=change-me-root
```

Then forward the services:

```bash
kubectl port-forward svc/wog-games 8080:8080
kubectl port-forward svc/wog-scores 8777:5000
```

## Diagnose a failed service

```bash
docker compose ps
docker compose logs migrate
docker compose logs scores
docker compose logs games
docker compose logs mysql
```

If MySQL is unavailable, the score page shows an error and a win is not saved. The services do not switch to another score store.

## Game rules kept from earlier parts

- Difficulty is a whole number from 1 to 5.
- Guess Game uses a secret whole number from 1 through the difficulty.
- Memory Game shows `difficulty` numbers from 1 to 101 for 0.7 seconds, then removes the sequence before the answer form.
- Currency Roulette uses a real USD to ILS rate, a 5 second timeout, and the interval `t ± (5 - difficulty)`.
- A win adds `(difficulty * 3) + 5` points once. A loss, a cancelled currency round, or a repeated result does not add points.
