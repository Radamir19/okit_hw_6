#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "$0")/.."
export NO_COLOR=1 PY_COLORS=0
report=reports/factual.md
stages=(black flake8 complexity pyrefly vulture bandit pytest vulture-tests bandit-tests)

check() {
    local title=$1 status
    shift
    local log
    log=$(mktemp)
    if "$@" >"$log" 2>&1; then
        status=0
    else
        status=$?
    fi
    {
        printf '\n## %s\n\n' "$title"
        printf '`%s`\n\n' "$*"
        if [[ -s "$log" ]]; then
            printf '```text\n'
            cat "$log"
            printf '\n```\n\n'
        else
            printf 'Команда не вывела сообщений.\n\n'
        fi
        printf 'Код возврата **%d**.\n' "$status"
    } >> "$report"
    printf '\n[%s] %s\n' "$title" "$*"
    cat "$log"
    rm -f -- "$log"
    return "$status"
}

stage() {
    case "$1" in
        black)
            mkdir -p reports
            {
                printf '# Фактический отчёт\n\n'
                if [[ -n ${GITHUB_ACTIONS:-} ]]; then
                    printf 'Запуск GitHub Actions [%s](%s/%s/actions/runs/%s).\n\n' \
                        "$GITHUB_RUN_NUMBER" "$GITHUB_SERVER_URL" "$GITHUB_REPOSITORY" "$GITHUB_RUN_ID"
                    printf 'Проверен коммит `%s`.\n\n' "$GITHUB_SHA"
                else
                    printf 'Локальный запуск.\n\n'
                fi
                python --version
                printf '\n'
                java -version 2>&1 | head -n 1
            } > "$report"
            check '1. Black' black --check --diff .
            ;;
        flake8) check '2. Flake8' flake8 src --extend-ignore=CCR001 ;;
        complexity) check '3. Когнитивная сложность' flake8 src --max-cognitive-complexity=7 --select=CCR001 ;;
        pyrefly) check '4. Pyrefly' pyrefly check --config pyrefly.toml ;;
        vulture) check '5. Vulture · src' vulture src vulture_whitelist.py ;;
        bandit) check '6. Bandit · src' bandit -r src ;;
        pytest) check '7. Pytest' pytest -q --tb=short ;;
        vulture-tests) check '8. Vulture · tests' vulture tests ;;
        bandit-tests) check '9. Bandit · tests' bandit -c bandit-tests.yaml -r tests ;;
        *) printf 'Неизвестная проверка %s\n' "$1" >&2; return 2 ;;
    esac
}

if [[ $# == 0 ]]; then
    for name in "${stages[@]}"; do
        stage "$name"
    done
elif [[ $# == 1 ]]; then
    stage "$1"
else
    printf 'Использование: bash scripts/check.sh [проверка]\n' >&2
    exit 2
fi
