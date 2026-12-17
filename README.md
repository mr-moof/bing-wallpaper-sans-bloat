# Bing Wallpaper Sans Bloat

Sets the Bing image of the day as your Windows desktop wallpaper, once a day, then exits.

It replaces Microsoft's Bing Wallpaper app, which stays running all day with an embedded Edge
runtime (on one laptop: 7 processes, ~330 MB, and about 3 CPU-hours in 1.6 days) just to change
a picture. This script runs for about a second a day and keeps nothing resident.

## What it does

- Reads today's image from Bing's public feed (`HPImageArchive.aspx`, market `en-US`).
- Downloads the 4K (`_UHD.jpg`) version once and checks it is a complete JPEG.
- Sets it as the wallpaper. Your fit setting (Fill, Fit, and so on) is left alone.
- Keeps the 14 most recent images in `%LOCALAPPDATA%\BingDailyWallpaper` (~50 MB) and deletes older ones.
- On failure, appends one line to `error.log` in that folder and exits 1.

No search box, no news, no "learn more". Python standard library only.

## Install

Needs Python 3 on Windows. `register_task.ps1` assumes `C:\Python314\pythonw.exe`; edit the path
if yours differs.

```powershell
.\register_task.ps1
```

This creates the scheduled task **Bing Daily Wallpaper** for the current user:

- Runs daily at 07:00. Bing's en-US image changes at 08:00 UTC (02:00 CST / 03:00 CDT).
- If the PC is off or asleep at 07:00, it runs once at the next chance.
- A failed run (say, no network) is retried up to 3 times, an hour apart.

Run it now with `Start-ScheduledTask -TaskName 'Bing Daily Wallpaper'`.

## Uninstall

```powershell
Unregister-ScheduledTask -TaskName 'Bing Daily Wallpaper' -Confirm:$false
Remove-Item "$env:LOCALAPPDATA\BingDailyWallpaper" -Recurse
```

## Removing the Microsoft app

After this works, uninstall **Bing Wallpaper** from Settings > Apps. Its old installer can also
leave a daemon in `%TEMP%\bwp*\UnInstDaemon.exe`, a `BingWallpaperDaemon` entry under
`HKCU\Software\Microsoft\Windows\CurrentVersion\Run`, and a `BingWallpaper_DailyCheck_*`
scheduled task that runs the daemon with `--daily-app-recovery`. Remove those too.
