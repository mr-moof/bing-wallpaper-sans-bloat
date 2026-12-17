# Registers "Bing Daily Wallpaper": runs bing_wallpaper.py once a day at 07:00
# (Bing's en-US image rolls over at 08:00 UTC = 02:00 CST / 03:00 CDT). If the PC is
# off or asleep at 07:00 it runs once at the next opportunity. A failed run
# (exit 1, e.g. offline) is retried up to 3 times, an hour apart.
# Re-running this script replaces the task.

$script = Join-Path $PSScriptRoot 'bing_wallpaper.py'
$action = New-ScheduledTaskAction -Execute 'C:\Python314\pythonw.exe' -Argument "-I `"$script`""
$trigger = New-ScheduledTaskTrigger -Daily -At '07:00'
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 5) -RestartCount 3 -RestartInterval (New-TimeSpan -Hours 1)
$principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive -RunLevel Limited

Register-ScheduledTask -TaskName 'Bing Daily Wallpaper' -Action $action -Trigger $trigger -Settings $settings `
    -Principal $principal -Description "Sets the Bing image of the day as wallpaper. Source: $PSScriptRoot" -Force
