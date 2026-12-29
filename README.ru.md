<div align="center">

# Vibecoding Pet

Пиксельный маскот, который живёт на рабочем столе, работает вместе с Claude Code и зовёт тебя, когда всё готово.

<a href="README.md">English</a> · <b>Русский</b> · <a href="README.ua.md">Українська</a>

<img src="docs/preview-ru.gif" width="640" alt="Vibecoding Pet">

</div>

## Что умеет

- **Показывает, чем занят Claude Code.** Печатает, читает и думает вместе с ним, а после 5 минут тишины засыпает.
- **Зовёт тебя.** Когда чат закончил или задал вопрос, маскот прыгает или машет, а в облачке написано, какой это чат.
- **Следит за всеми локальными чатами.** Работающий чат всегда важнее закончившего.
- **Живой.** Его можно взять мышкой и уронить, погладить или просто смотреть, как он гуляет по панели задач.
- **Не мешает.** Прячется в полноэкранных играх и видео, клики проходят сквозь пустое место вокруг него.
- **Приватный.** Работает без интернета и ничего никуда не отправляет.
- **Без зависимостей.** Нужен только сам Python.

## Анимации

<table>
<tr>
<td align="center" width="25%"><img src="docs/code.gif" width="130" alt=""><br>Пишет код, гоняет команды</td>
<td align="center" width="25%"><img src="docs/read.gif" width="130" alt=""><br>Читает код, гуглит</td>
<td align="center" width="25%"><img src="docs/think.gif" width="130" alt=""><br>Думает</td>
<td align="center" width="25%"><img src="docs/ask.gif" width="130" alt=""><br>Есть вопрос к тебе</td>
</tr>
<tr>
<td align="center" width="25%"><img src="docs/done.gif" width="130" alt=""><br>Готово!</td>
<td align="center" width="25%"><img src="docs/walk.gif" width="130" alt=""><br>Гуляет, пока ждёт промпт</td>
<td align="center" width="25%"><img src="docs/sleep.gif" width="130" alt=""><br>Спит</td>
<td align="center" width="25%"><img src="docs/love.gif" width="130" alt=""><br>Ты его погладил</td>
</tr>
</table>

## Установка

Нужны Windows, [Python 3.9+](https://www.python.org/downloads/) (в установщике поставь галочку **Add python.exe to PATH**), [Git](https://git-scm.com/downloads) и Claude Code.

```powershell
git clone https://github.com/kernelfoxx/vibecoding-pet.git
cd vibecoding-pet
pythonw pet.py
```

Маскот появится в правом нижнем углу. Чтобы сразу увидеть все анимации, закрой его и запусти `python pet.py --demo`.

## Управление

- **Навести мышку:** чем занят Claude, токены и правки за сегодня.
- **Клик:** погладить. Если он тебя зовёт, клик значит «увидел».
- **Перетащить:** перенести в другое место или на другой монитор.
- **Правый клик:** размер, язык, прогулки, звук, запуск с Windows, выход.

## Язык

Английский, русский и украинский. Сначала берётся из Windows, меняется в меню по правому клику.

## Если что-то не так

**Маскота нет**<br>
Он прячется, пока что-то открыто на весь экран. Если дело не в этом, запусти `python pet.py` и посмотри ошибку или загляни в `pet.log`.

**Спит, хотя чат работает**<br>
Он видит только чаты на этом компьютере. Логи облачных сессий и чатов на claude.ai лежат не у тебя.

**Перестал запускаться с Windows**<br>
Если ты перенёс папку, выключи и снова включи этот пункт в меню.

## Как это работает

Claude Code хранит логи сессий в `~/.claude/projects`. Раз в секунду маскот дочитывает новые строки. `watcher.py` понимает, что происходит, `sprites.py` рисует, `pet.py` делает всё остальное. Тесты: `python -m unittest`.

---

Хочешь такого же маскота в профиле Discord? Смотри [Vibecoding RPC](https://github.com/kernelfoxx/vibecoding-rpc-art/blob/main/README.ru.md).

Неофициальный фанатский проект, не связан с Anthropic. Лицензия: [MIT](LICENSE).
