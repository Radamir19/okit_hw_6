# Домашнее задание 6 · Статический анализ и CI

Python-клиент учебного сервера счетов. Проект содержит исходные тестовые сценарии, исправленный клиент, 66 JAR-файлов из выданного архива и конфигурацию GitHub Actions.

## Запуск

В Linux или macOS понадобятся Python 3.12, Java 21 и Bash. Из корня репозитория выполните команды ниже.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-ci.txt
bash scripts/check.sh
```

Сценарий последовательно запускает Black, Flake8, проверку когнитивной сложности, Pyrefly, Vulture, Bandit и pytest. В конце Vulture и Bandit отдельно проверяют тесты. Подробный результат записывается в `reports/factual.md`. Системные тесты сами поднимают Java-сервер на порту, выделенном операционной системой, дожидаются регистрации HTTP-маршрутов и останавливают процесс после проверки. Для воспроизведения CI оставьте `SERVER_URL` незаданным.

## Материалы для сдачи

- [Аналитический отчёт](reports/analysis.md) с разбором замечаний, признаков непроверенного переноса с Java и принятых решений.
- [Фактический отчёт локального прогона](reports/factual-local.md) и [исходные журналы](reports/diagnostics.zip).
- [Запуски GitHub Actions](https://github.com/Radamir19/okit_hw_6/actions/workflows/static-analysis.yml). В завершённом запуске результат доступен в Summary и в артефакте `static-analysis-report`.
- [Ссылка на публичный репозиторий](GitHubURL.txt).
