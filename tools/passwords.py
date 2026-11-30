"""
Job-portal password helper.

Each new job-portal account gets its own random password:
  * the PASSWORD goes into %USERPROFILE%\\JobApplyVault\\portal_passwords.csv (company, portal URL, username,
    password) - a folder outside the project that only your Windows account can open - plus a backup copy in
    Windows Credential Manager,
  * a LIST of accounts (company, portal URL, username, date - but NO passwords) goes to profile/accounts.csv,
  * the password is copied to your clipboard so you can paste it (Ctrl+V) into the form.
The password is never printed, so it doesn't end up in chat logs or terminal history.

Usage (run from the project folder):
  python tools/passwords.py new  --company "Koch" --url "https://koch.avature.net" [--username you@example.com]
  python tools/passwords.py get  --company "Koch"     # copies that password to the clipboard again
  python tools/passwords.py show --company "Koch"     # prints it (only when YOU want to see it)
  python tools/passwords.py list                      # accounts you have (no passwords)
  python tools/passwords.py open                      # open the password CSV in Excel
  python tools/passwords.py sync                      # copy Credential-Manager-only accounts into the CSV

You can also see/edit the saved passwords in Windows: Control Panel > Credential Manager >
Windows Credentials > entries starting with "job-apply:".
"""

import argparse
import csv
import secrets
import string
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import keyring  # python -m pip install keyring

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "profile" / "accounts.csv"  # no passwords - safe to keep in the project
# The readable password list lives OUTSIDE the project (so it never gets zipped, shared or pushed to GitHub
# with the code) in a folder only your Windows account can open.
VAULT_DIR = Path.home() / "JobApplyVault"
VAULT = VAULT_DIR / "portal_passwords.csv"
VAULT_FIELDS = ["company", "portal_url", "username", "password", "created_at", "notes"]
def _default_username() -> str:
    """Login email: $JOB_APPLY_EMAIL, else the Email row of profile/profile.md (profile/ is kept out of git)."""
    import os
    import re
    if os.environ.get("JOB_APPLY_EMAIL"):
        return os.environ["JOB_APPLY_EMAIL"]
    prof = ROOT / "profile" / "profile.md"
    if prof.exists():
        m = re.search(r"^\|\s*Email\s*\|\s*([^|\s]+)\s*\|", prof.read_text(encoding="utf-8"), re.M)
        if m:
            return m.group(1)
    return ""


DEFAULT_USERNAME = _default_username()
FIELDS = ["created_at", "company", "portal_url", "username", "credential_name", "notes"]

# Symbols most career portals accept. Ambiguous characters (0/O, 1/l/I) are left out.
LOWER = "abcdefghijkmnopqrstuvwxyz"
UPPER = "ABCDEFGHJKLMNPQRSTUVWXYZ"
DIGITS = "23456789"
SYMBOLS = "!@#$%*-_"


def generate(length: int = 16) -> str:
    """Random password with at least one lowercase, uppercase, digit and symbol."""
    pools = [LOWER, UPPER, DIGITS, SYMBOLS]
    chars = [secrets.choice(p) for p in pools]
    chars += [secrets.choice("".join(pools)) for _ in range(length - len(chars))]
    secrets.SystemRandom().shuffle(chars)
    return "".join(chars)


def credential_name(company: str) -> str:
    return "job-apply:" + company.strip().lower()


def to_clipboard(text: str) -> None:
    # Windows' built-in clip.exe; no trailing newline is sent.
    subprocess.run(["clip"], input=text.encode("utf-16-le"), check=True)


def read_index() -> list[dict]:
    if not INDEX.exists():
        return []
    with INDEX.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_row(row: dict) -> None:
    new = not INDEX.exists()
    with INDEX.open("a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerow(row)


def ensure_vault() -> None:
    """Create the vault folder and lock it so only the current Windows user can access it."""
    if not VAULT_DIR.exists():
        VAULT_DIR.mkdir(parents=True)
        user = subprocess.run(["whoami"], capture_output=True, text=True, check=True).stdout.strip()
        # Remove inherited permissions; grant full control to this user only (folder + everything inside).
        subprocess.run(["icacls", str(VAULT_DIR), "/inheritance:r", "/grant:r", f"{user}:(OI)(CI)F"],
                       capture_output=True, check=True)


def vault_rows() -> list[dict]:
    if not VAULT.exists():
        return []
    with VAULT.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def vault_upsert(row: dict) -> None:
    ensure_vault()
    rows = [r for r in vault_rows() if r["company"].lower() != row["company"].lower()]
    rows.append(row)
    rows.sort(key=lambda r: r["company"].lower())
    # utf-8-sig so Excel opens it cleanly
    with VAULT.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=VAULT_FIELDS)
        w.writeheader()
        w.writerows(rows)


def find_account(company: str) -> dict | None:
    name = credential_name(company)
    return next((r for r in read_index() if r["credential_name"] == name), None)


def cmd_new(a) -> None:
    name = credential_name(a.company)
    if keyring.get_password(name, a.username) and not a.force:
        sys.exit(f"An account for '{a.company}' already exists. Use 'get' to copy it, or add --force to replace it.")
    pw = generate(a.length)
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    keyring.set_password(name, a.username, pw)  # backup copy, encrypted by Windows
    vault_upsert({"company": a.company, "portal_url": a.url, "username": a.username,
                  "password": pw, "created_at": now, "notes": a.notes})
    if not find_account(a.company):
        write_row({"created_at": now, "company": a.company, "portal_url": a.url,
                   "username": a.username, "credential_name": name, "notes": a.notes})
    to_clipboard(pw)
    print(f"New {a.length}-character password saved for '{a.company}' (user {a.username}) in {VAULT} "
          f"and copied to the clipboard. Paste it into BOTH password fields with Ctrl+V.")


def cmd_sync(_a) -> None:
    """Copy any account that is only in Credential Manager into the vault CSV."""
    added = 0
    names = {r["company"].lower() for r in vault_rows()}
    for r in read_index():
        if r["company"].lower() in names:
            continue
        pw = keyring.get_password(r["credential_name"], r["username"])
        if pw:
            vault_upsert({"company": r["company"], "portal_url": r["portal_url"], "username": r["username"],
                          "password": pw, "created_at": r["created_at"], "notes": r["notes"]})
            added += 1
    print(f"Vault: {VAULT} ({added} account(s) added).")


def cmd_open(_a) -> None:
    if not VAULT.exists():
        sys.exit("No vault yet - create an account with 'new' first.")
    subprocess.run(["cmd", "/c", "start", "", str(VAULT)])


def _lookup(company: str) -> tuple[dict, str]:
    row = find_account(company)
    if not row:
        sys.exit(f"No account saved for '{company}'. Run 'list' to see saved accounts.")
    pw = keyring.get_password(row["credential_name"], row["username"])
    if pw is None:
        sys.exit(f"'{company}' is in accounts.csv but its password is missing from Credential Manager.")
    return row, pw


def cmd_get(a) -> None:
    row, pw = _lookup(a.company)
    to_clipboard(pw)
    print(f"Password for '{row['company']}' ({row['username']}, {row['portal_url']}) copied to the clipboard.")


def cmd_show(a) -> None:
    row, pw = _lookup(a.company)
    print(f"{row['company']} | {row['portal_url']} | {row['username']} | {pw}")


def cmd_list(_a) -> None:
    rows = read_index()
    if not rows:
        print("No accounts yet.")
    for r in rows:
        print(f"{r['created_at']} | {r['company']} | {r['portal_url']} | {r['username']}")


def main() -> None:
    p = argparse.ArgumentParser(description="Job-portal password helper")
    sub = p.add_subparsers(dest="cmd", required=True)

    n = sub.add_parser("new", help="create + save a password and copy it")
    n.add_argument("--company", required=True)
    n.add_argument("--url", required=True, help="the job portal / login page URL")
    n.add_argument("--username", default=DEFAULT_USERNAME)
    n.add_argument("--length", type=int, default=16)
    n.add_argument("--notes", default="")
    n.add_argument("--force", action="store_true", help="replace an existing password")
    n.set_defaults(func=cmd_new)

    for name, fn, text in [("get", cmd_get, "copy a saved password"), ("show", cmd_show, "print a saved password")]:
        s = sub.add_parser(name, help=text)
        s.add_argument("--company", required=True)
        s.set_defaults(func=fn)

    sub.add_parser("list", help="list saved accounts").set_defaults(func=cmd_list)
    sub.add_parser("sync", help="copy Credential Manager accounts into the vault CSV").set_defaults(func=cmd_sync)
    sub.add_parser("open", help="open the password CSV in Excel").set_defaults(func=cmd_open)

    a = p.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
