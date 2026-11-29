# Cyber301-Automation-Project

## Project selected
A **weekly temporary files clean-up**, built from two chapters of
[Automate the Boring Stuff with Python](https://automatetheboringstuff.com/) by Al Sweigart:
**Organizing Files** (walking folders with `os.walk()` and deleting files) and
**Keeping Time, Scheduling Tasks, and Launching Programs** (running a script on a schedule).

## What the script does
`temp_cleanup.py` goes through the system temp folder (or any folder you pick) and:

- Deletes files that have not been changed in more than 7 days (you can change the number)
- Removes folders that are left empty
- Skips files that are in use instead of crashing
- Logs what it deleted and how much space it freed to `cleanup_log.txt`
- Has a `--dry-run` mode that shows what it would delete without deleting anything

Clearing out old temp files saves disk space, and it also removes leftover installers and
downloads that malware sometimes uses as a hiding spot.

## How to run it
Requires Python 3 and no extra packages.

```
python temp_cleanup.py --dry-run         # preview, deletes nothing
python temp_cleanup.py                   # clean the temp folder
python temp_cleanup.py --days 14         # only files older than 14 days
python temp_cleanup.py --folder "C:\Users\me\Downloads\old"
```

### Running it automatically every week
**Windows (Task Scheduler):** open Command Prompt and run this, changing the path to where you
saved the script. It runs every Sunday at 9 PM.

```
schtasks /create /tn "Weekly Temp Cleanup" /tr "python C:\path\to\temp_cleanup.py" /sc weekly /d SUN /st 21:00
```

**macOS or Linux (cron):** run `crontab -e` and add this line for every Sunday at 9 PM.

```
0 21 * * 0 python3 /path/to/temp_cleanup.py
```

## Sample output
Test run on a folder with four files older than 7 days and one new file:

```
[2026-11-29 04:30:11] DRY RUN started on /tmp/test (files older than 7 days)
[2026-11-29 04:30:11] Would delete 4 files, freeing 6.3 KB. Skipped 0 files that were in use.
[2026-11-29 04:30:11] CLEANUP started on /tmp/test (files older than 7 days)
[2026-11-29 04:30:11] Deleted 4 files, freeing 6.3 KB. Skipped 0 files that were in use.
```

Afterwards only the new file was left, and the empty subfolder was removed.

## Challenges I ran into
- **Files in use.** Windows locks some temp files while programs are running, which threw a
  `PermissionError`. I wrapped the delete in `try`/`except` so the script skips them and keeps going.
- **Empty folders.** Deleting the files left empty folders behind. Using `os.walk()` with
  `topdown=False` visits the deepest folders first, so they can be removed once they are empty.
- **Not deleting too much.** Deleting the whole temp folder can break programs that are using
  it, so the script only removes files older than a set number of days, and I added a dry run
  to check before deleting anything.

## Improvements and modifications
- Added an age limit (`--days`) instead of deleting everything
- Added a `--dry-run` safety mode
- Logs every run with a timestamp so you can see it ran each week
- Shows how much disk space was freed
- Works on Windows, macOS and Linux by using `tempfile.gettempdir()` to find the temp folder
