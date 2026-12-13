# Вывод после исправлений

Локальный прогон в Windows.

## Black

`python -m black --quiet --check --diff src tests vulture_whitelist.py .github/run-check.py` · код возврата **0**

Проверено файлов: 18. Дифф пуст.

## Flake8

`python -m flake8 src --extend-ignore=CCR001` · код возврата **0**

## Когнитивная сложность

`python -m flake8 src --select=CCR001 --max-cognitive-complexity=7` · код возврата **0**

## Pyrefly

`pyrefly check --config pyrefly.toml --python-interpreter-path python` · код возврата **0**

```text
 INFO Checking project configured at `.\pyrefly.toml`
 INFO 0 errors
```

## Vulture

`python -m vulture src vulture_whitelist.py` · код возврата **0**

## Bandit

`python -m bandit -r src` · код возврата **0**

```text
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	running on Python 3.10.8
Run started:2026-12-13 19:11:23.942558+00:00

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 532
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 3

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

## pytest

`python -m pytest -ra --tb=short` · код возврата **0**

```text
============================= test session starts =============================
platform win32 -- Python 3.10.8, pytest-8.1.1, pluggy-1.7.0
rootdir: .
configfile: pytest.ini
testpaths: tests
collected 72 items

tests\ru\hse\client\TestServerClientSystem.py ...                        [  4%]
tests\ru\hse\client\TestServerlessAccountManagerAuth.py ..............   [ 23%]
tests\ru\hse\client\TestServerlessAccountModuleData.py ................. [ 47%]
                                                                         [ 47%]
tests\ru\hse\client\TestServerlessClientIntegrationAuth.py ............  [ 63%]
tests\ru\hse\client\TestServerlessClientIntegrationData.py ............. [ 81%]
.............                                                            [100%]

============================= 72 passed in 8.97s ==============================
```

## Vulture — тесты

`python -m vulture tests vulture_whitelist.py --ignore-decorators=@pytest.fixture` · код возврата **0**

## Bandit — тесты

`python -m bandit -r tests -s B101` · код возврата **0**

```text
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: B101
[main]	INFO	running on Python 3.10.8
Run started:2026-12-13 19:11:36.639293+00:00

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 1333
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 3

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

## Диагностика тестов без исключений

- `vulture tests`: 78 обращений `return_value`, 5 `side_effect`, 1 фикстура `server_for_tests`.
- `bandit -r tests`: 148 замечаний `B101` на `assert`, других замечаний нет.

Проверка передачи ошибок: команда вернула код `3`, запись попала в отчёт, следующая команда выполнилась с кодом `0`.
