"""
Delete EMPTY Tidal playlists that you created.

What it does:
  1. Signs you in to Tidal (you approve the login in your own browser).
  2. Lists every playlist you created and finds the ones with 0 tracks and 0 videos.
  3. Saves that list to empty_tidal_playlists.csv next to this script.
  4. Shows you the list and does nothing until you type DELETE.
  5. Re-checks each playlist is still empty right before deleting it.

Playlists with any songs or videos in them are never touched.
Playlists you follow but didn't create are never touched.
Deleted Tidal playlists cannot be recovered.

Setup (one time):   python3 -m pip install tidalapi
Run:                python3 delete_empty_tidal_playlists.py
"""

import csv
import os
import sys
import time

try:
    import tidalapi
    from tidalapi.playlist import UserPlaylist
except ImportError:
    print("The tidalapi package isn't installed. Run this first:\n")
    print("    python3 -m pip install tidalapi\n")
    sys.exit(1)

HERE = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(HERE, "empty_tidal_playlists.csv")
PAGE_SIZE = 50


def sign_in():
    session = tidalapi.Session()
    print("\nA Tidal sign-in link will appear below.")
    print("Open it in your browser, sign in to Tidal, and approve the login.")
    print("This window will continue on its own once you've approved.\n")
    session.login_oauth_simple()
    if not session.check_login():
        print("Sign-in didn't complete. Run the script again to retry.")
        sys.exit(1)
    return session


def my_playlists(session):
    """Every playlist the signed-in user created, across all pages."""
    user = session.user
    found = {}
    offset = 0
    while True:
        page = user.playlist_and_favorite_playlists(offset=offset, limit=PAGE_SIZE)
        if not page:
            break
        for pl in page:
            # UserPlaylist = created by you. Followed playlists are skipped.
            if isinstance(pl, UserPlaylist):
                found[pl.id] = pl
        print(f"  ...checked {offset + len(page)} playlists so far")
        if len(page) < PAGE_SIZE:
            break
        offset += PAGE_SIZE
    return list(found.values())


def is_empty(pl):
    return pl.num_tracks == 0 and pl.num_videos == 0


def main():
    session = sign_in()
    print("\nSigned in. Looking through your playlists...")

    mine = my_playlists(session)
    empty = sorted((p for p in mine if is_empty(p)), key=lambda p: (p.name or "").lower())

    print(f"\nYou created {len(mine)} playlists. {len(empty)} of them are empty.\n")
    if not empty:
        print("Nothing to delete.")
        return

    with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["name", "id", "created", "link"])
        for p in empty:
            w.writerow([p.name, p.id, p.created, p.listen_url])

    for i, p in enumerate(empty, 1):
        print(f"  {i:>3}. {p.name}")
    print(f"\nThis list is saved at: {CSV_PATH}")

    print("\nThese empty playlists will be PERMANENTLY deleted from Tidal.")
    answer = input("Type DELETE (in capitals) to go ahead, or anything else to cancel: ")
    if answer.strip() != "DELETE":
        print("Cancelled. Nothing was deleted.")
        return

    deleted, skipped, failed = 0, 0, []
    for i, p in enumerate(empty, 1):
        try:
            fresh = session.playlist(p.id)  # re-check right before deleting
            if not is_empty(fresh):
                print(f"  [{i}/{len(empty)}] SKIPPED (no longer empty): {p.name}")
                skipped += 1
                continue
            if fresh.delete():
                print(f"  [{i}/{len(empty)}] deleted: {p.name}")
                deleted += 1
            else:
                print(f"  [{i}/{len(empty)}] FAILED: {p.name}")
                failed.append(p.name)
        except Exception as e:
            print(f"  [{i}/{len(empty)}] FAILED: {p.name} ({e})")
            failed.append(p.name)
        time.sleep(0.5)  # be gentle with Tidal's servers

    print(f"\nDone. Deleted {deleted}, skipped {skipped}, failed {len(failed)}.")
    if failed:
        print("Run the script again to retry the ones that failed.")


if __name__ == "__main__":
    main()
