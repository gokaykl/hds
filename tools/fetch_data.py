#!/usr/bin/env python3
"""HadeethEnc (hadeethenc.com) Türkçe hadislerini indirip uygulamanın içine koyar.

Derleme sırasında GitHub Actions'ta çalışır. Çıktı:
  app/src/main/assets/data/cats.json    kategori ağacı
  app/src/main/assets/data/index.json   hadis listesi (id, başlık, kategoriler, derece)
  app/src/main/assets/data/search.json  arama metni (id -> sadeleştirilmiş metin)
  app/src/main/assets/data/h/<id>.json  her hadisin tamamı

Daha önce indirilen hadisler CACHE klasöründen tekrar kullanılır.
Ağ hatasında ne indirilebildiyse onunla devam eder; hiç veri yoksa uygulama
internetten çalışır.
"""
import json
import os
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

API = "https://hadeethenc.com/api/v1/"
LANG = "tr"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("HADIS_OUT", os.path.join(ROOT, "app", "src", "main", "assets", "data"))
CACHE = os.environ.get("HADIS_CACHE", os.path.join(ROOT, "data-cache"))
UA = "Mozilla/5.0 (Linux; Android 14) HadisAnsiklopedisi/1.0 (+https://github.com/gokaykl/hadis)"


def get(path, **params):
    url = API + path + "?" + urllib.parse.urlencode(params)
    last = None
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"{url}: {last}")


TR_FOLD = str.maketrans({"ı": "i", "İ": "i", "I": "i", "ş": "s", "Ş": "s", "ğ": "g", "Ğ": "g",
                         "ü": "u", "Ü": "u", "ö": "o", "Ö": "o", "ç": "c", "Ç": "c",
                         "â": "a", "Â": "a", "î": "i", "Î": "i", "û": "u", "Û": "u"})
AR_MARKS = re.compile("[ؐ-ًؚ-ٰٟۖ-ۭـ]")
AR_FOLD = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ة": "ه", "ى": "ي", "ؤ": "و", "ئ": "ي"})


def fold(text):
    """Uygulamadaki fold() ile aynı olmalı."""
    if not text:
        return ""
    t = text.translate(TR_FOLD).lower()
    t = re.sub("[̀-ͯ]", "", unicodedata.normalize("NFKD", t))
    t = AR_MARKS.sub("", t).translate(AR_FOLD)
    t = re.sub(r"[^0-9a-z؀-ۿ]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def main():
    os.makedirs(os.path.join(OUT, "h"), exist_ok=True)
    os.makedirs(os.path.join(CACHE, "h"), exist_ok=True)

    try:
        cats = get("categories/list/", language=LANG)
    except Exception as e:  # noqa: BLE001
        print("Kategoriler alınamadı:", e)
        cached = os.path.join(CACHE, "cats.json")
        if not os.path.exists(cached):
            print("Önbellek de yok; uygulama çevrimiçi çalışacak.")
            return 0
        cats = json.load(open(cached, encoding="utf-8"))
    cats = [{"id": int(c["id"]), "t": c["title"], "n": int(c.get("hadeeths_count") or 0),
             "p": int(c["parent_id"]) if c.get("parent_id") else 0} for c in cats]
    json.dump(cats, open(os.path.join(CACHE, "cats.json"), "w", encoding="utf-8"), ensure_ascii=False)

    roots = [c["id"] for c in cats if c["p"] == 0]
    ids = {}
    for root in roots:
        page, last = 1, 1
        while page <= last:
            try:
                res = get("hadeeths/list/", language=LANG, category_id=root, page=page, per_page=100)
            except Exception as e:  # noqa: BLE001
                print("Liste alınamadı:", root, page, e)
                break
            for h in res.get("data", []):
                ids[int(h["id"])] = h.get("title", "")
            last = int(res.get("meta", {}).get("last_page") or 1)
            page += 1
        print(f"kategori {root}: toplam {len(ids)} hadis")

    if not ids:  # liste alınamadıysa önbellekteki hadislerle devam et
        for f in os.listdir(os.path.join(CACHE, "h")):
            if f.endswith(".json"):
                ids[int(f[:-5])] = ""

    def one(hid):
        cpath = os.path.join(CACHE, "h", f"{hid}.json")
        if os.path.exists(cpath):
            try:
                return json.load(open(cpath, encoding="utf-8"))
            except Exception:  # noqa: BLE001
                pass
        try:
            d = get("hadeeths/one/", language=LANG, id=hid)
        except Exception as e:  # noqa: BLE001
            print("Hadis alınamadı:", hid, e)
            return None
        if not isinstance(d, dict) or not d.get("id"):
            return None
        d.pop("translations", None)
        json.dump(d, open(cpath, "w", encoding="utf-8"), ensure_ascii=False)
        return d

    with ThreadPoolExecutor(max_workers=8) as ex:
        details = list(ex.map(one, sorted(ids)))

    index, search = [], {}
    for d in details:
        if not d:
            continue
        hid = int(d["id"])
        d["id"] = hid
        d["categories"] = [int(c) for c in d.get("categories") or []]
        json.dump(d, open(os.path.join(OUT, "h", f"{hid}.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, separators=(",", ":"))
        index.append({"i": hid, "t": d.get("title") or ids.get(hid, ""), "c": d["categories"],
                      "g": d.get("grade") or ""})
        parts = [d.get("title"), d.get("hadeeth"), d.get("attribution"), d.get("explanation"),
                 " ".join(d.get("hints") or []), d.get("hadeeth_ar")]
        search[hid] = fold(" ".join(p for p in parts if p))

    if not index:
        print("Hiç hadis yok; uygulama çevrimiçi çalışacak.")
        return 0

    dump = lambda name, obj: json.dump(obj, open(os.path.join(OUT, name), "w", encoding="utf-8"),
                                       ensure_ascii=False, separators=(",", ":"))
    dump("cats.json", cats)
    dump("index.json", {"v": time.strftime("%Y-%m-%d"), "h": index})
    dump("search.json", search)
    print(f"Tamam: {len(index)} hadis, {len(cats)} kategori")
    return 0


if __name__ == "__main__":
    sys.exit(main())
