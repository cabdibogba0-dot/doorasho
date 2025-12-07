#!/usr/bin/env python3
"""
Simple Election System (CLI)
Isticmaal: python election.py
Kaliya Python standard library.
Xogtu waxay ku jirtaa 'election.json' isla folder-kan.
"""

import json
import os
import hashlib
import getpass
import datetime

DB_FILE = "election.json"

def load_db():
    if not os.path.exists(DB_FILE):
        return {"election_name": None, "candidates": {}, "voters": {}, "votes": {}, "created_at": None}
    with open(DB_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_db(db):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=2, ensure_ascii=False)

def hash_pin(pin):
    return hashlib.sha256(pin.encode("utf-8")).hexdigest()

def create_election(db):
    name = input("Gali magaca doorashada: ").strip()
    if not name:
        print("Magac waa la rabaa.")
        return
    db["election_name"] = name
    db["created_at"] = datetime.datetime.utcnow().isoformat() + "Z"
    db["candidates"] = {}
    db["voters"] = {}
    db["votes"] = {}
    save_db(db)
    print(f"Doorashada '{name}' waa la abuuray.")

def add_candidate(db):
    if db.get("election_name") is None:
        print("Fadlan marka hore abuuro doorasho.")
        return
    cid = input("Candidate ID (gaaban): ").strip()
    if not cid:
        print("ID lama ogola.")
        return
    if cid in db["candidates"]:
        print("Candidate ID hore ayuu u jiray.")
        return
    name = input("Magaca musharaxa: ").strip()
    party = input("Xisbiga (ikhtiyaari): ").strip()
    db["candidates"][cid] = {"name": name, "party": party, "created_at": datetime.datetime.utcnow().isoformat()+"Z"}
    save_db(db)
    print(f"Musharax '{name}' (ID: {cid}) waa la daray.")

def register_voter(db):
    vid = input("Voter ID (e.g., national id): ").strip()
    if not vid:
        print("ID lama ogola.")
        return
    if vid in db["voters"]:
        print("Voter horay ayuu u diiwaan gashanaa.")
        return
    # isticmaal getpass si PIN u qarsoonaado
    pin = getpass.getpass("Geli PIN (ama password) codbixiyaha: ").strip()
    if not pin:
        print("PIN lama ogola.")
        return
    hashed = hash_pin(pin)
    db["voters"][vid] = {"pin_hash": hashed, "registered_at": datetime.datetime.utcnow().isoformat()+"Z", "has_voted": False}
    save_db(db)
    print(f"Voter '{vid}' waa la diiwaan gashaday.")

def cast_vote(db):
    if db.get("election_name") is None:
        print("Doorasho lama abuuran. Fadlan abuuro doorasho marka hore.")
        return
    vid = input("Geli Voter ID: ").strip()
    if vid not in db["voters"]:
        print("Voter ID ma jiro ama lama diiwaan gelin.")
        return
    if db["voters"][vid].get("has_voted"):
        print("Voter-kan hore ayuu u codeeyay. Labo jeer ma codeyn karo.")
        return
    pin = getpass.getpass("Geli PIN: ").strip()
    if hash_pin(pin) != db["voters"][vid]["pin_hash"]:
        print("PIN khalad ah.")
        return
    print("Musharaxiinta la heli karo:")
    for cid, info in db["candidates"].items():
        print(f"  {cid} : {info['name']} ({info.get('party','')})")
    choice = input("Geli Candidate ID aad dooneyso in aad codka siiso: ").strip()
    if choice not in db["candidates"]:
        print("Candidate ID khalad ah.")
        return
    # diiwaan gelin codka - keydinta votes sida {cid: [list of voter ids]} si loo hubiyo
    db["votes"].setdefault(choice, []).append({"voter_id": vid, "time": datetime.datetime.utcnow().isoformat()+"Z"})
    db["voters"][vid]["has_voted"] = True
    save_db(db)
    print(f"Codkaaga waa la diiwaan geliyey: {db['candidates'][choice]['name']}")

def tally(db):
    if db.get("election_name") is None:
        print("Doorasho lama abuuran.")
        return
    counts = {cid: len(vlist) for cid, vlist in db.get("votes", {}).items()}
    # ensure every candidate is shown even if 0
    for cid in db["candidates"]:
        counts.setdefault(cid, 0)
    # sort by votes descending
    sorted_counts = sorted(counts.items(), key=lambda kv: kv[1], reverse=True)
    print(f"Natiijada Doorashada: {db['election_name']}")
    total_votes = sum(counts.values())
    print(f"Total votes cast: {total_votes}")
    for cid, cnt in sorted_counts:
        info = db["candidates"].get(cid, {})
        name = info.get("name", "<Unknown>")
        party = info.get("party", "")
        print(f"  {cid} - {name} ({party}) : {cnt} votes")
    if sorted_counts:
        top_cid, top_votes = sorted_counts[0]
        print(f"\nHoggaamiye hadda: {db['candidates'][top_cid]['name']} ({top_votes} votes)")

def export_results(db):
    out = "results.txt"
    with open(out, "w", encoding="utf-8") as f:
        f.write(f"Election: {db.get('election_name')}\n")
        f.write(f"Created at: {db.get('created_at')}\n\n")
        counts = {cid: len(vlist) for cid, vlist in db.get("votes", {}).items()}
        for cid in db["candidates"]:
            counts.setdefault(cid, 0)
        for cid, cnt in sorted(counts.items(), key=lambda kv: kv[1], reverse=True):
            info = db["candidates"].get(cid, {})
            f.write(f"{cid} - {info.get('name','<Unknown>')} ({info.get('party','')}) : {cnt}\n")
    print(f"Natiijooyinka waa la dhoofiyey: {out}")

def reset_db(db):
    confirm = input("Ma hubtaa inaad tirtirayso dhammaan xogta? (haa/haye): ").strip().lower()
    if confirm in ("haa","h"):
        if os.path.exists(DB_FILE):
            os.remove(DB_FILE)
        new = {"election_name": None, "candidates": {}, "voters": {}, "votes": {}, "created_at": None}
        save_db(new)
        print("Xogtii waa la tirtiray.")
        return new
    else:
        print("Waxba lagama bedelin.")
        return db

def show_menu():
    print("\n--- Menu ---")
    print("1. Abuur doorasho (Create election)")
    print("2. Ku dar musharax (Add candidate)")
    print("3. Diiwaangeli codbixiye (Register voter)")
    print("4. Codee (Cast vote)")
    print("5. Soo bandhig natiijo (Tally)")
    print("6. Dhoofin natiijo (Export results)")
    print("7. Dib u dhig / Tirtir DB (Reset DB)")
    print("0. Ka bax (Exit)")
    return input("Dooro: ").strip()

def main():
    db = load_db()
    print("=== Simple Election System (Python only) ===")
    if db.get("election_name"):
        print(f"Doorashada hadda jirta: {db['election_name']}")
    while True:
        choice = show_menu()
        if choice == "1":
            create_election(db)
            db = load_db()
        elif choice == "2":
            add_candidate(db)
            db = load_db()
        elif choice == "3":
            register_voter(db)
            db = load_db()
        elif choice == "4":
            cast_vote(db)
            db = load_db()
        elif choice == "5":
            tally(db)
        elif choice == "6":
            export_results(db)
        elif choice == "7":
            db = reset_db(db)
        elif choice == "0":
            print("Mahadsanid — Exit.")
            break
        else:
            print("Doorasho aan sax ahayn. Fadlan isku day mar kale.")

if __name__ == "__main__":
    main()
