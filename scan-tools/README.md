# Scan tools

Two helpers for a fast-sweep-then-deep-scan workflow: use **masscan** to find open ports across a huge range quickly, split the results by port with **scanconvert.py**, run **nmap** on just those hosts, then turn nmap's results into a spreadsheet with **nmaptocsv.py**.

| Script | Input | Output |
|---|---|---|
| `scanconvert.py` | masscan XML output (`-oX`) | One text file per open port, listing the hosts that have it open, ready for `nmap -iL` |
| `nmaptocsv.py` | nmap normal (`-oN`) or grepable (`-oG`) output | A CSV with one row per open port |
| `sslscan_csv.py` | a text file of targets (one IP/host per line) | A CSV of the accepted TLS ciphers per target |

All three run on **Python 3**. Nothing else needs to be installed (see the optional `defusedxml` note below).

---

## The full workflow

```bash
# 1. Fast sweep with masscan for the ports you care about
sudo masscan -p80,443,445 10.0.0.0/8 --rate 10000 -oX results.xml

# 2. Split the results into one host list per port
python3 scanconvert.py results.xml
#   wrote results-port80.list (1520 hosts)
#   wrote results-port443.list (1388 hosts)
#   wrote results-port445.list (212 hosts)

# 3. Deep-scan just those hosts with nmap
nmap -iL results-port445.list -p445 -sV -sC -oA port445

# 4. Turn nmap's results into a spreadsheet
python3 nmaptocsv.py -i port445.nmap -o port445.csv -d ","
```

`-oA` in step 3 saves nmap's normal (`.nmap`), grepable (`.gnmap`) and XML output at once. `nmaptocsv.py` can read the `.nmap` or `.gnmap` file.

---

## scanconvert.py

Reads masscan's XML output and writes one file per open port, with one IP per line.

### Usage

```bash
python3 scanconvert.py results.xml
```

The output files go in the same folder as the input, named after it:

```
results-port80.list
results-port443.list
results-port445.list
results-port53-udp.list   <- UDP ports get a -udp suffix
```

### Details

- Each IP appears only once per file, even if masscan reported it more than once (for example, when you use `--banners`).
- Only ports masscan marked **open** are included.
- If no open ports are found, the script says so and writes nothing.

### Optional: safer XML parsing

If the `defusedxml` package is installed, the script uses it to guard against malicious XML files. That matters when you parse files from a source you don't control. Without it, the script prints a notice and uses Python's built-in parser, which works fine on your own scan output.

```bash
python3 -m pip install defusedxml
```

---

## nmaptocsv.py

Converts nmap results into a CSV you can open in Excel, sort, filter, or drop into a report.

**Credit and license:** this is [nmaptocsv](https://github.com/maaaaz/nmaptocsv) v1.2 by Thomas Debize, released under the GNU LGPL v3. The original copyright and license header are kept at the top of the file. This copy was ported from Python 2 to Python 3 with no change in behavior. The upstream project has newer versions that also read nmap XML (`-oX`).

### Usage

```bash
python3 nmaptocsv.py -i scan.nmap -o scan.csv
```

Without `-i` it reads from standard input, and without `-o` it prints to the screen:

```bash
cat scan.gnmap | python3 nmaptocsv.py
```

### Options

| Option | What it does |
|---|---|
| `-i FILE`, `--input FILE` | nmap output file to read (standard input if left out) |
| `-o FILE`, `--output FILE` | CSV file to write (prints to screen if left out) |
| `-f FORMAT`, `--format FORMAT` | Which columns to include, joined with `-`. Default: `ip-fqdn-port-protocol-service-version` |
| `-d CHAR`, `--delimiter CHAR` | Column separator. Default is `;`. Use `-d ","` for a normal comma CSV |
| `-n`, `--no-newline` | Don't put a blank line between hosts |
| `-s`, `--skip-header` | Don't write the header row |

Columns you can use in `-f`: `fqdn`, `hop_number`, `ip`, `mac_address`, `mac_vendor`, `port`, `protocol`, `os`, `script`, `service`, `version`.

Example: a comma-separated sheet with IP, port, service, version and NSE script output, no blank lines between hosts:

```bash
python3 nmaptocsv.py -i port445.nmap -o port445.csv -d "," -n -f ip-port-service-version-script
```

Only **open** (and `open|filtered`) ports are included. Hosts are sorted by IP address.

---

## sslscan_csv.py

Runs [`sslscan`](https://github.com/rbsec/sslscan) against a list of targets and collects the **accepted** TLS ciphers into a single CSV — handy for reviewing or reporting on TLS configs across many hosts at once.

### Usage

Put one target per line in a text file (IP or hostname, optionally `host:port`):

```
www.example.com
93.184.216.34
mail.example.com:465
```

Then run:

```bash
python3 sslscan_csv.py targets.txt
```

It writes `sslscan.csv` in the current directory:

```
Target,Protocol,Cipher,Bits
www.example.com,TLSv1.2,ECDHE-RSA-AES256-GCM-SHA384,256
www.example.com,TLSv1.3,TLS_AES_256_GCM_SHA384,256
```

### Requirements

- `sslscan` installed and on your PATH (`brew install sslscan`, `sudo apt install sslscan`, or already on Kali).
- Rejected ciphers and non-cipher lines are ignored. If a target can't be scanned, it's skipped with a note and the run continues.

### What changed from the 2017 version

The original (moved here from the old `SSLScan-to-CSV` repo) was Python 2 and had a few issues; this version:

- **Runs on Python 3** — `subprocess` output is now decoded from bytes before parsing.
- **Actually runs** — the original had typographic "smart quotes" pasted into the code, which Python can't parse.
- **Handles modern sslscan** — strips terminal colour codes so the columns line up.
- **Writes a proper CSV** with a header row (via Python's `csv` module) instead of a hand-built string.
- **Fails more gracefully** — a clear message if `sslscan` isn't installed, and a skipped target doesn't kill the whole run.

Only run this against hosts you own or have permission to test.
