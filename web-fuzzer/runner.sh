#!/usr/bin/env bash
#
# Fizzy Hunter 0.5 - a simple parallel web content fuzzer.
#
# You give it a target URL and pick a wordlist; it requests the target
# plus each wordlist entry in parallel with curl and reports what came
# back, grouped by HTTP status.
#
# Requires: bash, curl, and GNU parallel.
#   macOS:         brew install parallel
#   Debian/Ubuntu: sudo apt install parallel
#   Kali:          already installed
#
# Usage: ./runner.sh

# Resolve paths relative to this script, so it works from anywhere and
# on any machine (no hardcoded home directory).
SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
LIST_DIR="$SCRIPT_DIR/List-folder"
LOG_DIR="$SCRIPT_DIR/logs"

# Current browser User-Agent (updated from the 2019 Firefox 45 string).
UA='Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0'

# How many requests to run at once.
JOBS=17

# Colors
NN=$(echo -e "\e[0;0;0m")   # reset
RD=$(echo -e "\e[1;31m")    # red (banner)
X97=$(echo -e "\e[0;97m")   # white  - 401/403
W35=$(echo -e "\e[1;35m")   # magenta - 5xx
X98=$(echo -e "\e[0;92m")   # green  - 200

# Scratch files, cleaned up on exit.
URLS=$(mktemp -t url-$$.XXXXXXXXXX)
TMP=$(mktemp -t tmp-$$.XXXXXXXXXX)
trap 'rm -f "$URLS" "$TMP"' EXIT

# Check for required tools up front.
for tool in curl parallel; do
    if ! command -v "$tool" >/dev/null 2>&1; then
        echo "Error: '$tool' is not installed. See the notes at the top of this script." >&2
        exit 1
    fi
done

#######################################################################
echo ''
echo "${RD}===============================================${NN}"
echo "${RD}------------Fizzy Hunter 0.5-------------------${NN}"
echo "${RD}===============================================${NN}"
echo ''
#######################################################################

# Let the user pick a wordlist from the List-folder directory.
fzfl(){
    if [ ! -d "$LIST_DIR" ]; then
        echo "Error: wordlist folder not found at $LIST_DIR" >&2
        exit 1
    fi
    prompt="Please select a fuzzer file:"
    options=( $(find "$LIST_DIR" -maxdepth 1 -type f -print0 | xargs -0) )
    if [ ${#options[@]} -eq 0 ]; then
        echo "Error: no wordlists found in $LIST_DIR" >&2
        exit 1
    fi
    PS3="$prompt "
    select opt in "${options[@]}" "Quit" ; do
        if (( REPLY == 1 + ${#options[@]} )) ; then
            exit
        elif (( REPLY > 0 && REPLY <= ${#options[@]} )) ; then
            echo "You picked $opt which is file $REPLY"
            break
        else
            echo "Invalid option. Try another one."
        fi
    done
}

#######################################################################
read -p "Enter the target URL: " TRG
X=$(echo "$TRG" | sed -e "s/\/*$//g")   # strip trailing slashes
echo -e "TARGET IS SET $X"

fzfl

# Build the full URL list: target + each wordlist entry.
while IFS= read -r i; do
    echo "$X$i" >> "$URLS"
done < "$opt"

echo ""
echo -e "Fetching URLs"
echo "==================================================================================================="

cat "$URLS" | parallel -j"$JOBS" -q -k --linebuffered \
    curl --write-out 'Status:%{http_code}  \t %{size_download}  \t  - %{url_effective}\n' \
    -H "User-Agent: $UA" \
    --compressed -skL --max-time 5 -o /dev/null | tee -a "$TMP"

echo "==================================================================================================="
echo ""

# Group results by status, de-duplicating by response size.
OK=$(grep -e "^Status:200" "$TMP" | awk '!seen[$2]++' | sort -u)
DENIED=$(grep -e "^Status:401" -e "^Status:403" "$TMP" | awk '!seen[$2]++' | sort -u)
ERR=$(grep -e "^Status:50" "$TMP" | awk '!seen[$2]++' | sort -u)

echo -e "$X97"; echo "$DENIED"; echo ""
echo -e "$W35"; echo "$ERR"; echo ""
echo -e "$X98"; echo "$OK"; echo -e "$NN"

# Optionally save the full run to a timestamped log.
read -p "Save full results to a log file? [y/N] " SAVE
if [[ "$SAVE" =~ ^[Yy]$ ]]; then
    mkdir -p "$LOG_DIR"
    DOMAIN=$(echo "$X" | cut -d'/' -f3 | sed -e 's/www\.//g')
    LOGFILE="$LOG_DIR/${DOMAIN}-$(date +%Y%m%d-%H%M%S).log"
    cp "$TMP" "$LOGFILE"
    echo "Saved to $LOGFILE"
fi
