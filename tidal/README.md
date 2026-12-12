# Delete empty Tidal playlists

`delete_empty_tidal_playlists.py` finds every **empty** playlist you created on Tidal (0 tracks and 0 videos) and deletes them in one go, after you confirm.

Tidal has no built-in way to delete many playlists at once, and tools like TuneMyMusic don't show empty playlists, so this script fills that gap.

## What it does

1. Signs you in to Tidal. You approve the login in your own browser, so your password never goes through the script.
2. Goes through all of your playlists and keeps only the ones **you created**. Playlists you follow are ignored.
3. Picks out the ones with **0 tracks and 0 videos**.
4. Saves that list to `empty_tidal_playlists.csv` (in the same folder as the script) and prints it on screen.
5. Stops and waits. **Nothing is deleted until you type `DELETE`.**
6. Right before deleting each playlist, checks again that it's still empty. Anything that has gained a song since the scan is skipped.

> ⚠️ **Deleting a Tidal playlist is permanent.** Tidal can't recover it. Read the list before you type `DELETE`.

## Requirements

- Python 3 (Macs usually have it already; check with `python3 --version`)
- The [`tidalapi`](https://github.com/EbbLabs/python-tidal) library (an unofficial, open-source Tidal library; there's no official public Tidal API for this)
- A Tidal account

## Setup (one time)

Open Terminal (Mac) or PowerShell (Windows) and install the library:

```bash
python3 -m pip install tidalapi
```

On Windows, use `py` instead of `python3`:

```powershell
py -m pip install tidalapi
```

## How to run it

1. Download `delete_empty_tidal_playlists.py` from this folder and put it somewhere easy, like your Desktop.
2. Open Terminal and go to that folder:
   ```bash
   cd ~/Desktop
   ```
3. Run the script:
   ```bash
   python3 delete_empty_tidal_playlists.py
   ```
   (Windows: `py delete_empty_tidal_playlists.py`)
4. A Tidal link appears. Open it in your browser, sign in, and approve the login. The script continues on its own.
5. The script shows how many playlists you created, how many are empty, and lists them by name. The same list is saved to `empty_tidal_playlists.csv`.
6. Check the count and scan the names. If it looks right, type `DELETE` (all capitals) and press Enter. Typing anything else cancels with nothing deleted.
7. It prints each playlist as it goes, then a summary: how many were deleted, skipped, and failed.

## If something goes wrong

| Problem | What to do |
|---|---|
| `The tidalapi package isn't installed` | Run the setup command above, then try again. |
| `pip: command not found` or similar | Make sure Python 3 is installed; use `python3 -m pip` (or `py -m pip` on Windows) rather than plain `pip`. |
| `Sign-in didn't complete` | The login link wasn't approved in time. Run the script again. |
| Some playlists say `FAILED` | Usually a temporary network or Tidal hiccup. Run the script again; it only picks up playlists that are still empty. |
| Script stops working after a Tidal change | Update the library: `python3 -m pip install --upgrade tidalapi` |

## Notes

- Safe to run more than once. Each run rescans from scratch.
- It waits half a second between deletions to avoid hammering Tidal's servers, so 179 playlists takes about two minutes.
- `empty_tidal_playlists.csv` is a record of what was targeted (name, id, created date, link). It's ignored by git so it won't get committed by accident.
