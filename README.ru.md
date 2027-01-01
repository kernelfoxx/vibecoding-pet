<div align="center">

# Vibecoding Pet

Пиксельный маскот, который живёт на рабочем столе, работает вместе с Claude Code и зовёт тебя, когда всё готово.

<a href="README.md">English</a> · <b>Русский</b> · <a href="README.ua.md">Українська</a>

<a href="https://kernelfoxx.github.io/vibecoding-pet/?lang=ru"><b>Сайт</b></a>

<img src="docs/preview-ru.gif" width="640" alt="Vibecoding Pet">

</div>

## Что умеет

- **Показывает, чем занят Claude Code.** Печатает, читает и думает вместе с ним, а после 5 минут тишины засыпает.
- **Зовёт тебя.** Когда чат закончил или задал вопрос, маскот прыгает или машет, а в облачке написано, какой это чат.
- **Следит за всеми локальными чатами.** Работающий чат всегда важнее закончившего.
- **Живёт на твоих окнах.** Сам на них запрыгивает, едет вместе с окном, когда ты его двигаешь, и падает, если закрыть.
- **С физикой.** Его можно схватить и швырнуть: отскакивает от краёв экрана, сплющивается при падении, и у него кружится голова.
- **Растёт.** Токены, которые пишет Claude, повышают уровень и открывают шапки.
- **Надевает каску,** когда Claude читает 5 и больше файлов за раз.
- **Устаёт вместе с Claude.** Через полчаса работы без перерыва потеет, через час идёт пить кофе.
- **Кладёт коробку на стопку,** когда Claude делает `git commit`, и **запускает ракету** на `git push`.
- **Медленно поворачивается и смотрит на тебя,** если Claude говорит «готово», а тесты упали.
- **С характером.** Глаза следят за мышкой, а сам он танцует, пьёт кофе, играет в мячик и иногда болтает.
- **Не мешает.** Прячется в полноэкранных играх и видео, клики проходят сквозь пустое место вокруг него.
- **Приватный.** Работает без интернета и ничего никуда не отправляет.
- **Без зависимостей.** Нужен только сам Python.

## Анимации

<table>
<tr>
<td align="center" width="25%"><img src="docs/code.gif" width="130" alt=""><br>Пишет код</td>
<td align="center" width="25%"><img src="docs/run.gif" width="130" alt=""><br>Гоняет команды</td>
<td align="center" width="25%"><img src="docs/read.gif" width="130" alt=""><br>Читает код</td>
<td align="center" width="25%"><img src="docs/search.gif" width="130" alt=""><br>Гуглит</td>
</tr>
<tr>
<td align="center" width="25%"><img src="docs/agents.gif" width="130" alt=""><br>Раздаёт задачи агентам</td>
<td align="center" width="25%"><img src="docs/think.gif" width="130" alt=""><br>Думает</td>
<td align="center" width="25%"><img src="docs/ask.gif" width="130" alt=""><br>Есть вопрос к тебе</td>
<td align="center" width="25%"><img src="docs/done.gif" width="130" alt=""><br>Готово!</td>
</tr>
<tr>
<td align="center" width="25%"><img src="docs/sleep.gif" width="130" alt=""><br>Спит</td>
<td align="center" width="25%"><img src="docs/dizzy.gif" width="130" alt=""><br>Ты слишком сильно его швырнул</td>
<td align="center" width="25%"><img src="docs/dance.gif" width="130" alt=""><br>Танцует</td>
<td align="center" width="25%"><img src="docs/coffee.gif" width="130" alt=""><br>Пьёт кофе</td>
</tr>
</table>

## Шапки и цвета

<img src="docs/looks.gif" width="768" alt="">

Десять шапок и семь цветов. Две шапки доступны сразу, остальные открываются с уровнями. Ещё две надо заслужить: ночной колпак за работу после полуночи и каску за 100 правок за день. По умолчанию он одевается по сезону: на зимние праздники в шапку Деда Мороза.

## Установка

### Windows

1. Скачай **[VibecodingPet.exe](https://github.com/kernelfoxx/vibecoding-pet/releases/latest/download/VibecodingPet.exe)**.
2. Положи в папку, где он будет лежать постоянно, и открой. Python не нужен.

Windows может написать «Система Windows защитила ваш компьютер», потому что у файла нет платной подписи. Если доверяешь проекту, нажми **Подробнее → Выполнить в любом случае**. Файл собирает из этого кода [GitHub Actions](https://github.com/kernelfoxx/vibecoding-pet/actions), а его SHA-256 есть на [странице релиза](https://github.com/kernelfoxx/vibecoding-pet/releases/latest).

### Mac (бета)

1. Скачай версию для **[Apple silicon](https://github.com/kernelfoxx/vibecoding-pet/releases/latest/download/VibecodingPet-mac-apple-silicon.zip)** (M1 и новее) или **[Intel](https://github.com/kernelfoxx/vibecoding-pet/releases/latest/download/VibecodingPet-mac-intel.zip)**. Какой у тебя Mac, написано в меню Apple → «Об этом Mac».
2. Распакуй, перенеси **VibecodingPet** в «Программы» и открой. Python не нужен.

В первый раз macOS его заблокирует, потому что у приложения нет платной подписи. Если доверяешь проекту, открой **Системные настройки → Конфиденциальность и безопасность** и нажми **Всё равно открыть**.

Версия для Mac новая. Если что-то не так, [напиши в issues](https://github.com/kernelfoxx/vibecoding-pet/issues).

### Из исходников

Нужны Windows или macOS, [Python 3.9+](https://www.python.org/downloads/) (на Windows поставь в установщике галочку **Add python.exe to PATH**), [Git](https://git-scm.com/downloads) и Claude Code.

```powershell
git clone https://github.com/kernelfoxx/vibecoding-pet.git
cd vibecoding-pet
pythonw pet.py
```

На Mac последняя строка такая: `python3 pet.py`.

Маскот появится в правом нижнем углу. Чтобы сразу увидеть все анимации, закрой его и запусти `python pet.py --demo`.

## Управление

- **Навести мышку:** чем занят Claude, токены и правки за сегодня, уровень.
- **Клик:** погладить. Если он тебя зовёт, клик значит «увидел».
- **Двойной клик:** танец.
- **Схватить и отпустить:** перенести, швырнуть или поставить на окно.
- **Правый клик:** шапки, цвета, игры, размер, язык, звук и запуск вместе с компьютером. Там же отключаются прогулки, лазанье по окнам и болтовня.

## Язык

Английский, русский и украинский. Сначала берётся из системы, меняется в меню по правому клику.

## Если что-то не так

**Маскота нет**<br>
Он прячется, пока что-то открыто на весь экран. Если дело не в этом, запусти `python pet.py` и посмотри ошибку или загляни в `pet.log`. Если у тебя `.exe`, лог и настройки лежат в `%LOCALAPPDATA%\VibecodingPet`. У приложения для Mac это `~/Library/Application Support/VibecodingPet`.

**Спит, хотя чат работает**<br>
Он видит только чаты на этом компьютере. Логи облачных сессий и чатов на claude.ai лежат не у тебя.

**Перестал запускаться вместе с компьютером**<br>
Если ты перенёс папку или приложение, выключи и снова включи этот пункт в меню.

## Как это работает

Claude Code хранит логи сессий в `~/.claude/projects`. Раз в секунду маскот дочитывает новые строки. `watcher.py` понимает, что происходит, `sprites.py` и `bubble.py` рисуют, `desktop_win.py` и `desktop_mac.py` общаются с системой, `progress.py` считает уровни, `pet.py` связывает всё вместе. Тесты: `python -m unittest`.

---

Хочешь такого же маскота в профиле Discord? Смотри [Vibecoding RPC](https://github.com/kernelfoxx/vibecoding-rpc-art/blob/main/README.ru.md).

Неофициальный фанатский проект, не связан с Anthropic. Лицензия: [MIT](LICENSE).
