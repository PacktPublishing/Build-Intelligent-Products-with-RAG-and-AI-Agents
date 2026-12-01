#!/usr/bin/env python3
"""Read-only RLS check using two existing accounts with synthetic roast history.

Run from chapter-07-production after saving at least one roast per account.
This script signs in and queries Supabase; it makes no model calls or writes.
"""

from getpass import getpass
import os
from pathlib import Path
import sys
import tomllib

CHAPTER_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CHAPTER_ROOT))

from auth import create_supabase_client, sign_in


class IsolationCheckError(ValueError):
    """A fixed, credential-free check failure safe to show in the terminal."""


def check_isolation(first_client, first_user, second_client, second_user):
    """Require nonempty, owner-only results from two unfiltered queries."""
    if first_user.id == second_user.id:
        raise IsolationCheckError("Use two distinct accounts.")

    counts = []
    for client, user in [(first_client, first_user), (second_client, second_user)]:
        # Deliberately no .eq('user_id', ...): the database must enforce ownership.
        rows = client.table("roasts").select("id,user_id").execute().data
        if not rows:
            raise IsolationCheckError("Save at least one synthetic roast for each account first.")
        if any(row.get("user_id") != user.id for row in rows):
            raise IsolationCheckError("Isolation failed: a query returned another owner's row.")
        counts.append(len(rows))
    return tuple(counts)


def main():
    try:
        path = CHAPTER_ROOT / ".streamlit" / "secrets.toml"
        values = tomllib.loads(path.read_text()) if path.exists() else {}
        url = os.environ.get("SUPABASE_URL") or values.get("SUPABASE_URL", "")
        key = os.environ.get("SUPABASE_KEY") or values.get("SUPABASE_KEY", "")
        # A privileged key would invalidate the check. Use a current publishable key.
        if not isinstance(key, str) or not key.strip().startswith("sb_publishable_"):
            print("Use a Supabase publishable key (sb_publishable_), never a secret or service-role key.")
            return 1

        clients, users = [], []
        for number in (1, 2):
            email = input(f"Account {number} email: ")
            password = getpass(f"Account {number} password: ")
            client = create_supabase_client(url, key)
            users.append(sign_in(client, email, password))
            clients.append(client)
        counts = check_isolation(clients[0], users[0], clients[1], users[1])
        print(f"PASS: unfiltered selects returned only owned rows ({counts[0]}, {counts[1]}).")
        return 0
    except IsolationCheckError as exc:
        print(f"FAIL: {exc}")
        return 1
    except Exception as exc:
        # Provider errors can contain request details. Do not print credentials or rows.
        print(f"Check could not complete ({type(exc).__name__}); verify configuration and account access.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
