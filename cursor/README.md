# Cursor + API Heli

Подключение Cursor через OpenAI-совместимый адрес `https://getheli.ru/v1` — без VPN из России, оплата в рублях.

## Настройка

1. Получите ключ `sk-heli-...` в личном кабинете Heli и подтвердите email.
2. В Cursor откройте **Settings → Models** (раздел API Keys).
3. В поле **OpenAI API Key** вставьте ваш ключ `sk-heli-...`.
4. Включите **Override OpenAI Base URL** и укажите:

```text
https://getheli.ru/v1
```

5. Добавьте нужный слаг модели (см. `settings.example.json`):
   - **Старт за 0 ₽ (`:free`):** `google/gemma-4-26b-a4b-it:free` или `google/gemma-4-31b-it:free` (лимит 10 req/min и 100 req/day).
   - **Рабочие задачи:** `deepseek/deepseek-v4-flash`, `anthropic/claude-sonnet-4.6` и другие модели из каталога.

Базовый пример в общем репозитории: [`Solentica/heli-examples/cursor`](https://github.com/Solentica/heli-examples/tree/main/cursor).

Powered by Heli
