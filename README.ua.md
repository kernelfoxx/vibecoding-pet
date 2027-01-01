<div align="center">

# Vibecoding Pet

Піксельний маскот, який живе на робочому столі, працює разом із Claude Code і кличе тебе, коли все готово.

<a href="README.md">English</a> · <a href="README.ru.md">Русский</a> · <b>Українська</b>

<a href="https://kernelfoxx.github.io/vibecoding-pet/?lang=ua"><b>Сайт</b></a>

<img src="docs/preview-ua.gif" width="640" alt="Vibecoding Pet">

</div>

## Що вміє

- **Показує, чим зайнятий Claude Code.** Друкує, читає й думає разом із ним, а після 5 хвилин тиші засинає.
- **Кличе тебе.** Коли чат закінчив або поставив запитання, маскот стрибає чи махає, а в хмаринці написано, який це чат.
- **Стежить за всіма локальними чатами.** Чат, що працює, завжди важливіший за той, що закінчив.
- **Живе на твоїх вікнах.** Сам на них застрибує, їде разом із вікном, коли ти його рухаєш, і падає, якщо закрити.
- **Із фізикою.** Його можна схопити й жбурнути: відскакує від країв екрана, сплющується під час падіння, і в нього паморочиться голова.
- **Росте.** Токени, які пише Claude, підвищують рівень і відкривають шапки.
- **Одягає каску,** коли Claude читає 5 і більше файлів за раз.
- **Втомлюється разом із Claude.** Через пів години роботи без перерви пітніє, через годину йде пити каву.
- **Кладе коробку на стос,** коли Claude робить `git commit`, і **запускає ракету** на `git push`.
- **Повільно повертається і дивиться на тебе,** якщо Claude каже «готово», а тести впали.
- **Із характером.** Очі стежать за мишкою, а сам він танцює, п’є каву, грає в м’ячик та інколи балакає.
- **Не заважає.** Ховається в повноекранних іграх і відео, кліки проходять крізь порожнє місце навколо нього.
- **Приватний.** Працює без інтернету й нічого нікуди не надсилає.
- **Без залежностей.** Потрібен лише сам Python.

## Анімації

<table>
<tr>
<td align="center" width="25%"><img src="docs/code.gif" width="130" alt=""><br>Пише код</td>
<td align="center" width="25%"><img src="docs/run.gif" width="130" alt=""><br>Ганяє команди</td>
<td align="center" width="25%"><img src="docs/read.gif" width="130" alt=""><br>Читає код</td>
<td align="center" width="25%"><img src="docs/search.gif" width="130" alt=""><br>Гуглить</td>
</tr>
<tr>
<td align="center" width="25%"><img src="docs/agents.gif" width="130" alt=""><br>Роздає задачі агентам</td>
<td align="center" width="25%"><img src="docs/think.gif" width="130" alt=""><br>Думає</td>
<td align="center" width="25%"><img src="docs/ask.gif" width="130" alt=""><br>Має запитання до тебе</td>
<td align="center" width="25%"><img src="docs/done.gif" width="130" alt=""><br>Готово!</td>
</tr>
<tr>
<td align="center" width="25%"><img src="docs/sleep.gif" width="130" alt=""><br>Спить</td>
<td align="center" width="25%"><img src="docs/dizzy.gif" width="130" alt=""><br>Ти надто сильно його кинув</td>
<td align="center" width="25%"><img src="docs/dance.gif" width="130" alt=""><br>Танцює</td>
<td align="center" width="25%"><img src="docs/coffee.gif" width="130" alt=""><br>П’є каву</td>
</tr>
</table>

## Шапки та кольори

<img src="docs/looks.gif" width="768" alt="">

Десять шапок і сім кольорів. Дві шапки доступні одразу, решта відкриваються з рівнями. Ще дві треба заслужити: нічний ковпак за роботу після опівночі та каску за 100 правок за день. Типово він вдягається за сезоном: на зимові свята в шапку Санти.

## Встановлення

### Windows

1. Завантаж **[VibecodingPet.exe](https://github.com/kernelfoxx/vibecoding-pet/releases/latest/download/VibecodingPet.exe)**.
2. Поклади в теку, де він лежатиме постійно, і відкрий. Python не потрібен.

Windows може написати, що захистила ваш комп’ютер, бо файл не має платного підпису. Якщо довіряєш проєкту, натисни **Докладніше → Усе одно запустити**. Файл збирає з цього коду [GitHub Actions](https://github.com/kernelfoxx/vibecoding-pet/actions), а його SHA-256 є на [сторінці релізу](https://github.com/kernelfoxx/vibecoding-pet/releases/latest).

### Mac (бета)

1. Завантаж версію для **[Apple silicon](https://github.com/kernelfoxx/vibecoding-pet/releases/latest/download/VibecodingPet-mac-apple-silicon.zip)** (M1 і новіші) або **[Intel](https://github.com/kernelfoxx/vibecoding-pet/releases/latest/download/VibecodingPet-mac-intel.zip)**. Який у тебе Mac, написано в меню Apple → «Про цей Mac».
2. Розпакуй, перенеси **VibecodingPet** у «Програми» й відкрий. Python не потрібен.

Першого разу macOS його заблокує, бо застосунок не має платного підпису. Якщо довіряєш проєкту, відкрий **Системні параметри → Приватність і безпека** й натисни **Усе одно відкрити**.

Версія для Mac нова. Якщо щось не так, [напиши в issues](https://github.com/kernelfoxx/vibecoding-pet/issues).

### З вихідного коду

Потрібні Windows або macOS, [Python 3.9+](https://www.python.org/downloads/) (на Windows постав в інсталяторі галочку **Add python.exe to PATH**), [Git](https://git-scm.com/downloads) і Claude Code.

```powershell
git clone https://github.com/kernelfoxx/vibecoding-pet.git
cd vibecoding-pet
pythonw pet.py
```

На Mac останній рядок такий: `python3 pet.py`.

Маскот з’явиться в правому нижньому куті. Щоб одразу побачити всі анімації, закрий його й запусти `python pet.py --demo`.

## Керування

- **Навести мишку:** чим зайнятий Claude, токени та правки за сьогодні, рівень.
- **Клік:** погладити. Якщо він тебе кличе, клік означає «побачив».
- **Подвійний клік:** танець.
- **Схопити й відпустити:** перенести, жбурнути або поставити на вікно.
- **Правий клік:** шапки, кольори, ігри, розмір, мова, звук і запуск разом із комп’ютером. Там же вимикаються прогулянки, лазіння по вікнах і балачки.

## Мова

Англійська, російська та українська. Спочатку береться із системи, змінюється в меню за правим кліком.

## Якщо щось не так

**Маскота немає**<br>
Він ховається, поки щось відкрито на весь екран. Якщо річ не в цьому, запусти `python pet.py` і подивися помилку або зазирни в `pet.log`. Якщо в тебе `.exe`, лог і налаштування лежать у `%LOCALAPPDATA%\VibecodingPet`. У застосунку для Mac це `~/Library/Application Support/VibecodingPet`.

**Спить, хоча чат працює**<br>
Він бачить лише чати на цьому комп’ютері. Логи хмарних сесій і чатів на claude.ai лежать не в тебе.

**Перестав запускатися разом із комп’ютером**<br>
Якщо ти переніс теку або застосунок, вимкни й знову ввімкни цей пункт у меню.

## Як це працює

Claude Code зберігає логи сесій у `~/.claude/projects`. Раз на секунду маскот дочитує нові рядки. `watcher.py` розуміє, що відбувається, `sprites.py` і `bubble.py` малюють, `desktop_win.py` і `desktop_mac.py` спілкуються із системою, `progress.py` рахує рівні, `pet.py` зв’язує все разом. Тести: `python -m unittest`.

---

Хочеш такого самого маскота в профілі Discord? Дивись [Vibecoding RPC](https://github.com/kernelfoxx/vibecoding-rpc-art/blob/main/README.ua.md).

Неофіційний фанатський проєкт, не пов’язаний з Anthropic. Ліцензія: [MIT](LICENSE).
