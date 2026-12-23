"""Download Eurostat's survey tables on generative AI use into archive/.
    python3 scripts/fetch.py        (standard library only)

Two requests to the Eurostat dissemination API, one per table:
  isoc_ai_iaiu     use in the last 3 months, and what for   (% of everyone aged 16 to 74)
  isoc_ai_iaiuxr   reasons for not using it                 (% of internet users who had not used it)
Only the groups build.py needs are requested. Rows for Kosovo are dropped before saving: Eurostat does not
allow commercial reuse of figures for countries outside the EU, EFTA and the official candidates.
Writes archive/<table>.csv and archive/sources.json (URL, bytes and sha256 as downloaded, date).
"""
import datetime, hashlib, json, pathlib, time, urllib.request

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
GROUPS = ("IND_TOTAL+Y16_24+Y25_34+Y35_44+Y45_54+Y55_64+Y65_74+Y75_89+F_Y16_74+M_Y16_74+I0_2+I3_4+I5_8+"
          "SAL_SELF_FAM+UNE+STUD+RETIR_OTHER+ISCO0_5+ISCO6_9+IND_DEG1+IND_DEG2+IND_DEG3")
USE = "I_IUAI+I_IUAIPR+I_IUAIWP+I_IUAIFE"
WHY = "I_IUAIX_NUNN+I_IUAIX_NUUNK+I_IUAIX_NUUSE+I_IUAIX_NUSEC+I_IUAIX_NUETH+I_IUAIX_NUOTH"
API = "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data"
FILES = {"isoc_ai_iaiu": f"{API}/isoc_ai_iaiu/A.{GROUPS}.{USE}.PC_IND.?format=SDMX-CSV",
         "isoc_ai_iaiuxr": f"{API}/isoc_ai_iaiuxr/A.{GROUPS}.{WHY}.PC_IND_IUAIX.?format=SDMX-CSV"}


def get(url):
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as r:
                body = r.read()
            if not body.startswith(b"DATAFLOW,") or body.count(b"\n") < 3000:
                raise ValueError(f"not the expected CSV: {body[:200]!r}")
            return body
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(10 * attempt)


files = []
for name, url in FILES.items():
    body = get(url)
    kept = [line for line in body.decode("utf-8").splitlines() if ",XK," not in line]
    (ARCHIVE / f"{name}.csv").write_text("\n".join(kept) + "\n", encoding="utf-8")
    files.append({"name": f"{name}.csv", "url": url, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(),
                  "note": "bytes and sha256 are of the download; the saved file leaves out Kosovo (XK)"})
    print(f"{name}: {len(body)} bytes")
meta = {"retrieved": datetime.date.today().isoformat(), "userAgent": UA, "files": files}
(ARCHIVE / "sources.json").write_text(json.dumps(meta, indent=2) + "\n")
