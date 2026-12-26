[README.md](https://github.com/user-attachments/files/36874306/README.md)
# Muse Wake Word

**dev by F4k3M4n** — https://github.com/F4k3M4n

[Italiano](README.it.md) · English

Say your assistant's name and your Windows PC opens Muse in your chosen Chromium browser (Brave, Chrome, Opera, Edge, Vivaldi, or Automatic), starts the voice call, and leaves only the avatar in a small desktop window.

Audio is processed **only on your PC** with [Vosk](https://alphacephei.com/vosk/): nothing is recorded and nothing is sent to the internet.

## What it does

- Listens locally for **your assistant's name**, chosen by you on first run (write it as it is pronounced). No name is preset; it listens only for that name.
- Interface and speech model in **Italian or English** (IT/EN buttons in the widget).
- **Tooltips everywhere**: hover any button or field to see what it does, in your language. For example, "Calibrate button" explains the 5 seconds to put the mouse over the call button.
- Reuses an already-open Muse tab in the chosen browser and closes duplicate Muse tabs, keeping one.
- Strict sequence: duplicate Muse tabs are closed and verified, the call button is waited for until really visible and clicked, the call is confirmed from the browser microphone (button still visible = missed click, it retries; never Avatar PiP without a started call), then the avatar window opens.
- Puts the avatar in a clean picture-in-picture window **with no title bar**, hides the browser off-screen, and shows a thought bubble only with the real activity text written in the Muse page (never chat messages, never generic/invented text: if the page does not say it is working, nothing is shown).
- Pauses listening automatically during the call and resumes by itself afterwards. When the call ends, the avatar window closes, the browser comes back, and the Muse tab of the call is closed.
- **Show <browser>** brings the browser back at any time; **Pause listening**, **Calibrate button** and **Reset** and **Hide** are in the widget too (Reset restarts clean, like closing and reopening, keeping name/language/browser/calibration). Once setup is complete the panel starts hidden in the Windows system tray (bottom right): click the Muse icon to reopen/close it, right-click for the full menu (Open panel, Pause/Resume, Reset, Show browser, Close); the panel X hides it to the tray.
- Checks at every step: after every tab closing it verifies Muse still exists; if no Muse tab is left it reopens muse.ai by URL and waits for the button; the call button is checked continuously and clicked as soon as it becomes visible.
- GitHub button opens the author's profile: https://github.com/F4k3M4n

## Requirements

- Windows PC with a microphone
- A Chromium browser: Brave, Chrome, Opera, Edge or Vivaldi
- [Python](https://www.python.org/downloads/) with **"Add python.exe to PATH"** ticked during installation
- A Muse account on [muse.ai](https://muse.ai)
- Internet only for the first installation (libraries + the speech model of your chosen language only, about 50 MB)

## Install (step by step)

1. Download and extract this project.
2. Double-click **`INSTALLA.bat`**, choose your language, and wait. It installs the Python libraries and downloads ONLY the Vosk speech model of the chosen language (Italian -> only Italian, English -> only English) and saves the language. If you later switch language in the widget, it asks to download only the missing model. It also asks whether to start automatically with Windows.
3. Install the Avatar PiP extension in the **same browser** you select in the widget: Chrome `chrome://extensions`, Brave `brave://extensions`, Opera `opera://extensions`, Edge `edge://extensions`, Vivaldi `vivaldi://extensions`. Enable **Developer mode**, click **Load unpacked**, and select the **`avatar-pip`** folder.
4. Double-click **`AVVIA.bat`**. The **Muse Wake Word** widget opens at the top-left of the desktop.
5. First run guides you: choose **IT/EN**, write your **assistant name** as it is pronounced, and click **Save name**.
6. Calibrate the call button once: open muse.ai in the chosen browser, click **Calibrate button**, and put the mouse exactly over the call-start button within 5 seconds. Do not touch the mouse until calibration finishes.
7. Say your assistant's name and pause briefly. The call should open by itself.

## Configuration

Settings live in `config.json`, created automatically (no name preset). Useful keys:

- `nome_assistente` / `parola`: assistant name and listened word (set from the widget).
- `lingua`: `"it"` or `"en"`.
- `github_url`: page opened by the GitHub button (default https://github.com/F4k3M4n).
- `confidenza_minima`: recognition threshold. Higher (0.85–0.9) means fewer false starts; lower (0.6–0.65) means it hears you more easily. Never set it to `0`.

Your personal `config.json`, calibration images, logs (`muse_log.txt`), and speech models are excluded by `.gitignore`: do not commit them.

## Privacy and honest limits

- **Windows + Chromium browser only** (Brave/Chrome/Opera/Edge/Vivaldi; Automatic picks the one already open with Muse, otherwise the first installed; updating stays on Brave). Speech recognition is local; no audio is saved or sent anywhere.
- Call detection checks whether the chosen browser is using the microphone in the Windows registry (yes/no only, no audio is read). Any microphone use in that browser pauses listening.
- The call button is found by image matching plus calibrated coordinates. If muse.ai changes its layout, or you change zoom/resolution, recalibrate.
- Choose a name the speech model can recognize, written as pronounced. Very unusual names may not be heard reliably.
- The browser is moved almost completely off-screen, not minimized, so the avatar keeps moving. A tiny 120×2 pixel strip stays visible above the taskbar.
- Unofficial project, not affiliated with Anthropic, Muse, any browser vendor, or Vosk.

## Versions

Current: program **v3.4**, Avatar PiP extension **v2.8**

## License

No license has been chosen yet. Until one is added, all rights are reserved by the author.

## Licenza

Nessuna licenza è stata ancora scelta. Finché non viene aggiunta, tutti i diritti sono riservati all'autore.
