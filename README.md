<div align="center">

# Vibecoding Pet

A pixel mascot that lives on your desktop, works along with Claude Code and calls you when it is done.

<b>English</b> · <a href="README.ru.md">Русский</a> · <a href="README.ua.md">Українська</a>

<a href="https://kernelfoxx.github.io/vibecoding-pet/?lang=en"><b>Website</b></a>

<img src="docs/preview-en.gif" width="640" alt="Vibecoding Pet">

</div>

## What it does

- **Shows what Claude Code is doing.** Types, reads and thinks along with it, dozes off after 5 quiet minutes.
- **Calls you.** When a chat finishes or asks a question, the mascot jumps or waves, and a bubble says which chat it was.
- **Watches all local chats.** A working chat always comes before a finished one.
- **Lives on your windows.** Jumps onto them by itself, rides along when you move them and falls when you close them.
- **Has physics.** Pick it up and throw it: it bounces off the screen edges, squashes on landing and gets dizzy.
- **Grows.** Tokens written by Claude raise its level and unlock hats.
- **Wears a hard hat** when Claude reads 5 or more files in one go.
- **Gets tired with Claude.** Half an hour of work without a break and it sweats, an hour and it stops for coffee.
- **Packs a box** when Claude commits and **launches a rocket** when it pushes.
- **Turns around and stares at you** when Claude says it is done but the tests are failing.
- **Has character.** Its eyes follow the mouse, it dances, drinks coffee, plays ball and chats a little.
- **Stays out of the way.** Hides in fullscreen games and videos, clicks pass through the empty space around it.
- **Private.** Works offline and sends nothing anywhere.
- **No dependencies.** Only Python itself.

## Animations

<table>
<tr>
<td align="center" width="25%"><img src="docs/code.gif" width="130" alt=""><br>Writes code</td>
<td align="center" width="25%"><img src="docs/run.gif" width="130" alt=""><br>Runs commands</td>
<td align="center" width="25%"><img src="docs/read.gif" width="130" alt=""><br>Reads code</td>
<td align="center" width="25%"><img src="docs/search.gif" width="130" alt=""><br>Searches the web</td>
</tr>
<tr>
<td align="center" width="25%"><img src="docs/agents.gif" width="130" alt=""><br>Delegates to agents</td>
<td align="center" width="25%"><img src="docs/think.gif" width="130" alt=""><br>Thinks</td>
<td align="center" width="25%"><img src="docs/ask.gif" width="130" alt=""><br>Has a question for you</td>
<td align="center" width="25%"><img src="docs/done.gif" width="130" alt=""><br>Done!</td>
</tr>
<tr>
<td align="center" width="25%"><img src="docs/sleep.gif" width="130" alt=""><br>Sleeps</td>
<td align="center" width="25%"><img src="docs/dizzy.gif" width="130" alt=""><br>You threw it too hard</td>
<td align="center" width="25%"><img src="docs/dance.gif" width="130" alt=""><br>Dances</td>
<td align="center" width="25%"><img src="docs/coffee.gif" width="130" alt=""><br>Coffee break</td>
</tr>
</table>

## Hats and colors

<img src="docs/looks.gif" width="768" alt="">

Ten hats and seven colors. Two hats are there from the start, the rest open with levels. Two have to be earned: a nightcap for working after midnight and a hard hat for 100 edits in a day. By default it dresses for the season: a Santa hat in winter holidays.

## Installation

### Windows

1. Download **[VibecodingPet.exe](https://github.com/kernelfoxx/vibecoding-pet/releases/latest/download/VibecodingPet.exe)**.
2. Put it into a folder where it can stay and open it. No Python needed.

Windows may say “Windows protected your PC”, because the file is not signed with a paid certificate. If you trust the project, click **More info → Run anyway**. The file is built from this code by [GitHub Actions](https://github.com/kernelfoxx/vibecoding-pet/actions), and its SHA-256 is on the [release page](https://github.com/kernelfoxx/vibecoding-pet/releases/latest).

### Mac (beta)

1. Download it for **[Apple silicon](https://github.com/kernelfoxx/vibecoding-pet/releases/latest/download/VibecodingPet-mac-apple-silicon.zip)** (M1 and newer) or **[Intel](https://github.com/kernelfoxx/vibecoding-pet/releases/latest/download/VibecodingPet-mac-intel.zip)**. Which one you have: Apple menu → About This Mac.
2. Unzip it, move **VibecodingPet** to Applications and open it. No Python needed.

macOS will block it the first time, because the app is not signed with a paid certificate. If you trust the project, open **System Settings → Privacy & Security** and click **Open Anyway**.

The Mac version is new. If something is off, please [open an issue](https://github.com/kernelfoxx/vibecoding-pet/issues).

### From source

You need Windows or macOS, [Python 3.9+](https://www.python.org/downloads/) (on Windows tick **Add python.exe to PATH** in the installer), [Git](https://git-scm.com/downloads) and Claude Code.

```powershell
git clone https://github.com/kernelfoxx/vibecoding-pet.git
cd vibecoding-pet
pythonw pet.py
```

On a Mac the last line is `python3 pet.py`.

The mascot appears in the bottom right corner. To see every animation right away, quit it and run `python pet.py --demo`.

## Controls

- **Hover:** what Claude is doing, tokens and edits for today, level.
- **Click:** pet it. If it is calling you, the click means “got it”.
- **Double click:** dance.
- **Drag and release:** carry it, throw it, or put it on top of a window.
- **Right click:** hats, colors, games, size, language, sound and start with the computer. Walks, climbing and chatting can be turned off there.

## Language

English, Russian and Ukrainian. It follows the system at first, the right-click menu changes it.

## If something is wrong

**No mascot**<br>
It hides while something is fullscreen. Otherwise run `python pet.py` and read the error, or look into `pet.log`. If you use the `.exe`, the log and settings are in `%LOCALAPPDATA%\VibecodingPet`. For the Mac app that is `~/Library/Application Support/VibecodingPet`.

**It sleeps while a chat is working**<br>
It only sees chats on this computer. Cloud sessions and claude.ai chats keep their logs elsewhere.

**No longer starts with the computer**<br>
If you moved the folder or the app, turn the menu item off and on again.

## How it works

Claude Code keeps session logs in `~/.claude/projects`. Once a second the mascot reads the new lines. `watcher.py` works out what is happening, `sprites.py` and `bubble.py` draw, `desktop_win.py` and `desktop_mac.py` talk to the system, `progress.py` counts levels, `pet.py` ties it all together. Tests: `python -m unittest`.

---

Want the same mascot in your Discord profile? See [Vibecoding RPC](https://github.com/kernelfoxx/vibecoding-rpc-art).

Unofficial fan project, not affiliated with Anthropic. License: [MIT](LICENSE).
