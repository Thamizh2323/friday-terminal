# FRIDAY Terminal

![FRIDAY Terminal preview](screenshots/friday-terminal.webp)













A customizable Linux terminal built with Python, GTK 3, and VTE, designed for developers and everyday productivity.

<!-- Add your privacy-redacted screenshot at screenshots/friday-terminal.webp, then uncomment the line below.
![FRIDAY Terminal preview](screenshots/friday-terminal.webp)
-->

FRIDAY combines a two-line, Git-aware Bash prompt with customizable wallpapers and practical shortcuts. It runs alongside your existing terminal without modifying your `~/.bashrc`.

I built FRIDAY to make my terminal more personal without sacrificing readability. Built-in blur and darkness controls let you adjust your wallpaper without using an external image editor.

## Features

- Customizable terminal name and wallpaper.
- Independent background blur and darkness controls.
- Tabbed interface with keyboard shortcuts and text search.
- Two-line Bash prompt with Git branch information.
- Up to 20,000 lines of scrollback per tab.
- Built-in Bash aliases for everyday tasks.
- User-level installation without changing the default system terminal.

## Technology stack

| Technology | Purpose |
| --- | --- |
| Python 3 | Application logic |
| GTK 3 | Graphical interface |
| VTE | Terminal emulation |
| Pillow | Image processing |
| Bash | Shell, prompt, and aliases |

## Installation on Ubuntu

You need a Linux desktop, Bash, and the system version of Python 3 with GTK 3, VTE, and Pillow. On Ubuntu, open your usual terminal and install the dependencies.

```bash
sudo apt update
sudo apt install bash git python3 python3-pil python3-gi python3-gi-cairo \
  gir1.2-gtk-3.0 gir1.2-vte-2.91 fonts-ubuntu
```

Extract the ZIP or open your local copy of the repository. From the folder containing `terminal.py`, run the following command.

```bash
./terminal.py
```

If extracting the ZIP removed executable permissions, run `chmod +x terminal.py install.sh` and try again.

You can use the app directly from this folder for as long as you like. If you want to launch it from your desktop’s applications menu, run the installer once from the same folder.

```bash
./install.sh
```

Run the installer as your regular user. It copies the app into your home directory and adds **FRIDAY Terminal** to the applications menu. It leaves your system’s default terminal unchanged.

## Appearance customization

Open the **☰** menu in the top-right corner and choose **Appearance**.

1. Enter a name of up to 28 characters. If you enter `Nova`, the title becomes **Nova Terminal** and the prompt shows `yourname@Nova`.
2. Click **Choose picture…** and select a local image. A landscape photo usually works well in a wide terminal window.
3. Use **Blur** to soften details behind the letters. Increase **Darkness** if bright areas still make the text hard to read.
4. Check the sample prompt in the preview, then click **Save**. Choose **Cancel** to keep your previous settings.

The title and wallpaper change in the current window immediately. Press Enter at an idle Bash prompt to see the new name. Reopen any other FRIDAY windows to refresh their titles and backgrounds. The applications menu entry stays **FRIDAY Terminal** so you can always find it.

**Restore defaults** brings back the FRIDAY name, the bundled wallpaper, blur level 3, and 65% darkness. Click **Save** to keep those settings.

### Choosing a wallpaper

FRIDAY fills the window without stretching the picture. It crops from the edges when the window and image have different proportions, so a subject near the center is more likely to stay visible as you resize the window.

For a busy street photo, try increasing the blur first. For a bright sky or a snowy landscape, start with darkness. The two controls work independently, so you can keep a sharp image and still dim it enough to read the prompt.

FRIDAY accepts images that Pillow can open, including PNG and JPEG, up to 50 megapixels. It saves a local copy of your chosen picture with the longest side limited to 2,560 pixels. The original file stays untouched. You can move it after saving your settings.

## Working in FRIDAY

Each new tab opens an interactive Bash shell in your home directory. The first line of the prompt shows your username, the terminal name, and your current directory. Inside a Git repository, it also shows the branch name or a short commit ID if you’re in detached HEAD mode. The second line gives you the full width of the window for your command.

Right-click inside a tab to copy, paste, select all text, find text, or open another tab. Each tab keeps up to 20,000 lines of scrollback.

### Keyboard shortcuts

| Action | Shortcut |
| --- | --- |
| Open a tab | `Ctrl+Shift+T` |
| Close the current tab with confirmation | `Ctrl+Shift+W` |
| Open a window | `Ctrl+Shift+N` |
| Go to the previous or next tab | `Ctrl+Page Up` or `Ctrl+Page Down` |
| Copy selected text | `Ctrl+Shift+C` |
| Paste from the clipboard | `Ctrl+Shift+V` |
| Find text in the current tab | `Ctrl+Shift+F` |
| Zoom in or out | `Ctrl+=` or `Ctrl+-` |
| Reset zoom | `Ctrl+0` |

Holding down a letter types it once by default. To allow repeated characters, open **☰** and clear **Block held letter repeats**. This setting applies to the current window.

### Bash aliases

FRIDAY loads your own `~/.bashrc` first, then sets its prompt and the aliases below. If you already use one of these names, the FRIDAY definition takes precedence in this shell. You can edit the `bashrc` file in the copy of FRIDAY you run to change or remove an alias.

| Alias | What it does |
| --- | --- |
| `..` | Move up one directory |
| `la` | List files, including hidden ones, with sizes and permissions |
| `gs` | Show a compact Git status with the current branch |
| `lg` | Show the last 20 Git commits as a graph |
| `dfh` | Show disk space on the root filesystem |
| `ports` | List listening TCP ports |
| `ff` | Show system information with Fastfetch |
| `bt` | Open the btop resource monitor |

Fastfetch and btop are optional. You only need them if you use `ff` or `bt`.

## Files and settings

| Path | Contents |
| --- | --- |
| `~/.local/share/friday/` | Installed application files and bundled wallpaper |
| `~/.local/share/applications/friday.desktop` | Desktop launcher |
| `~/.config/friday/settings` | Saved name, wallpaper reference, blur, and darkness |
| `~/.config/friday/*.png` | Local copies of custom wallpapers |

The installed app and the project folder share the same appearance settings. They have separate copies of the code. If you’re changing the source, run `./terminal.py` from the project folder to test your edits.

The main window, tabs, and keyboard shortcuts live in `terminal.py`. The appearance dialog and image processing live in `appearance.py`. The `bashrc` file defines the prompt and aliases, and `install.sh` uses `friday.desktop.in` to create the launcher.

## Troubleshooting

**The installer says FRIDAY already exists.**

The installer stops if it finds an existing app directory or launcher. To try a newer version, run `./terminal.py` from the new project folder. To replace the installed copy, close FRIDAY, move the existing app directory and launcher to a backup location, then run `./install.sh` again.

**Python reports that gi or PIL is missing.**

Check that you installed the Ubuntu packages above. Run `./terminal.py` directly so it uses `/usr/bin/python3`. A Python virtual environment may have a different set of packages.

**The wallpaper won’t open.**

Try a PNG or JPEG under 50 megapixels. If the file is larger, export a smaller copy first. If a saved wallpaper becomes unavailable, FRIDAY falls back to the bundled wallpaper.

## Uninstall

Close FRIDAY and open another terminal. If you used the installer, the commands below remove the launcher and the files it installed. Back up any local edits you want to keep first.

```bash
app="$HOME/.local/share/friday"
rm -f "$HOME/.local/share/applications/friday.desktop"
rm -f "$app/terminal.py" "$app/appearance.py" "$app/bashrc" "$app/madara.png"
rmdir "$app" 2>/dev/null || true
```

These commands leave your project folder, backups, and appearance settings in place. If you also want to remove saved preferences and wallpaper copies, review `~/.config/friday/` and delete that folder. If you only ran the app from the project folder, there’s no launcher to uninstall.

## License

The original source code of FRIDAY Terminal is licensed under the [MIT License](LICENSE).

Third-party dependencies and artwork remain subject to their respective licenses and copyright terms. The MIT license does not grant rights to third-party artwork. Only distribute wallpaper images for which you have the necessary permissions.
