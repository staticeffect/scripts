# Scan tools

Two small helpers for turning port-scan output into something easier to work with.

| Script | Input | Output |
|---|---|---|
| `nmaptocsv.py` | Nmap normal (`-oN`) or grepable (`-oG`) output | A CSV with one row per open port |
| `scanconvert.py` | Scanner XML output (see below) | One text file per port, listing the hosts that have that port open |

> ⚠️ **Both scripts are written for Python 2** (they date from 2018). They won't run on Python 3 as-is. Most current systems ship only Python 3, so check what you have first with `python2 --version`.

---

## nmaptocsv.py

Converts Nmap results into a CSV you can open in Excel, sort, filter, or drop into a report.

**Credit and license:** this is [nmaptocsv](https://github.com/maaaaz/nmaptocsv) v1.2 by Thomas Debize, released under the GNU LGPL v3. The original copyright and license header are kept at the top of the file. The upstream project has newer versions that support Python 3 and Nmap XML. If you need those, use the upstream project.

### Usage

Run the scan with normal or grepable output:

```bash
nmap -sV -oN scan.txt 10.0.0.0/24
# or
nmap -sV -oG scan.gnmap 10.0.0.0/24
```

Convert it:

```bash
python2 nmaptocsv.py -i scan.txt -o scan.csv
```

Without `-i` it reads from standard input, and without `-o` it prints to the screen, so this works too:

```bash
cat scan.txt | python2 nmaptocsv.py
```

### Options

| Option | What it does |
|---|---|
| `-i FILE`, `--input FILE` | Nmap output file to read (standard input if left out) |
| `-o FILE`, `--output FILE` | CSV file to write (prints to screen if left out) |
| `-f FORMAT`, `--format FORMAT` | Which columns to include, joined with `-`. Default: `ip-fqdn-port-protocol-service-version` |
| `-d CHAR`, `--delimiter CHAR` | Column separator. Default is `;`. Use `-d ","` for a normal comma CSV |
| `-n`, `--no-newline` | Don't put a blank line between hosts |
| `-s`, `--skip-header` | Don't write the header row |

Columns you can use in `-f`: `fqdn`, `hop_number`, `ip`, `mac_address`, `mac_vendor`, `port`, `protocol`, `os`, `script`, `service`, `version`.

Example: a comma-separated sheet with IP, port, service, and OS, no blank lines between hosts:

```bash
python2 nmaptocsv.py -i scan.txt -o scan.csv -d "," -n -f ip-port-service-os
```

Only **open** (and `open|filtered`) ports are included.

---

## scanconvert.py

Takes a scan's XML output and splits the hosts out by open port, writing one file per port. Handy for feeding a follow-up tool a clean list of every host with, say, port 445 open.

### Input format

It expects XML where **each `<host>` entry has one address and one open port**, which is how **masscan** writes its XML output (`masscan -oX`). Regular Nmap XML lists hosts differently, so it won't parse correctly with this script.

### Usage

```bash
masscan -p80,443,445 10.0.0.0/24 -oX results.xml
python2 scanconvert.py results.xml
```

It writes files named after the input file and the port, in the same folder:

```
results-port80.list
results-port443.list
results-port445.list
```

Each file has one IP address per line.

### Optional: safer XML parsing

If the `defusedxml` package is installed, the script uses it to protect against malicious XML files. Without it, the script prints a notice and falls back to Python's built-in parser, which works but doesn't have that protection. To install it:

```bash
python2 -m pip install defusedxml
```

### Known quirk

If you run it with no file name, it crashes with an `IndexError` instead of a friendly message. Just give it a file.
