# Настройка переменных окружения Claude Code для работы через API Heli (Windows PowerShell).
# Использование:
#   . .\claude-code\setup.ps1           # экспортировать переменные в текущую сессию
#   .\claude-code\setup.ps1 -Help       # показать справку (без сети)
#   .\claude-code\setup.ps1 -Check      # проверить POST https://getheli.ru/v1/messages

param(
    [switch]$Help,
    [switch]$Check
)

$ErrorActionPreference = "Stop"

if ($Help) {
    Write-Host @"
Настройка переменных окружения Claude Code для работы через API Heli.

Использование:
  `$env:ANTHROPIC_AUTH_TOKEN = "sk-heli-ваш-ключ"
  . .\claude-code\setup.ps1
  .\claude-code\setup.ps1 -Check
  .\claude-code\setup.ps1 -Help

Переменные (из окружения или из .env рядом со скриптом):
  ANTHROPIC_AUTH_TOKEN          ключ Heli (sk-heli-...); также поддерживается ANTHROPIC_API_KEY
  ANTHROPIC_BASE_URL            https://getheli.ru (СТРОГО без /v1)
  ANTHROPIC_MODEL               модель (по умолчанию google/gemma-4-26b-a4b-it:free)
  ANTHROPIC_DEFAULT_HAIKU_MODEL служебная быстрая модель (по умолчанию google/gemma-4-26b-a4b-it:free)
"@
    return
}

$EnvFile = if ($env:HELI_ENV_FILE) { $env:HELI_ENV_FILE } else { Join-Path $PSScriptRoot ".env" }
if (Test-Path $EnvFile) {
    Get-Content $EnvFile | ForEach-Object {
        $line = $_.Trim()
        if (-not $line -or $line.StartsWith("#")) { return }
        $parts = $line -split "=", 2
        if ($parts.Length -eq 2) {
            $k = $parts[0].Trim()
            $v = $parts[1].Trim().Trim('"').Trim("'")
            [Environment]::SetEnvironmentVariable($k, $v, "Process")
        }
    }
}

$Token = if ($env:ANTHROPIC_AUTH_TOKEN) { $env:ANTHROPIC_AUTH_TOKEN } else { $env:ANTHROPIC_API_KEY }
if (
    [string]::IsNullOrWhiteSpace($Token) -or
    $Token -like "*ВАШ_КЛЮЧ*" -or
    $Token -like "*ваш-ключ*" -or
    $Token -like "*YOUR_KEY*" -or
    $Token -like "*your-key*" -or
    $Token -eq "sk-heli-..."
) {
    Write-Error "Не задан ключ ANTHROPIC_AUTH_TOKEN (или ANTHROPIC_API_KEY). Укажите ваш ключ sk-heli-... в окружении или в .env."
    return
}

$BaseUrl = if ($env:ANTHROPIC_BASE_URL) { $env:ANTHROPIC_BASE_URL.TrimEnd("/") } else { "https://getheli.ru" }
if ($BaseUrl.EndsWith("/v1")) {
    Write-Error "ANTHROPIC_BASE_URL должен быть строго без /v1 (https://getheli.ru), так как Claude Code сам добавляет /v1/messages."
    return
}

$env:ANTHROPIC_AUTH_TOKEN = $Token
$env:ANTHROPIC_BASE_URL = $BaseUrl
$env:ANTHROPIC_MODEL = if ($env:ANTHROPIC_MODEL) { $env:ANTHROPIC_MODEL } else { "google/gemma-4-26b-a4b-it:free" }
$env:ANTHROPIC_DEFAULT_HAIKU_MODEL = if ($env:ANTHROPIC_DEFAULT_HAIKU_MODEL) { $env:ANTHROPIC_DEFAULT_HAIKU_MODEL } else { "google/gemma-4-26b-a4b-it:free" }

Write-Host "Переменные окружения Claude Code настроены:"
Write-Host "  ANTHROPIC_BASE_URL=$($env:ANTHROPIC_BASE_URL)"
Write-Host "  ANTHROPIC_MODEL=$($env:ANTHROPIC_MODEL)"
Write-Host "  ANTHROPIC_DEFAULT_HAIKU_MODEL=$($env:ANTHROPIC_DEFAULT_HAIKU_MODEL)"
Write-Host "  ANTHROPIC_AUTH_TOKEN=sk-heli-***"

if ($Check) {
    $Body = @{
        model = $env:ANTHROPIC_MODEL
        max_tokens = 32
        messages = @(@{ role = "user"; content = "Ответь одним словом: ок" })
    } | ConvertTo-Json -Depth 5
    $Headers = @{
        "x-api-key" = $env:ANTHROPIC_AUTH_TOKEN
        "anthropic-version" = "2023-06-01"
        "Content-Type" = "application/json"
    }
    Write-Host "Проверка POST $($env:ANTHROPIC_BASE_URL)/v1/messages ..."
    $Resp = Invoke-RestMethod -Method Post -Uri "$($env:ANTHROPIC_BASE_URL)/v1/messages" -Headers $Headers -Body $Body
    $Resp | ConvertTo-Json -Depth 6
}
