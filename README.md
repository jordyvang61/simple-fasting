<div align="center">

<img src="docs/icon.svg" width="112" alt="">

# Simple Fasting

**A clean, simple fasting timer for Android.**<br>
No ads. No accounts. No upsells.

[![Latest version](https://img.shields.io/github/v/release/jordyvang61/simple-fasting?label=version&style=flat-square&color=5BD66F&labelColor=30363D)](https://github.com/jordyvang61/simple-fasting/releases/latest)
![Android 8 or newer](https://img.shields.io/badge/Android-8%2B-6FB7FF?style=flat-square&labelColor=30363D)
[![MIT licence](https://img.shields.io/badge/licence-MIT-C9A2FF?style=flat-square&labelColor=30363D)](LICENSE)

[![Download for Android](https://img.shields.io/badge/Download_for_Android-5BD66F?style=for-the-badge&logo=android&logoColor=0B0D0E)](https://github.com/jordyvang61/simple-fasting/releases/latest)

<br>

<img src="docs/app-setup.png" width="30%" alt="Simple Fasting ready to start">&nbsp;&nbsp;
<img src="docs/app-running.png" width="30%" alt="An active fast with elapsed time, the current stage and what’s next">&nbsp;&nbsp;
<img src="docs/app-stages.png" width="30%" alt="The fasting stages you can read at any time">

</div>

## Why I made this

I wanted to tell an app when I finished my last meal and see how long I'd been fasting. I didn't want to fill out a questionnaire or follow a personalised plan. I was just curious about what might be happening in my body as the hours went by.

Some apps covered the big changes, but I could check back six or eight hours later and still be reading the same paragraph. I wanted to know what was happening in between, like why hunger can come and go even when I haven't eaten.

So I used current research on fasting in adults to put together a more detailed timeline. I paid particular attention to the first day, when I find it hardest to stick with a fast. Having something new to read every few hours helps keep me motivated.

## How it works

1. **Tap Start.** Choose **Start now** or **Set start time** to pick a past or future date and time.
2. **Check the dial.** The white dot moves clockwise from the top. The bright arc marks your current stage. Tap the card below the dial to read about it.
3. **Tap End fast** when you're done. Confirm to clear the timer.

For a future start, the dial stays at zero until the time you picked. The timer starts automatically, even if the app is closed. Tap the time below the dial to change it, or tap **Cancel start** to clear a scheduled start.

## Features

- **A large, easy-to-read timer** that keeps your place when you close the app or restart your phone
- **A 24-hour dial** that starts a new lap every day while the timer keeps counting total hours
- **25 stages across seven days**, including ten in the first 24 hours
- **Up next** shows the next stage and roughly how long until you reach it
- **What you might feel** at each stage, alongside what your body is doing
- **All stages available from the start** through the ⓘ button, which opens at the stage you're in

## What changes during a fast?

Why can hunger come in waves? Where does your blood glucose come from between meals? When does your body start using more fat for energy?

Tap a stage to read the whole explanation on one screen.

<div align="center">
<img src="docs/app-reading.png" width="320" alt="A stage article with the key change first and more detail below">
</div>

The times are approximate. These processes overlap, and your last meal and activity can shift the timing. The app measures elapsed time only. The seven days describe the guide's coverage, not a recommended fasting duration.

## Install

1. On your phone, open the [latest release](https://github.com/jordyvang61/simple-fasting/releases/latest) and download the file ending in `.apk`.
2. Open the file. If Android asks, allow installs from your browser or file manager.
3. Tap **Install**.

> [!NOTE]
> Android may show a warning because the app isn't from the Play Store.
> Updates aren't automatic. To update, install the newer version over the old one.

## Privacy

Simple Fasting works offline and requests no permissions. It saves only your start time on your phone and clears it when you end the fast.

## For developers

<details>
<summary><b>Build it yourself</b></summary>

<br>

A small Java activity hosts the offline interface in Android System WebView. Android handles the time and date pickers. No Gradle or third-party runtime libraries are required.

You'll need Windows, PowerShell 7, Python 3.10 or newer, JDK 17 and the Android SDK with platform 35 and build-tools 35.0.0.

```powershell
./build.ps1 -Jdk "C:\path\to\jdk-17" -Sdk "C:\path\to\android-sdk"
```

You can also set `JAVA_HOME` and `ANDROID_HOME` and run `./build.ps1`. The script generates the offline page, builds `SimpleFasting.apk` and verifies the signature. It creates a local test key on the first run. Keep that key private. A local build signed with your own key can't update the published APK.

To preview the interface, run `python prepare.py` and open `assets/index.html`. Edit `app.html` for the interface or `stages.txt` for the stage text, then regenerate the page.

The optional browser checks use Python Playwright and Brave at its default Windows install location. Run `python -m pip install playwright` and then `python check.py` after generating the page.

</details>

Found a bug or have an idea? [Open an issue](https://github.com/jordyvang61/simple-fasting/issues).

For a repeating work and rest timer, try [Simple Intervals](https://github.com/jordyvang61/simple-intervals).

## Licence

Free to use, change and share under the [MIT licence](LICENSE).
