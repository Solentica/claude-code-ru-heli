#!/usr/bin/env bash
# Настройка переменных окружения Claude Code для работы через API Heli (macOS/Linux).
# Использование:
#   source ./claude-code/setup.sh          # экспортировать переменные в текущую сессию
#   bash ./claude-code/setup.sh --help     # показать справку (без сети)
#   bash ./claude-code/setup.sh --check    # проверить POST https://getheli.ru/v1/messages одной командой
set -euo pipefail

usage() {
  cat <<'EOF'
Настройка переменных окружения Claude Code для работы через API Heli.

Использование:
  export ANTHROPIC_AUTH_TOKEN="sk-heli-ваш-ключ"
  source ./claude-code/setup.sh            # экспортировать переменные в текущую оболочку
  bash ./claude-code/setup.sh --check      # проверить подключение одной командой
  bash ./claude-code/setup.sh --help       # показать эту справку (без сети)

Переменные (поддерживаются из окружения или из .env рядом со скриптом):
  ANTHROPIC_AUTH_TOKEN          ключ Heli (sk-heli-...); также поддерживается ANTHROPIC_API_KEY
  ANTHROPIC_BASE_URL            https://getheli.ru (СТРОГО без /v1)
  ANTHROPIC_MODEL               модель (по умолчанию google/gemma-4-26b-a4b-it:free)
  ANTHROPIC_DEFAULT_HAIKU_MODEL служебная быстрая модель (по умолчанию google/gemma-4-26b-a4b-it:free)
EOF
}

MODE="export"
if [ "${1:-}" = "--help" ] || [ "${1:-}" = "-h" ]; then
  usage
  return 0 2>/dev/null || exit 0
elif [ "${1:-}" = "--check" ]; then
  MODE="check"
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="${HELI_ENV_FILE:-${SCRIPT_DIR}/.env}"

if [ -f "$ENV_FILE" ]; then
  set -a
  # shellcheck disable=SC1090
  source "$ENV_FILE"
  set +a
fi

TOKEN="${ANTHROPIC_AUTH_TOKEN:-${ANTHROPIC_API_KEY:-}}"
if [ -z "$TOKEN" ] || [[ "$TOKEN" == *"ВАШ_КЛЮЧ"* ]] || [[ "$TOKEN" == *"ваш-ключ"* ]] || [[ "$TOKEN" == *"YOUR_KEY"* ]] || [[ "$TOKEN" == *"your-key"* ]] || [[ "$TOKEN" == "sk-heli-..." ]]; then
  echo "Ошибка: не задан ключ ANTHROPIC_AUTH_TOKEN (или ANTHROPIC_API_KEY). Экспортируйте ваш ключ sk-heli-... или укажите его в .env (файл .env не коммитьте)." >&2
  return 1 2>/dev/null || exit 1
fi

BASE_URL="${ANTHROPIC_BASE_URL:-https://getheli.ru}"
BASE_URL="${BASE_URL%/}"
if [[ "$BASE_URL" == */v1 ]]; then
  echo "Ошибка: ANTHROPIC_BASE_URL должен быть строго без /v1 (https://getheli.ru), так как Claude Code сам добавляет /v1/messages." >&2
  return 1 2>/dev/null || exit 1
fi

export ANTHROPIC_AUTH_TOKEN="$TOKEN"
export ANTHROPIC_BASE_URL="$BASE_URL"
export ANTHROPIC_MODEL="${ANTHROPIC_MODEL:-google/gemma-4-26b-a4b-it:free}"
export ANTHROPIC_DEFAULT_HAIKU_MODEL="${ANTHROPIC_DEFAULT_HAIKU_MODEL:-google/gemma-4-26b-a4b-it:free}"

echo "Переменные окружения Claude Code настроены:"
echo "  ANTHROPIC_BASE_URL=${ANTHROPIC_BASE_URL}"
echo "  ANTHROPIC_MODEL=${ANTHROPIC_MODEL}"
echo "  ANTHROPIC_DEFAULT_HAIKU_MODEL=${ANTHROPIC_DEFAULT_HAIKU_MODEL}"
echo "  ANTHROPIC_AUTH_TOKEN=sk-heli-***"

if [ "$MODE" = "check" ]; then
  PAYLOAD=$(printf '{"model":"%s","max_tokens":32,"messages":[{"role":"user","content":"Ответь одним словом: ок"}]}' "$ANTHROPIC_MODEL")
  echo "Проверка POST ${ANTHROPIC_BASE_URL}/v1/messages ..."
  curl -sS -i "${ANTHROPIC_BASE_URL}/v1/messages" \
    -H "x-api-key: ${ANTHROPIC_AUTH_TOKEN}" \
    -H "anthropic-version: 2023-06-01" \
    -H "Content-Type: application/json" \
    -d "$PAYLOAD"
  echo ""
fi
