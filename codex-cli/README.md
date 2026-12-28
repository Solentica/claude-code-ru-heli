# Codex CLI + API Heli

Запуск OpenAI-совместимого Codex CLI через `https://getheli.ru/v1` из России без VPN.

## Быстрый старт

1. Скопируйте шаблон конфига (не коммитьте локальный файл с настройками):

```bash
mkdir -p ~/.codex
cp codex-cli/config.example.toml ~/.codex/config.toml
```

2. Задайте ключ в переменной окружения:

```bash
export HELI_API_KEY="sk-heli-ваш-ключ"
codex
```

3. По умолчанию указана бесплатная модель `google/gemma-4-26b-a4b-it:free` (0 ₽ после подтверждения email). Для рабочих задач замените `model` в `~/.codex/config.toml`, например, на `deepseek/deepseek-v4-flash`.

> **Примечание:** схема `config.toml` может меняться в новых версиях Codex CLI — при установке сверьте поля (`model_provider`, `wire_api`) со своей текущей версией.

Powered by Heli
