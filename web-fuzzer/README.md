# Fizzy Hunter — web content fuzzer

`runner.sh` is a small bash web-directory/file fuzzer. You give it a target URL and pick a wordlist; it requests the target plus every entry in that wordlist, in parallel, and reports what came back grouped by HTTP status (200s, 401/403s, 5xx).

## Requirements

- `bash`
- `curl`
- [GNU parallel](https://www.gnu.org/software/parallel/)

Install parallel if you don't have it:

| System | Command |
|---|---|
| macOS (Homebrew) | `brew install parallel` |
| Debian / Ubuntu | `sudo apt install parallel` |
| Kali | already installed |

## Usage

```bash
./runner.sh
```

It will:

1. Ask for the target URL (e.g. `https://example.com`).
2. Show a numbered menu of the wordlists in `List-folder/`. Type the number of the one you want.
3. Fire the requests and print results grouped by status, de-duplicated by response size so near-identical pages don't flood the output.
4. Offer to save the full run to a timestamped log in `logs/`.

## Wordlists

The `List-folder/` directory holds ~45 fuzzing lists (common directories, filenames by platform, backup files, and so on). Pick whichever fits the target — for example `TopCommon.lst` for a quick pass, or `Filenames-PHP-Full.lst` against a PHP app.

## What changed from the 2019 version

The script was tidied up so it runs on any machine and is a bit more robust, without changing how it works:

- **No hardcoded paths.** The old version pointed at `/Users/bgravois/Documents/bash_fuzzer/` and `/root/logs/`. It now finds its wordlists and writes logs relative to the script, so it runs wherever you put it.
- **Current User-Agent.** Updated from Firefox 45 (2016) to Firefox 128.
- **Checks for curl and parallel** at startup and tells you if one is missing.
- **Cleans up its temp files** on exit.
- **Optional logging** instead of the old always-on log paths that required root.

## Note

This is an offensive security tool. Only run it against systems you own or have written permission to test.
