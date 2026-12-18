# depviz — визуализация графа зависимостей npm

Требуется Python 3.8+. Метаданные читаются напрямую из реестра npm по HTTP
средствами стандартной библиотеки Python.
Исходники находятся в [src/depviz](src/depviz), тесты в [tests](tests).

## Как показать этапы 1 и 2

Нужны Git и Python 3.8 или новее. Если проект ещё не скачан,
откройте PowerShell и выполните следующие команды.

```powershell
git clone https://github.com/hamhk/musical-train.git
cd musical-train
```

Если проект уже скачан, откройте PowerShell в его папке и выполните
`git fetch origin`. Дальше команды запускаются из корня репозитория.

### Этап 1. Параметры командной строки

```powershell
git switch stage-1-config
git merge --ff-only origin/stage-1-config
.\run.bat -p express -o result.png -a
.\run.bat -p A -t -r examples/sample.txt
.\run.bat -p express -o result.jpg
python -m unittest discover -s tests -v
```

Первый запуск выводит параметры, в том числе `output: result.png`
и `ascii_tree: True`. Второй показывает настройки тестового режима.
В третьем ожидается ошибка расширения файла. Должны пройти 5 тестов.
[README этапа 1](https://github.com/hamhk/musical-train/blob/stage-1-config/README.md)

### Этап 2. Прямые зависимости npm

```powershell
git switch stage-2-direct
git merge --ff-only origin/stage-2-direct
.\run.bat -p is-odd --package-version 3.0.1 --direct
.\run.bat -p is-odd --package-version 999.0.0 --direct
python -m unittest discover -s tests -v
git switch main
```

Для двух запусков утилиты нужен интернет. Первый выводит прямую
зависимость `is-number`. Во втором ожидается сообщение об отсутствии
версии. Должны пройти 15 тестов. Последняя команда возвращает в `main`.
[README этапа 2](https://github.com/hamhk/musical-train/blob/stage-2-direct/README.md)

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

## Запуск итоговой версии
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
