# depviz — визуализация графа зависимостей npm

Требуется Python 3.8+. Метаданные читаются напрямую из реестра npm по HTTP
средствами стандартной библиотеки Python.

## Подготовка PNG-рендера

Для локального рендера установите Mermaid CLI из корня проекта
в PowerShell на Windows.

```powershell
npm.cmd install --no-save --no-package-lock --ignore-scripts @mermaid-js/mermaid-cli@11.4.2
```

Если Chrome установлен вне стандартных каталогов Windows, укажите путь
к его исполняемому файлу в переменной `PUPPETEER_EXECUTABLE_PATH`.
Также поддерживается глобальный `mmdc` из PATH. При отсутствии локального
рендера используется mermaid.ink. Для получения только Mermaid-текста
используйте `--no-image`.

## Запуск
```
python main.py -p express --show-config            # этап 1: параметры
python main.py -p express --direct                 # этап 2: прямые зависимости
python main.py -p A -t -r examples/cycle.txt -a --no-image  # этап 3: цикл
python main.py -p A -t -r examples/simple.txt --load-order --no-image
python main.py -p A -t -r examples/cycle.txt --load-order --no-image
python main.py -p cliui --package-version 7.0.4 -a -o cliui.png
```
Опции: `-p` пакет, `--package-version`, `-r` URL/файл, `-t` тестовый режим, `-o` PNG, `-a` ASCII-дерево,
`--show-config`, `--direct`, `--load-order`, `--no-image`.

Формат тестового репозитория (`examples/*.txt`): `A: B C`, пакеты — заглавные латинские буквы.

PNG строится из Mermaid-текста: локальным `mmdc` (если установлен) или сервисом mermaid.ink.
Рядом с PNG сохраняется `.mmd`.

## Тесты
`python -m unittest discover -s tests`

## Сравнение с npm

[Результаты для трёх пакетов](examples/verification.md) включают графы Mermaid,
порядок обхода, сравнение с `npm install --dry-run` и `npm ls --all`.
В циклическом графе выводится постпорядок DFS с пропуском обратных рёбер.
Строгий топологический порядок для графа с циклом невозможен.

Граф строится по полю `dependencies`. Для общего пакета выбирается одна
версия по первому встреченному диапазону. Для диапазонов поддерживается
подмножество semver; точную версию или тег можно указать явно. Если диапазон
не поддерживается или подходящей версии нет, утилита сообщает об ошибке.
