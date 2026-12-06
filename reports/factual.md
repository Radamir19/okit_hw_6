# Фактический отчёт

Запуск GitHub Actions [3](https://github.com/Radamir19/okit_hw_6/actions/runs/47704648706).

Проверен коммит `dbf0842722480e85cebd1ff2214931caf51d5385`.

Python 3.12.16

openjdk version "21.0.13.1" 2026-11-17 LTS

## 1. Black

`black --check --diff .`

```text
All done! ✨ 🍰 ✨
22 files would be left unchanged.

```

Код возврата **0**.

## 2. Flake8

`flake8 src --extend-ignore=CCR001`

Команда не вывела сообщений.

Код возврата **0**.

## 3. Когнитивная сложность

`flake8 src --max-cognitive-complexity=7 --select=CCR001`

Команда не вывела сообщений.

Код возврата **0**.

## 4. Pyrefly

`pyrefly check --config pyrefly.toml`

```text
 INFO Checking project configured at `/home/runner/work/okit_hw_6/okit_hw_6/pyrefly.toml`
 INFO 0 errors

```

Код возврата **0**.

## 5. Vulture · src

`vulture src vulture_whitelist.py`

Команда не вывела сообщений.

Код возврата **0**.

## 6. Bandit · src

`bandit -r src`

```text
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	running on Python 3.12.16
Run started:2026-12-06 21:33:56.595804

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 553
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 0

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):

```

Код возврата **0**.

## 7. Pytest

`pytest -q --tb=short`

```text
........................................................................ [ 76%]
......................                                                   [100%]
94 passed in 7.13s

```

Код возврата **0**.

## 8. Vulture · tests

`vulture tests`

Команда не вывела сообщений.

Код возврата **0**.

## 9. Bandit · tests

`bandit -c bandit-tests.yaml -r tests`

```text
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	using config: bandit-tests.yaml
[main]	INFO	running on Python 3.12.16
Run started:2026-12-06 21:34:04.261209

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 1370
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 2

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):

```

Код возврата **0**.
