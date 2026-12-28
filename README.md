# claude-code-ru-heli

Готовые конфиги и скрипты для запуска **Claude Code, Cursor, Codex CLI, Cline и Roo Code** из России **без VPN** через API [Heli](https://getheli.ru/business?utm_source=github&utm_medium=readme&utm_campaign=claude-code-ru-heli) с оплатой в рублях.

* **Работает из РФ без VPN.** Единый API-ключ `sk-heli-...` открывает доступ к **более 1 500 моделей** (текст, изображения, видео, аудио и 3D).
* **Старт за 0 ₽.** Ключ выпускается за 30 секунд. Доступно **13 бесплатных моделей `:free`** (проверено 28.12.2026, 0 ₽ после подтверждения email; лимиты `:free`: 10 запросов/мин и 100 запросов/сутки).
* **Оплата в рублях.** Карта или СБП от **100 ₽**, по счёту для ИП и юрлиц от **1 000 ₽** (авто-счёт по ИНН без НДС, PDF-акты и ЭДО Контур.Диадок / СБИС).
* **Приватность и контроль.** 0 байт промптов и ответов в логах, жёсткие лимиты расходов на ключ в кабинете, SLA 99,5%.

## Критические базовые URL (не перепутать)

| Инструмент | Протокол | Базовый URL | Важно |
| --- | --- | --- | --- |
| **Claude Code** | Нативный Anthropic | `https://getheli.ru` | **Строго без `/v1`** — клиент сам обращается к `/v1/messages` |
| **Cursor** | OpenAI-совместимый | `https://getheli.ru/v1` | Указывается в Override OpenAI Base URL |
| **Codex CLI** | OpenAI-совместимый | `https://getheli.ru/v1` | Параметр `base_url` в `config.toml` |
| **Cline** | OpenAI-совместимый | `https://getheli.ru/v1` | Режим OpenAI Compatible |
| **Roo Code** | OpenAI-совместимый | `https://getheli.ru/v1` | Режим OpenAI Compatible |

## Состав репозитория

* `claude-code/` — скрипты `setup.sh` (macOS/Linux), `setup.ps1` (Windows) и `settings.example.json` с `ANTHROPIC_BASE_URL=https://getheli.ru`.
* `cursor/` — инструкция и шаблон настройки OpenAI-compatible Override Base URL (`https://getheli.ru/v1`).
* `codex-cli/` — `config.example.toml` (провайдер `heli`, `base_url = "https://getheli.ru/v1"`, `env_key = "HELI_API_KEY"`).
* `cline/` — `settings.example.json` (OpenAI Compatible, `https://getheli.ru/v1`).
* `roo-code/` — `profile.example.json` (OpenAI Compatible, `https://getheli.ru/v1`).
* `scripts/validate_configs.py` — локальный валидатор всех JSON/TOML без сети: проверяет корректность URL с `/v1` и без него, отсутствие реальных ключей и чужих адресов.

## Быстрый старт

1. Получите API-ключ `sk-heli-...` в [кабинете Heli](https://getheli.ru/business?utm_source=github&utm_medium=readme&utm_campaign=claude-code-ru-heli) и подтвердите email.
2. Проверьте подключение на бесплатных моделях за **0 / 0 ₽**: `google/gemma-4-31b-it:free` или `google/gemma-4-26b-a4b-it:free`.
3. Для рабочих задач пополните баланс в рублях и выберите модель на витрине — например, `deepseek/deepseek-v4-flash` стоит **11,5 / 22,5 ₽** за 1 млн токенов (вход/выход, проверено 28.12.2026).

Пример запуска **Claude Code** (macOS / Linux):

```bash
export ANTHROPIC_BASE_URL="https://getheli.ru"
export ANTHROPIC_AUTH_TOKEN="sk-heli-ваш-ключ"
claude

```

Проверка конфигов репозитория локально (без доступа в сеть):

```bash
python3 scripts/validate_configs.py

```

## Частые ошибки

| Код | Причина | Что делать |
| --- | --- | --- |
| `401` | Неверный или отозванный API-ключ | Проверьте переменную окружения и формат `sk-heli-...` |
| `402` | Нулевой баланс при запросе к платной модели | Пополните баланс (от 100 ₽) или переключитесь на модель с суффиксом `:free` |
| `404` | Ошибка в базовом адресе | Для Claude Code уберите `/v1` из `ANTHROPIC_BASE_URL` (должно быть `https://getheli.ru`) |
| `429` | Превышен лимит запросов | Для `:free` лимит 10 запросов/мин и 100/сутки; снизьте частоту или перейдите на платный тариф |

## Студия Heli

Нужно сравнить модели и проверить промпт без кода? Откройте [Студию Heli](https://getheli.ru/blog/studiya-heli-chat-kartinki-video-audio?utm_source=github&utm_medium=readme&utm_campaign=claude-code-ru-heli) прямо в браузере — без VPN и с расчётом цены в рублях до запуска.

## Безопасность и ограничения

* Храните API-ключи только в переменных окружения и секретах IDE — не коммитьте их в git.
* Задавайте жёсткие лимиты расходов на каждый ключ в личном кабинете Heli.
* Форматы конфигов Codex CLI, Cline и Roo Code обновляются разработчиками клиентов — при установке сверяйте структуру со своей текущей версией.

## Полезные ссылки

* [Шаблон настройки Claude Code](https://getheli.ru/templates/claude-code-setup?utm_source=github&utm_medium=readme&utm_campaign=claude-code-ru-heli)
* [Документация Claude Code](https://getheli.ru/docs/claude-code?utm_source=github&utm_medium=readme&utm_campaign=claude-code-ru-heli)
* [13 бесплатных моделей `:free`](https://getheli.ru/free?utm_source=github&utm_medium=readme&utm_campaign=claude-code-ru-heli)
* [Витрина моделей и цены в рублях](https://getheli.ru/models?utm_source=github&utm_medium=readme&utm_campaign=claude-code-ru-heli)
* [Кабинет и тарифы для бизнеса (ИП / юрлица)](https://getheli.ru/business?utm_source=github&utm_medium=readme&utm_campaign=claude-code-ru-heli)
* Базовые примеры в общем репозитории: [heli-claude-code-setup](https://github.com/Solentica/heli-examples/tree/main/heli-claude-code-setup) и [cursor](https://github.com/Solentica/heli-examples/tree/main/cursor)

## Лицензия

MIT

Powered by Heli

---

# claude-code-ru-heli (English)

Ready-to-use configs and setup scripts for running **Claude Code, Cursor, Codex CLI, Cline, and Roo Code** from Russia **without VPN** via the [Heli API](https://getheli.ru/business?utm_source=github&utm_medium=readme&utm_campaign=claude-code-ru-heli) with ruble billing.

* **No VPN required in Russia.** A single `sk-heli-...` API key unlocks **1,500+ models** (text, image, video, audio, and 3D).
* **Start at 0 ₽.** Get a key in 30 seconds and test **13 free `:free` models** (verified 28.12.2026; 0 ₽ after email confirmation; `:free` limits: 10 req/min and 100 req/day).
* **Ruble billing.** Top up by card or SBP from **100 ₽**, or by invoice for sole proprietors and legal entities from **1,000 ₽** (auto-invoice by INN without VAT, PDF acts, and EDO Kontur.Diadok / SBIS).
* **Privacy & spend control.** 0 bytes of prompts/responses stored in logs, hard per-key spend limits in the dashboard, 99.5% SLA.

## Critical Base URLs

| Tool | Protocol | Base URL | Note |
| --- | --- | --- | --- |
| **Claude Code** | Native Anthropic | `https://getheli.ru` | **Strictly without `/v1`** — client calls `/v1/messages` automatically |
| **Cursor** | OpenAI-compatible | `https://getheli.ru/v1` | Set in Override OpenAI Base URL |
| **Codex CLI** | OpenAI-compatible | `https://getheli.ru/v1` | `base_url` in `config.toml` |
| **Cline** | OpenAI-compatible | `https://getheli.ru/v1` | OpenAI Compatible mode |
| **Roo Code** | OpenAI-compatible | `https://getheli.ru/v1` | OpenAI Compatible mode |

## Repository Structure

* `claude-code/` — `setup.sh` (macOS/Linux), `setup.ps1` (Windows), and `settings.example.json` (`ANTHROPIC_BASE_URL=https://getheli.ru`).
* `cursor/` — setup guide and OpenAI-compatible Override Base URL template (`https://getheli.ru/v1`).
* `codex-cli/` — `config.example.toml` (provider `heli`, `base_url = "https://getheli.ru/v1"`, `env_key = "HELI_API_KEY"`).
* `cline/` — `settings.example.json` (OpenAI Compatible, `https://getheli.ru/v1`).
* `roo-code/` — `profile.example.json` (OpenAI Compatible, `https://getheli.ru/v1`).
* `scripts/validate_configs.py` — offline JSON/TOML validator checking `/v1` vs non-`/v1` URLs, leaked keys, and unexpected endpoints.

## Quick Start

1. Generate your `sk-heli-...` key in the [Heli dashboard](https://getheli.ru/business?utm_source=github&utm_medium=readme&utm_campaign=claude-code-ru-heli) and confirm your email.
2. Verify connectivity at **0 / 0 ₽** using `google/gemma-4-31b-it:free` or `google/gemma-4-26b-a4b-it:free`.
3. For production workloads, top up in rubles and pick a model from the catalog — e.g., `deepseek/deepseek-v4-flash` at **11.5 / 22.5 ₽** per 1M input/output tokens (verified 28.12.2026).

```bash
export ANTHROPIC_BASE_URL="https://getheli.ru"
export ANTHROPIC_AUTH_TOKEN="sk-heli-your-key"
claude

```

Run the offline config validator:

```bash
python3 scripts/validate_configs.py

```

## Troubleshooting

| Code | Cause | Fix |
| --- | --- | --- |
| `401` | Invalid or revoked API key | Check your environment variable and `sk-heli-...` format |
| `402` | Zero balance on a paid model | Top up (from 100 ₽) or switch to a `:free` model |
| `404` | Wrong base URL | For Claude Code, remove `/v1` from `ANTHROPIC_BASE_URL` (use `https://getheli.ru`) |
| `429` | Rate limit exceeded | `:free` limit is 10 req/min and 100 req/day; slow down or use a paid model |

## Heli Studio

Want to compare models and test prompts without writing code? Use [Heli Studio](https://getheli.ru/blog/studiya-heli-chat-kartinki-video-audio?utm_source=github&utm_medium=readme&utm_campaign=claude-code-ru-heli) in your browser — no VPN, with ruble pricing shown before you run.

## Security & Notes

* Store API keys strictly in environment variables or IDE secrets; never commit them to git.
* Configure hard spend limits per key in the Heli dashboard.
* Verify Codex CLI, Cline, and Roo Code config schemas against your installed client version.

## Links

* [Claude Code Setup Template](https://getheli.ru/templates/claude-code-setup?utm_source=github&utm_medium=readme&utm_campaign=claude-code-ru-heli)
* [Claude Code Documentation](https://getheli.ru/docs/claude-code?utm_source=github&utm_medium=readme&utm_campaign=claude-code-ru-heli)
* [13 Free `:free` Models](https://getheli.ru/free?utm_source=github&utm_medium=readme&utm_campaign=claude-code-ru-heli)
* [Models Catalog & Ruble Pricing](https://getheli.ru/models?utm_source=github&utm_medium=readme&utm_campaign=claude-code-ru-heli)
* [Dashboard & Business Billing](https://getheli.ru/business?utm_source=github&utm_medium=readme&utm_campaign=claude-code-ru-heli)
* Base examples in `heli-examples`: [heli-claude-code-setup](https://github.com/Solentica/heli-examples/tree/main/heli-claude-code-setup) and [cursor](https://github.com/Solentica/heli-examples/tree/main/cursor)

## License

MIT

Powered by Heli
