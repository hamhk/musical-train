# Проверка графов npm

Сравнение выполнено с npm 11.19.1 на трёх пакетах с фиксированными
версиями. Каждую проверку npm запускали в отдельном пустом проекте
с одним пакетом в dependencies. Для повтора укажите нужный пакет и версию.

```powershell
npm init -y
npm install --dry-run --ignore-scripts --no-audit --no-fund cliui@7.0.4
npm install --ignore-scripts --no-audit --no-fund cliui@7.0.4
npm ls --all
```

Порядок depviz получен постобходом DFS. В ациклическом графе каждая
зависимость стоит перед пакетом, который её использует. Строки add
из npm показывают план добавления пакетов. Их порядок может меняться
между запусками. Например, для cliui один запуск начался с color-name,
а другой с wrap-ansi.

```powershell
python main.py -p cliui --package-version 7.0.4 --load-order -a -o cliui.png
python main.py -p is-odd --package-version 3.0.1 --load-order -a -o is-odd.png
python main.py -p once --package-version 1.4.0 --load-order -a -o once.png
```

## cliui@7.0.4

У depviz и npm ls совпали узлы с версиями и связи (10 узлов, 12 рёбер).

- Постпорядок DFS — ansi-regex@5.0.1 → strip-ansi@6.0.1 → color-name@1.1.4 → color-convert@2.0.1 → ansi-styles@4.3.0 → emoji-regex@8.0.0 → is-fullwidth-code-point@3.0.0 → string-width@4.2.3 → wrap-ansi@7.0.0 → cliui@7.0.4.
- Строки add в одном запуске npm — wrap-ansi@7.0.0 → strip-ansi@6.0.1 → string-width@4.2.3 → is-fullwidth-code-point@3.0.0 → emoji-regex@8.0.0 → color-name@1.1.4 → color-convert@2.0.1 → cliui@7.0.4 → ansi-styles@4.3.0 → ansi-regex@5.0.1.

```mermaid
graph TD
    n0["cliui@7.0.4"]
    n1["wrap-ansi@7.0.0"]
    n2["strip-ansi@6.0.1"]
    n3["ansi-regex@5.0.1"]
    n4["ansi-styles@4.3.0"]
    n5["color-convert@2.0.1"]
    n6["color-name@1.1.4"]
    n7["string-width@4.2.3"]
    n8["emoji-regex@8.0.0"]
    n9["is-fullwidth-code-point@3.0.0"]
    n0 --> n1
    n0 --> n2
    n0 --> n7
    n1 --> n2
    n1 --> n4
    n1 --> n7
    n2 --> n3
    n4 --> n5
    n5 --> n6
    n7 --> n2
    n7 --> n8
    n7 --> n9
```

## is-odd@3.0.1

У depviz и npm ls совпали узлы с версиями и связи (2 узлов, 1 рёбер).

- Постпорядок DFS — is-number@6.0.0 → is-odd@3.0.1.
- Строки add в одном запуске npm — is-odd@3.0.1 → is-number@6.0.0.

```mermaid
graph TD
    n0["is-odd@3.0.1"]
    n1["is-number@6.0.0"]
    n0 --> n1
```

## once@1.4.0

У depviz и npm ls совпали узлы с версиями и связи (2 узлов, 1 рёбер).

- Постпорядок DFS — wrappy@1.0.2 → once@1.4.0.
- Строки add в одном запуске npm — wrappy@1.0.2 → once@1.4.0.

```mermaid
graph TD
    n0["once@1.4.0"]
    n1["wrappy@1.0.2"]
    n0 --> n1
```

В случае cliui npm показывает общие зависимости у нескольких ветвей.
ASCII-дерево depviz разворачивает общий узел один раз и помечает
последующие ссылки. Mermaid хранит общий узел один раз со всеми рёбрами,
поэтому совпадение проверялось по версиям и связям графа.

В тестовом репозитории simple.txt для A получен порядок D → B → C → A.
Для cycle.txt обнаружен цикл A → B → C → A, после пропуска обратного
ребра получен постпорядок D → C → B → A. Случай петли A → A проверяет
автоматический тест с self.txt.
