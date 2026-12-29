<div align="center">

# Vibecoding Pet

Піксельний маскот, який живе на робочому столі, працює разом із Claude Code і кличе тебе, коли все готово.

<a href="README.md">English</a> · <a href="README.ru.md">Русский</a> · <b>Українська</b>

<img src="docs/preview-ua.gif" width="640" alt="Vibecoding Pet">

</div>

## Що вміє

- **Показує, чим зайнятий Claude Code.** Друкує, читає й думає разом із ним, а після 5 хвилин тиші засинає.
- **Кличе тебе.** Коли чат закінчив або поставив запитання, маскот стрибає чи махає, а в хмаринці написано, який це чат.
- **Стежить за всіма локальними чатами.** Чат, що працює, завжди важливіший за той, що закінчив.
- **Живий.** Його можна взяти мишкою й упустити, погладити або просто дивитися, як він гуляє панеллю завдань.
- **Не заважає.** Ховається в повноекранних іграх і відео, кліки проходять крізь порожнє місце навколо нього.
- **Приватний.** Працює без інтернету й нічого нікуди не надсилає.
- **Без залежностей.** Потрібен лише сам Python.

## Анімації

<table>
<tr>
<td align="center" width="25%"><img src="docs/code.gif" width="130" alt=""><br>Пише код, ганяє команди</td>
<td align="center" width="25%"><img src="docs/read.gif" width="130" alt=""><br>Читає код, гуглить</td>
<td align="center" width="25%"><img src="docs/think.gif" width="130" alt=""><br>Думає</td>
<td align="center" width="25%"><img src="docs/ask.gif" width="130" alt=""><br>Має запитання до тебе</td>
</tr>
<tr>
<td align="center" width="25%"><img src="docs/done.gif" width="130" alt=""><br>Готово!</td>
<td align="center" width="25%"><img src="docs/walk.gif" width="130" alt=""><br>Гуляє, поки чекає на промпт</td>
<td align="center" width="25%"><img src="docs/sleep.gif" width="130" alt=""><br>Спить</td>
<td align="center" width="25%"><img src="docs/love.gif" width="130" alt=""><br>Ти його погладив</td>
</tr>
</table>

## Встановлення

Потрібні Windows, [Python 3.9+](https://www.python.org/downloads/) (в інсталяторі постав галочку **Add python.exe to PATH**), [Git](https://git-scm.com/downloads) і Claude Code.

```powershell
git clone https://github.com/kernelfoxx/vibecoding-pet.git
cd vibecoding-pet
pythonw pet.py
```

Маскот з’явиться в правому нижньому куті. Щоб одразу побачити всі анімації, закрий його й запусти `python pet.py --demo`.

## Керування

- **Навести мишку:** чим зайнятий Claude, токени та правки за сьогодні.
- **Клік:** погладити. Якщо він тебе кличе, клік означає «побачив».
- **Перетягнути:** перенести в інше місце або на інший монітор.
- **Правий клік:** розмір, мова, прогулянки, звук, запуск із Windows, вихід.

## Мова

Англійська, російська та українська. Спочатку береться з Windows, змінюється в меню за правим кліком.

## Якщо щось не так

**Маскота немає**<br>
Він ховається, поки щось відкрито на весь екран. Якщо річ не в цьому, запусти `python pet.py` і подивися помилку або зазирни в `pet.log`.

**Спить, хоча чат працює**<br>
Він бачить лише чати на цьому комп’ютері. Логи хмарних сесій і чатів на claude.ai лежать не в тебе.

**Перестав запускатися з Windows**<br>
Якщо ти переніс теку, вимкни й знову ввімкни цей пункт у меню.

## Як це працює

Claude Code зберігає логи сесій у `~/.claude/projects`. Раз на секунду маскот дочитує нові рядки. `watcher.py` розуміє, що відбувається, `sprites.py` малює, `pet.py` робить усе інше. Тести: `python -m unittest`.

---

Хочеш такого самого маскота в профілі Discord? Дивись [Vibecoding RPC](https://github.com/kernelfoxx/vibecoding-rpc-art/blob/main/README.ua.md).

Неофіційний фанатський проєкт, не пов’язаний з Anthropic. Ліцензія: [MIT](LICENSE).
