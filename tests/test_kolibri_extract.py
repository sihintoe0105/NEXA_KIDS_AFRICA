import os, sqlite3, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from tools import kolibri_extract as k


def make_db(path):
    c = sqlite3.connect(path)
    c.executescript("""
    CREATE TABLE content_channelmetadata(id TEXT, name TEXT, description TEXT, author TEXT);
    CREATE TABLE content_contentnode(id TEXT, parent_id TEXT, title TEXT, description TEXT, kind TEXT, license_name TEXT,
        license_owner TEXT, lang_id TEXT, sort_order INTEGER, author TEXT);
    CREATE TABLE content_file(id TEXT, local_file_id TEXT, contentnode_id TEXT, preset TEXT);
    CREATE TABLE content_localfile(id TEXT, extension TEXT, file_size INTEGER);
    INSERT INTO content_channelmetadata VALUES('ch1','Test','d','Auteur');
    INSERT INTO content_contentnode VALUES('t','NULL','Maths','', 'topic', NULL, NULL,'fr',1,NULL);
    INSERT INTO content_contentnode VALUES('v1','t','Vidéo libre','', 'video','CC BY','Ong A','fr',1,'X');
    INSERT INTO content_contentnode VALUES('v2','t','Vidéo NC','', 'video','CC BY-NC-SA','Ong B','fr',2,'Y');
    INSERT INTO content_contentnode VALUES('v3','t','Tous droits','', 'video','All Rights Reserved','Z','fr',3,'Z');
    INSERT INTO content_file VALUES('f1','abcd1234','v1','high_res_video');
    INSERT INTO content_localfile VALUES('abcd1234','mp4',1000);
    """)
    c.commit(); c.close()


def test_license_filter_and_attributions(tmp_path):
    db = tmp_path / "ch1.sqlite3"; make_db(db)
    r = k.extract(str(db), k.DEFAULT_ALLOW)
    kept = {n["id"] for n in r["nodes"]}
    assert kept == {"t", "v1", "v2"}            # NC-SA accepté en projet non commercial
    assert {x["id"] for x in r["refused"]} == {"v3"}
    assert {n["id"] for n in k.extract(str(db), k.COMMERCIAL_ALLOW)["nodes"]} == {"t", "v1"}
    assert r["nodes"][1]["files"][0]["file_id"] == "abcd1234"
    rep = k.attribution_report(r)
    assert "Ong A" in rep and "Ong B" in rep and "CC BY-NC-SA" in rep and "Z" not in rep.split("Ong B")[1]


def test_storage_path():
    assert k.storage_path("/s", "abcd1234", "mp4") == os.path.join("/s", "a", "b", "abcd1234.mp4")


def test_language_filter_and_path(tmp_path):
    db = tmp_path / "ch1.sqlite3"; make_db(db)
    r = k.extract(str(db), k.DEFAULT_ALLOW, lang="fr")
    assert {n["id"] for n in r["nodes"]} == {"v1", "v2"}
    assert r["nodes"][0]["path"] == ["Maths"]
    assert k.extract(str(db), k.DEFAULT_ALLOW, lang="en")["nodes"] == []
