"""Rebuild the ZBT league site's public data files from the Sleeper API.
Usage: python3 -I refresh_data.py OUT_DIR
Writes OUT_DIR/data/league.json, OUT_DIR/data/week-N.json and OUT_DIR/data/issues.json.
Issues come from issues/week-N.json next to this script (see ISSUE_FORMAT.md).
Public Sleeper data only. Never put GM notes or trade plans in here."""
import json, sys, os, re, glob, datetime, urllib.request
LID = "1312300819000881152"
B = "https://api.sleeper.app/v1"
HERE = os.path.dirname(os.path.abspath(__file__))
def get(p):
    with urllib.request.urlopen(B + p, timeout=60) as r: return json.load(r)
out = os.path.join(sys.argv[1], "data"); os.makedirs(out, exist_ok=True)
state = get("/state/nfl"); league = get(f"/league/{LID}")
users = get(f"/league/{LID}/users"); rosters = get(f"/league/{LID}/rosters")
traded = get(f"/league/{LID}/traded_picks")
cur = state["week"] if state["season"] == league["season"] else 18
pstart = league["settings"].get("playoff_week_start", 15)
last_sched = pstart - 1
weeks = {}
last_fetch = max(last_sched, min(cur, pstart + 2))  # playoff weeks too, once they start
for w in range(1, last_fetch + 1):
    m = get(f"/league/{LID}/matchups/{w}")
    tx = get(f"/league/{LID}/transactions/{w}") if w <= cur else []
    weeks[w] = (m, tx)
ids = set()
for r in rosters:
    for k in ("players", "taxi", "reserve"): ids.update(r.get(k) or [])
for m, tx in weeks.values():
    for t in m: ids.update(t.get("players") or [])
    for t in tx:
        ids.update((t.get("adds") or {}).keys()); ids.update((t.get("drops") or {}).keys())
allp = get("/players/nfl")
def pl(i):
    p = allp[i]
    return {"n": p.get("full_name") or f'{p.get("first_name","")} {p.get("last_name","")}'.strip(),
            "p": p.get("position"), "t": p.get("team"), "a": p.get("age"), "x": p.get("years_exp")}
players = {i: pl(i) for i in ids if i in allp}
umap = {u["user_id"]: u for u in users}
def team_label(u, rid):
    return ((u.get("metadata") or {}).get("team_name") or "").strip() or u.get("display_name") or f"Team {rid}"
teams = []
for r in rosters:
    u = umap.get(r.get("owner_id"), {}); s = r.get("settings", {})
    teams.append({"roster_id": r["roster_id"], "user": u.get("display_name") or f'Team {r["roster_id"]}',
                  "team_name": (u.get("metadata") or {}).get("team_name") or "",
                  "avatar": ((u.get("metadata") or {}).get("avatar") if str((u.get("metadata") or {}).get("avatar") or "").startswith("https://sleepercdn.com/") else (f"https://sleepercdn.com/avatars/thumbs/{u['avatar']}" if u.get("avatar") else "")),
                  "wins": s.get("wins", 0), "losses": s.get("losses", 0), "ties": s.get("ties", 0),
                  "fpts": s.get("fpts", 0) + s.get("fpts_decimal", 0) / 100,
                  "ppts": s.get("ppts", 0) + s.get("ppts_decimal", 0) / 100,
                  "faab_used": s.get("waiver_budget_used", 0), "moves": s.get("total_moves", 0),
                  "players": r.get("players") or [], "taxi": r.get("taxi") or [], "reserve": r.get("reserve") or []})
# Future pick ownership: everyone starts with their own picks, then apply traded picks.
rounds = league["settings"].get("draft_rounds", 5); seasons = [str(int(league["season"]) + i) for i in (1, 2, 3)]
owner = {(s, rd, r["roster_id"]): r["roster_id"] for s in seasons for rd in range(1, rounds + 1) for r in rosters}
for t in traded:
    k = (t["season"], t["round"], t["roster_id"])
    if k in owner: owner[k] = t["owner_id"]
picks = [{"season": s, "round": rd, "orig": o, "owner": ow} for (s, rd, o), ow in sorted(owner.items())]
# League history: walk back through previous seasons for champions.
history = []; prev = league.get("previous_league_id")
while prev and prev != "0":
    try:
        pl_ = get(f"/league/{prev}"); pu = {u["user_id"]: u for u in get(f"/league/{prev}/users")}
        pr = {r["roster_id"]: r for r in get(f"/league/{prev}/rosters")}
        wb = get(f"/league/{prev}/winners_bracket") or []
        final = [g for g in wb if g.get("p") == 1]
        champ = runner = None
        if final and final[0].get("w"):
            champ = final[0]["w"]; runner = final[0].get("l")
        name = lambda rid: (team_label(pu.get(pr[rid].get("owner_id"), {}), rid) + f' (@{pu.get(pr[rid].get("owner_id"), {}).get("display_name","?")})') if rid in pr else None
        best = max(pr.values(), key=lambda r: (r["settings"].get("wins", 0), r["settings"].get("fpts", 0)))
        history.append({"season": pl_["season"], "name": pl_["name"], "champion": name(champ) if champ else None,
                        "runner_up": name(runner) if runner else None,
                        "best_record": f'{name(best["roster_id"])} {best["settings"].get("wins",0)}-{best["settings"].get("losses",0)}'})
        prev = pl_.get("previous_league_id")
    except Exception as e:
        print("history stop", e); break
now = datetime.datetime.now(datetime.timezone.utc)
league_doc = {"generated": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
           "league": {"id": LID, "name": league["name"], "season": league["season"], "total_rosters": league["total_rosters"],
                      "playoff_week_start": pstart, "playoff_teams": league["settings"].get("playoff_teams", 6),
                      "slots": [x for x in league.get("roster_positions", []) if x not in ("BN", "IR", "TAXI")],
                      "draft_rounds": rounds, "faab": league["settings"].get("waiver_budget", 100)},
           "nfl_week": cur, "weeks_available": [w for w in weeks if w <= cur], "last_sched": last_sched,
           "teams": teams, "players": players, "picks": picks, "pick_seasons": seasons, "history": history,
           "bracket": get(f"/league/{LID}/winners_bracket") or []}
# Keep the old timestamp when nothing else changed, so scheduled refreshes don't create empty commits.
try:
    old = json.load(open(f"{out}/league.json"))
    if {k: v for k, v in old.items() if k != "generated"} == {k: v for k, v in league_doc.items() if k != "generated"}:
        league_doc["generated"] = old.get("generated", league_doc["generated"])
except Exception:
    pass
json.dump(league_doc, open(f"{out}/league.json", "w"), separators=(",", ":"))
for w, (m, tx) in weeks.items():
    mm = [{k: t.get(k) for k in ("roster_id", "matchup_id", "points", "starters", "starters_points", "players_points")} for t in m]
    # Commissioner-adjusted scores (custom_points) are the official result when present.
    for x, t in zip(mm, m):
        if t.get("custom_points") is not None: x["points"] = round(t["custom_points"], 2); x["adjusted"] = True
    txx = [{k: t.get(k) for k in ("type", "status", "roster_ids", "adds", "drops", "draft_picks", "waiver_budget", "settings", "created", "status_updated")}
           for t in tx if t.get("status") == "complete"]
    json.dump({"week": w, "matchups": mm, "transactions": txx}, open(f"{out}/week-{w}.json", "w"), separators=(",", ":"))
# Published weekly issues (issues/week-N.json). Posted date = file's modification time unless the issue sets "posted".
issues = []
for f in glob.glob(os.path.join(HERE, "issues", "week-*.json")):
    if not re.search(r"week-\d+\.json$", f): continue
    d = json.load(open(f, encoding="utf-8"))
    d.setdefault("posted", datetime.datetime.fromtimestamp(os.path.getmtime(f), datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    issues.append(d)
issues.sort(key=lambda r: -r["week"])
json.dump(issues, open(f"{out}/issues.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("ok week", cur, "sched", last_sched, "players", len(players), "issues", [r["week"] for r in issues], "history", len(history))
