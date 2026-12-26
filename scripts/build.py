#!/usr/bin/env python3
"""US crude oil imports by country of origin, every month since 1973, from the US Energy Information Administration.

pip install xlrd==2.0.1
python3 scripts/build.py            fetch, save in archive/, build data/
python3 scripts/build.py --offline  rebuild from archive/
Then python3 scripts/guard.py ... (see .github/workflows/update.yml) compares with the published version.
"""
import csv, datetime, gzip, re, sys, time, urllib.request
from pathlib import Path
import xlrd
ROOT = Path(__file__).resolve().parent.parent
live = "--offline" not in sys.argv
def workbook(url):
    raw_file = ROOT / "archive" / (url.rsplit("/", 1)[1].lower() + ".gz")
    if live:
        req = urllib.request.Request(url, headers={"User-Agent": "DataHub (+https://datahub.io)"})
        for i in range(5):
            try: raw = urllib.request.urlopen(req, timeout=180).read(); break
            except OSError:
                if i == 4: raise
                time.sleep(15 * (i + 1))
        raw_file.write_bytes(gzip.compress(raw, 9, mtime=0))
    book = xlrd.open_workbook(file_contents=gzip.decompress(raw_file.read_bytes())); s = book.sheet_by_name("Data 1")
    days = [xlrd.xldate_as_datetime(s.cell_value(r, 0), book.datemode).date().isoformat() for r in range(3, s.nrows)]
    out = {}
    for c in range(1, s.ncols):
        h = re.sub(r"\s+", " ", str(s.cell_value(2, c))).strip(); assert h not in out, ("heading twice", h)
        out[h] = {d: s.cell_value(r + 3, c) for r, d in enumerate(days) if s.cell_type(r + 3, c) == xlrd.XL_CELL_NUMBER}
    return days, out
def write(name, rows):
    with open(ROOT / "data" / f"{name}.csv", "w", newline="") as h:
        w = csv.DictWriter(h, list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)

URL = "https://www.eia.gov/dnav/pet/xls/PET_MOVE_IMPCUS_A2_NUS_EPC0_IM0_MBBLPD_M.xls"
START = "1973-01-01"
CODES = """Albania ALB;Algeria DZA;Angola AGO;Argentina ARG;Australia AUS;Azerbaijan AZE;Bahama Islands BHS;Bahrain BHR;Bangladesh BGD;Barbados BRB;Belarus BLR;Belgium BEL;Belize BLZ;Benin BEN;Bolivia BOL;Brazil BRA;Brunei BRN;Bulgaria BGR;Cameroon CMR;Canada CAN;Chad TCD;Chile CHL;China CHN;Colombia COL;Congo (Brazzaville) COG;Congo (Kinshasa) COD;Croatia HRV;Cuba CUB;Denmark DNK;Ecuador ECU;Egypt EGY;Equatorial Guinea GNQ;Estonia EST;Finland FIN;France FRA;Gabon GAB;Georgia GEO;Germany DEU;Ghana GHA;Greece GRC;Guatemala GTM;Guinea GIN;Guyana GUY;India IND;Indonesia IDN;Iran IRN;Iraq IRQ;Israel ISR;Italy ITA;Ivory Coast (Cote d'Ivore) CIV;Japan JPN;Kazakhstan KAZ;Kuwait KWT;Kyrgyzstan KGZ;Libya LBY;Lithuania LTU;Malaysia MYS;Mauritania MRT;Mexico MEX;Namibia NAM;Netherlands NLD;Netherlands Antilles ANT;New Zealand NZL;Niger NER;Nigeria NGA;Norway NOR;Oman OMN;Panama PAN;Papua New Guinea PNG;Peru PER;Philippines PHL;Portugal PRT;Puerto Rico PRI;Qatar QAT;Romania ROU;Russia RUS;Saudi Arabia SAU;Senegal SEN;Singapore SGP;South Africa ZAF;South Korea KOR;South Sudan SSD;Spain ESP;Suriname SUR;Sweden SWE;Syria SYR;Thailand THA;Trinidad and Tobago TTO;Tunisia TUN;Turkiye TUR;Turkmenistan TKM;Ukraine UKR;United Arab Emirates ARE;United Kingdom GBR;Uzbekistan UZB;Venezuela VEN;Vietnam VNM;Virgin Islands VIR;Yemen YEM"""
ISO = dict(x.rsplit(" ", 1) for x in CODES.split(";"))
PLAIN = {"Bahama Islands": "Bahamas", "Ivory Coast (Cote d'Ivore)": "Ivory Coast", "Turkiye": "Türkiye", "Virgin Islands": "US Virgin Islands"}
GROUPS = {"Persian Gulf Countries": "persian_gulf", "OPEC Countries": "opec", "Non-OPEC Countries": None}
GULF = ["Bahrain", "Iran", "Iraq", "Kuwait", "Qatar", "Saudi Arabia", "United Arab Emirates"]
days, cols = workbook(URL)
month = lambda d: d[:7] + "-01"
total = {month(d): v for d, v in cols["U.S. Imports of Crude Oil (Thousand Barrels per Day)"].items()}
countries, groups = {}, {}
for h, t in cols.items():
    if h == "U.S. Imports of Crude Oil (Thousand Barrels per Day)": continue
    m = re.fullmatch(r"U\.S\. Imports from (.+) of Crude Oil \(Thousand Barrels per Day\)", h); assert m, ("heading or unit changed", h)
    t = {month(d): v for d, v in t.items()}
    if m[1] in GROUPS: groups[m[1]] = t
    else: assert m[1] in ISO, ("new country name: add its code", m[1]); countries[m[1]] = t
assert set(groups) == set(GROUPS) and len(countries) >= 79, (set(groups), len(countries))
months = [month(d) for d in days if month(d) >= START]; num = lambda m: int(m[:4]) * 12 + int(m[5:7])
assert len(months) >= 645 and all(num(b) - num(a) == 1 for a, b in zip(months, months[1:])), "short file or a month missing"
if live: assert (datetime.date.today() - datetime.date.fromisoformat(months[-1])).days <= 150, ("source has stopped", months[-1])
rows, out, gap = [], [], {}
for m in months:
    assert 1500 < total[m] < 12000, ("implausible", m, total.get(m))
    here = {c: t[m] for c, t in countries.items() if t.get(m, 0) > 0}; gap[m] = total[m] - sum(here.values())
    # before 1995 the EIA names no country for up to 16% of a month's imports
    assert -.01 * total[m] - 3 <= gap[m] <= (.01 if m >= "1995-01-01" else .17) * total[m] + 3, ("countries do not add up to the total", m, gap[m])
    if m >= "1993-01-01": assert abs(total[m] - groups["OPEC Countries"].get(m, 0) - groups["Non-OPEC Countries"][m]) <= 3, ("OPEC and the rest do not add up", m)
    if m >= "1993-01-01":   # the Gulf total starts here; a blank is a true zero only if its members have none
        assert abs(groups["Persian Gulf Countries"].get(m, 0) - sum(countries[c].get(m, 0) for c in GULF)) <= 5, ("Gulf total does not match its countries", m)
    assert groups["OPEC Countries"].get(m, 0) > 0, ("no OPEC total", m)
    g = lambda t: f"{t.get(m, 0):.0f}"
    rows.append({"month": m, "total": g(total), "canada": g(countries["Canada"]), "mexico": g(countries["Mexico"]), "saudi_arabia": g(countries["Saudi Arabia"]), "venezuela": g(countries["Venezuela"]), "opec": g(groups["OPEC Countries"]), "persian_gulf": g(groups["Persian Gulf Countries"]) if m >= "1993-01-01" else ""})
    out += [{"month": m, "country": PLAIN.get(c, c), "iso3": ISO[c], "thousand_barrels_a_day": f"{v:.0f}"} for c, v in sorted(here.items())]
f = ROOT / "data" / "by-country.csv"
if f.exists():   # countries mixed up: many published figures gone or very different
    key = lambda r: (r["month"], r["country"]); new = {key(r): int(r["thousand_barrels_a_day"]) for r in out}; old = {key(r): int(r["thousand_barrels_a_day"]) for r in csv.DictReader(open(f))}
    odd = [k for k, v in old.items() if abs(new.get(k, 0) - v) > max(25, .25 * v)]; assert len(odd) <= 25, ("country history rewritten", len(odd), odd[:4])
write("monthly", rows); write("by-country", out)
big = sorted(gap, key=lambda m: -abs(gap[m]))[:3]; print(len(rows), "months to", months[-1], "|", len(out), "country rows | largest gap", [(m, gap[m]) for m in big], "since 1996", max(abs(v) for m, v in gap.items() if m >= "1996-01-01"), "|", rows[-1])
