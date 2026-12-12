# scripts

A collection of small, handy scripts. Each one lives in its own folder with a README explaining what it does and how to run it.

| Script | What it does |
|---|---|
| [tidal/delete_empty_tidal_playlists.py](tidal/) | Finds and deletes empty Tidal playlists you created, after you review the list and confirm. |
| [scan-tools/nmaptocsv.py](scan-tools/) | Converts nmap normal or grepable output into a CSV (third-party, LGPL v3). |
| [scan-tools/scanconvert.py](scan-tools/) | Splits masscan XML results into one host list per open port, ready to feed to nmap. |
| [scan-tools/sslscan_csv.py](scan-tools/) | Runs sslscan over a list of targets and collects the accepted TLS ciphers into a CSV. |
| [web-fuzzer/runner.sh](web-fuzzer/) | "Fizzy Hunter" — parallel web content fuzzer; requests a target plus a wordlist and groups results by HTTP status. |
