<div align="center">

# Vibecoding Pet

A pixel mascot that lives on your desktop, works along with Claude Code and calls you when it is done.

<b>English</b> · <a href="README.ru.md">Русский</a> · <a href="README.ua.md">Українська</a>

<img src="docs/preview-en.gif" width="640" alt="Vibecoding Pet">

</div>

## What it does

- **Shows what Claude Code is doing.** Types, reads and thinks along with it, dozes off after 5 quiet minutes.
- **Calls you.** When a chat finishes or asks a question, the mascot jumps or waves, and a bubble says which chat it was.
- **Watches all local chats.** A working chat always comes before a finished one.
- **Is alive.** Pick it up with the mouse and drop it, pet it, or just watch it stroll along the taskbar.
- **Stays out of the way.** Hides in fullscreen games and videos, clicks pass through the empty space around it.
- **Private.** Works offline and sends nothing anywhere.
- **No dependencies.** Only Python itself.

## Animations

<table>
<tr>
<td align="center" width="25%"><img src="docs/code.gif" width="130" alt=""><br>Writes code, runs commands</td>
<td align="center" width="25%"><img src="docs/read.gif" width="130" alt=""><br>Reads code, searches the web</td>
<td align="center" width="25%"><img src="docs/think.gif" width="130" alt=""><br>Thinks</td>
<td align="center" width="25%"><img src="docs/ask.gif" width="130" alt=""><br>Has a question for you</td>
</tr>
<tr>
<td align="center" width="25%"><img src="docs/done.gif" width="130" alt=""><br>Done!</td>
<td align="center" width="25%"><img src="docs/walk.gif" width="130" alt=""><br>Strolls while waiting for a prompt</td>
<td align="center" width="25%"><img src="docs/sleep.gif" width="130" alt=""><br>Sleeps</td>
<td align="center" width="25%"><img src="docs/love.gif" width="130" alt=""><br>You petted it</td>
</tr>
</table>

## Installation

You need Windows, [Python 3.9+](https://www.python.org/downloads/) (tick **Add python.exe to PATH** in the installer), [Git](https://git-scm.com/downloads) and Claude Code.

```powershell
git clone https://github.com/kernelfoxx/vibecoding-pet.git
cd vibecoding-pet
pythonw pet.py
```

The mascot appears in the bottom right corner. To see every animation right away, quit it and run `python pet.py --demo`.

## Controls

- **Hover:** what Claude is doing, tokens and edits for today.
- **Click:** pet it. If it is calling you, the click means “got it”.
- **Drag:** carry it to another place or monitor.
- **Right click:** size, language, walks, sound, start with Windows, quit.

## Language

English, Russian and Ukrainian. It follows Windows at first, the right-click menu changes it.

## If something is wrong

**No mascot**<br>
It hides while something is fullscreen. Otherwise run `python pet.py` and read the error, or look into `pet.log`.

**It sleeps while a chat is working**<br>
It only sees chats on this computer. Cloud sessions and claude.ai chats keep their logs elsewhere.

**It no longer starts with Windows**<br>
If you moved the folder, turn the menu item off and on again.

## How it works

Claude Code keeps session logs in `~/.claude/projects`. Once a second the mascot reads the new lines. `watcher.py` works out what is happening, `sprites.py` draws, `pet.py` does everything else. Tests: `python -m unittest`.

---

Want the same mascot in your Discord profile? See [Vibecoding RPC](https://github.com/kernelfoxx/vibecoding-rpc-art).

Unofficial fan project, not affiliated with Anthropic. License: [MIT](LICENSE).
