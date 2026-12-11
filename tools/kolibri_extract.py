"""Extrait d'une base de chaîne Kolibri (SQLite) l'arborescence, les métadonnées de licence et les fichiers.

Usage :
  python tools/kolibri_extract.py CHEMIN/content/databases/<channel_id>.sqlite3 --out data/kolibri \
      --storage CHEMIN/content/storage --allow "CC BY,CC BY-SA,Public Domain" [--copy]

Principe : on ne garde QUE les ressources dont la licence est autorisée (liste --allow) et on écrit un
rapport d'attributions (obligatoire pour toutes les licences CC). Les noms de tables/colonnes sont lus
dynamiquement : seuls les champs présents sont utilisés. Écrit d'après la documentation publique de Kolibri ;
à vérifier sur une vraie base (le schéma peut varier selon la version).
"""
import argparse
import json
import os
import shutil
import sqlite3

# Projet non commercial (gratuit, sans publicité ni vente) : on accepte aussi les variantes NC.
# ND (pas de modification) et Tous droits réservés restent exclues par défaut.
DEFAULT_ALLOW = ["CC BY", "CC BY-SA", "CC BY-NC", "CC BY-NC-SA", "Public Domain"]
COMMERCIAL_ALLOW = ["CC BY", "CC BY-SA", "Public Domain"]


def _rows(con, table):
    cur = con.execute(f"SELECT * FROM {table}")
    cols = [c[0] for c in cur.description]
    return [dict(zip(cols, r)) for r in cur.fetchall()]


def _table(con, suffix):
    names = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")]
    hit = [n for n in names if n.lower().endswith(suffix)]
    if not hit:
        raise RuntimeError(f"table *{suffix} introuvable ; tables : {names}")
    return sorted(hit, key=len)[0]


def storage_path(storage: str, file_id: str, ext: str) -> str:
    """Schéma de stockage Kolibri : storage/<1er car.>/<2e car.>/<id>.<ext>."""
    return os.path.join(storage, file_id[0], file_id[1], f"{file_id}.{ext}")


def extract(db: str, allow: list[str], storage: str | None = None, lang: str | None = None,
            levels: list[str] | None = None) -> dict:
    con = sqlite3.connect(db)
    try:
        channel = _rows(con, _table(con, "channelmetadata"))[0]
        nodes = _rows(con, _table(con, "contentnode"))
        files = _rows(con, _table(con, "content_file"))
        locals_ = {l["id"]: l for l in _rows(con, _table(con, "localfile"))}
    finally:
        con.close()
    by_node = {}
    for f in files:
        lf = locals_.get(f.get("local_file_id"))
        if lf:
            by_node.setdefault(f["contentnode_id"], []).append(
                {"preset": f.get("preset"), "file_id": lf["id"], "ext": lf.get("extension"), "size": lf.get("file_size")})
    titles = {n["id"]: (n.get("title"), n.get("parent_id")) for n in nodes}

    def path(nid):
        out, cur = [], titles.get(nid, (None, None))[1]
        while cur in titles:
            out.append(titles[cur][0]); cur = titles[cur][1]
        return list(reversed(out))
    out_nodes, refused = [], []
    for n in sorted(nodes, key=lambda x: (str(x.get("parent_id")), x.get("sort_order") or 0)):
        lic = n.get("license_name")
        if n.get("kind") == "topic":
            keep = lang is None              # les dossiers n'ont pas de licence propre
        else:
            keep = lic in allow and (lang is None or n.get("lang_id") == lang) and (not levels or (path(n["id"]) or [""])[-1] in levels)
        rec = {"id": n["id"], "parent_id": n.get("parent_id"), "kind": n.get("kind"), "title": n.get("title"),
               "description": n.get("description"), "language": n.get("lang_id"), "license": lic,
               "license_owner": n.get("license_owner") or n.get("copyright_holder"), "author": n.get("author"),
               "path": path(n["id"]), "files": by_node.get(n["id"], [])}
        if keep:
            out_nodes.append(rec)
        elif n.get("kind") != "topic" and lic not in allow:
            refused.append(rec)
    return {"channel": {"id": channel.get("id"), "name": channel.get("name"), "description": channel.get("description"),
                        "author": channel.get("author")},
            "allowed_licenses": allow, "nodes": out_nodes, "refused": [{"id": r["id"], "title": r["title"], "license": r["license"]} for r in refused]}


def attribution_report(result: dict) -> str:
    lines = [f"Chaîne : {result['channel']['name']} ({result['channel']['author']})", ""]
    for n in result["nodes"]:
        if n["kind"] != "topic":
            lines.append(f"- « {n['title']} » — {n.get('license_owner') or n.get('author') or 'auteur non indiqué'} — {n['license']}")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("db")
    ap.add_argument("--out", default="data/kolibri")
    ap.add_argument("--storage")
    ap.add_argument("--allow", default=",".join(DEFAULT_ALLOW))
    ap.add_argument("--lang", help="code de langue Kolibri, ex. fr")
    ap.add_argument("--levels", help="niveaux de lecture ASB, ex. \"Level 1,Level 2\"")
    ap.add_argument("--copy", action="store_true", help="copier aussi les fichiers autorisés")
    a = ap.parse_args()
    res = extract(a.db, [x.strip() for x in a.allow.split(",")], a.storage, a.lang,
                  [x.strip() for x in a.levels.split(",")] if a.levels else None)
    d = os.path.join(a.out, res["channel"]["id"] or "channel")
    os.makedirs(d, exist_ok=True)
    json.dump(res, open(os.path.join(d, "nodes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(d, "ATTRIBUTIONS.txt"), "w", encoding="utf-8").write(attribution_report(res))
    copied = 0
    if a.copy and a.storage:
        os.makedirs(os.path.join(d, "files"), exist_ok=True)
        for n in res["nodes"]:
            for f in n["files"]:
                src = storage_path(a.storage, f["file_id"], f["ext"])
                if os.path.exists(src):
                    shutil.copy2(src, os.path.join(d, "files", os.path.basename(src))); copied += 1
    print(f"{len(res['nodes'])} éléments gardés, {len(res['refused'])} refusés (licence), {copied} fichiers copiés")


if __name__ == "__main__":
    main()
