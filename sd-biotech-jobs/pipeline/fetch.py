#!/usr/bin/env python3
"""Pull live San Diego life science jobs, funding filings and trial counts.

Sources (all public, no keys):
  - Employers' own careers systems: Workday, Greenhouse, Lever, Ashby, UKG, Paylocity,
    SmartRecruiters, Workable, Oracle Recruiting, iCIMS, SuccessFactors, ADP and BambooHR
  - SEC EDGAR full-text search for Form D filings (new private funding)
  - ClinicalTrials.gov (recruiting trials by lead sponsor)

Writes data/jobs.json, data/funding.json, data/companies.json, data/meta.json.
Also keeps data/seen.json (when each posting was first and last seen) and
data/history.json (one line of totals per day), so the page can mark new roles.

Optional: set SEC_CONTACT to a contact email to also read each filing's amount.
The SEC's document server refuses automated requests that do not name a contact.
"""
import concurrent.futures as cf
import datetime as dt
import hashlib
import html
import json
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CFG = json.loads((Path(__file__).parent / "sources.json").read_text())
UA = "sd-jobs-aggregator/0.1"
SEC_CONTACT = os.environ.get("SEC_CONTACT", "").strip()
_ca = os.environ.get("SSL_CERT_FILE") or ("/root/.ccr/ca-bundle.crt" if os.path.exists("/root/.ccr/ca-bundle.crt") else None)
CTX = ssl.create_default_context(cafile=_ca)
TODAY = dt.datetime.now(ZoneInfo("America/Los_Angeles")).date()  # the site's day is San Diego's day


def get(url, ua=UA, tries=6):
    err = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "application/json, text/xml, */*"})
            with urllib.request.urlopen(req, timeout=45, context=CTX) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            err = e
            if e.code in (403, 404):
                break
            if e.code == 429:  # asked to slow down: wait longer each time
                time.sleep(6 * (i + 1))
                continue
        except Exception as e:  # network hiccup: retry
            err = e
        if i >= 2:
            break
        time.sleep(1.5 * (i + 1))
    print(f"  ! {url} -> {err}", file=sys.stderr)
    return None


# ---------- classification ----------

FUNCTIONS = [
    ("Research", r"(?<!clinical )research (technician|assistant|associate|scientist)|postdoc|staff scientist|animal (care|health)|vivarium"),
    ("Corporate", r"accounts? (receivable|payable)|grants?\b|accountant|accounting|\bfinance|financial|fp&a|payroll|receptionist|executive assistant|human resources|\bhr\b|hrbp|recruit|talent acquisition|counsel|paralegal|legal|investor relations|treasury|\btax\b|transfer pricing|business systems|\bit\b|information security|cyber"),
    ("Regulatory", r"regulatory"),
    ("Quality", r"\bquality\b|\bqa\b|\bqc\b|gmp|validation|compliance|post market surveillance|complaint"),
    ("Medical affairs", r"medical affairs|medical science liaison|\bmsl\b|medical director|medical information|heor|real-world evidence|medical communications|medical writer"),
    ("Clinical", r"clinical|clin ops|trial|biostat|statistic|pharmacovigilance|\bpv\b|drug safety|\bsafety\b|medical monitor|data management|statistical programm|translational medicine"),
    ("Manufacturing & supply", r"manufactur|\bcmc\b|process develop|supply ?chain|sourcing|production|formulation|drug product|analytical develop|facilit|maintenance|logistics|material|warehouse|procurement|technical operations|planner|planning|global trade|product support|repair|operator|assembler|technician|inventory|shipping|receiving"),
    ("Commercial", r"sales|marketing|commercial|account (manager|director|executive)|national account|business development|business manager|market access|territory|customer|field|genomic specialist|product manage|brand|reimbursement|payer|payor|patient (access|support)|family support|service solutions|lead development|market development|technical support|solutions design|patient advocacy"),
    ("Engineering & data", r"software|data scien|data analy|machine learning|\bml\b|\bai\b|bioinformat|computational|engineer|devops|informatics|platform|developer|lab-in-the-loop|ehr|automation|architect|hardware|user experience|\bux\b|designer|generative design|sentiment intelligence|analytics|insights"),
    ("Research", r"scientist|scientific|research|biology|chemist|discovery|pharmacolog|toxicolog|\bdmpk\b|assay|immunolog|genomic|laboratory|lab |in vivo|in vitro|protein|antibod|sequencing|r&d|ligand|small molecule|fellow|innovation|genetic"),
    ("Corporate", r"people|administrat|communications|contracts|program manage|project manage|alliance|portfolio|strategy|operations|g&a|technology"),
]
LEVELS = [
    ("Executive", r"\bchief\b|\bc[efmso]o\b|\bciso\b|\bsvp\b|\bevp\b|\bavp\b|vice president|\bvp\b|\bhead\b|general counsel"),
    ("Director", r"director"),
    ("Manager", r"manager|\blead\b|leader|supervisor"),
    ("Senior", r"\bsenior\b|\bsr\.?\b|staff|principal|\biii\b|\biv\b|\b[34]\b"),
    ("Early career", r"intern|co-op|associate i\b|assistant|technician|coordinator|operator|handler|\bi\b|\b[12]\b|entry"),
]


def classify(title, dept=""):
    t = f"{title} {dept}".lower()
    # Title decides first; department breaks ties when the title is generic.
    fn = next((name for name, pat in FUNCTIONS if re.search(pat, title.lower())), None)
    fn = fn or next((name for name, pat in FUNCTIONS if re.search(pat, t)), "Other")
    lvl = next((name for name, pat in LEVELS if re.search(pat, title.lower())), "Mid-level")
    return fn, lvl


NUM = r"(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d{2,3}(?:\.\d+)?\s?[kK]|\d{2,3}(?:\.\d{1,2})?)"
# The second figure sometimes has no dollar sign ("$275,065 - 303,232").
RANGE = re.compile(r"\$\s?" + NUM + r"\s*(?:USD\s*)?(?:-|–|—|‑|−|to|and)\s*(?:USD\s*)?\$?\s?" + NUM, re.I)
PAY_WORDS = re.compile(r"hour|/\s?hr|pay range|pay scale|salary|wage|base pay|compensation|rate", re.I)


def _num(s):
    s = s.replace(",", "").strip()
    if s[-1] in "kK":
        return float(s[:-1]) * 1000
    return float(s)


def pay_from_text(text):
    """First plausible pay range in a posting. Returns (min, max, 'year'|'hour') or None."""
    if not text:
        return None
    for m in RANGE.finditer(text):
        lo, hi = _num(m.group(1)), _num(m.group(2))
        if hi < lo:
            continue
        tail = text[m.end(): m.end() + 40].lower()
        if lo >= 30000 and hi <= 900000:
            return int(lo), int(hi), "year"
        # A range this small can only be an hourly rate, as long as the words around it are about pay.
        if 15 <= lo <= 200 and hi <= 300 and PAY_WORDS.search(text[max(0, m.start() - 120): m.start()] + tail):
            return round(lo, 2), round(hi, 2), "hour"
    return None


def strip_html(s):
    s = html.unescape(s or "")
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def is_local(loc):
    l = (loc or "").lower()
    return any(k in l for k in CFG["area_terms"])


def is_remote(loc):
    return "remote" in (loc or "").lower()


GENERIC_REMOTE = re.compile(r"^(remote|us remote|remote[ ,\-–]+(us|usa|united states)|(us|usa|united states|california)[ ,\-–]+remote)$")


def is_open_remote(loc):
    """Remote with no other place attached, or remote within California."""
    return bool(GENERIC_REMOTE.match((loc or "").lower().strip()))


def iso(d):
    if not d:
        return None
    if isinstance(d, (int, float)):
        return dt.datetime.fromtimestamp(d / 1000, dt.timezone.utc).date().isoformat()
    return str(d)[:10]


# ---------- job boards ----------

def greenhouse(b):
    raw = get(f"https://boards-api.greenhouse.io/v1/boards/{b['token']}/jobs?content=true")
    if not raw:
        return None
    out = []
    for j in json.loads(raw).get("jobs", []):
        text = strip_html(j.get("content"))
        out.append(dict(
            title=j.get("title", "").strip(),
            location=(j.get("location") or {}).get("name", "").strip(),
            dept=", ".join(d.get("name", "") for d in j.get("departments") or []),
            url=j.get("absolute_url"),
            posted=iso(j.get("first_published") or j.get("updated_at")),
            pay=pay_from_text(text),
        ))
    return out


def lever(b):
    raw = get(f"https://{b.get('api', 'api.lever.co')}/v0/postings/{b['token']}?mode=json")
    if not raw:
        return None
    out = []
    for j in json.loads(raw):
        c = j.get("categories") or {}
        pay = None
        sr = j.get("salaryRange") or {}
        if sr.get("min") and sr.get("max"):
            unit = "hour" if "hour" in (sr.get("interval") or "") else "year"
            pay = (sr["min"], sr["max"], unit)
        text = " ".join(filter(None, [j.get("descriptionPlain"), j.get("additionalPlain"), j.get("salaryDescriptionPlain")]
                               + [strip_html(l.get("content")) for l in j.get("lists") or []]))
        out.append(dict(
            title=j.get("text", "").strip(),
            location=(c.get("location") or "").strip(),
            dept=c.get("department") or c.get("team") or "",
            url=j.get("hostedUrl"),
            posted=iso(j.get("createdAt")),
            pay=pay or pay_from_text(text),
        ))
    return out


def ashby(b):
    raw = get(f"https://api.ashbyhq.com/posting-api/job-board/{b['token']}?includeCompensation=true")
    if not raw:
        return None
    out = []
    for j in json.loads(raw).get("jobs", []):
        comp = j.get("compensation") or {}
        summary = comp.get("scrapeableCompensationSalarySummary") or comp.get("compensationTierSummary") or ""
        out.append(dict(
            title=j.get("title", "").strip(),
            location=(j.get("location") or "").strip() + (" (remote possible)" if j.get("isRemote") and is_local(j.get("location")) else ""),
            dept=j.get("department") or j.get("team") or "",
            url=j.get("jobUrl"),
            posted=iso(j.get("publishedAt")),
            pay=pay_from_text(summary) or pay_from_text(j.get("descriptionPlain")),
        ))
    return out


def post_json(url, body, tries=7):
    err = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                         headers={"User-Agent": UA, "Content-Type": "application/json", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=45, context=CTX) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            err = e
            if e.code in (400, 403, 404, 422):
                break
            if e.code == 429:  # asked to slow down: wait longer each time
                time.sleep(6 * (i + 1))
                continue
        except Exception as e:
            err = e
        if i >= 2:
            break
        time.sleep(1.5 * (i + 1))
    print(f"  ! {url} -> {err}", file=sys.stderr)
    return None


def workday(b):
    """Workday careers sites. The list gives title and place; each role's own record gives pay and date."""
    base = f"https://{b['host']}.myworkdayjobs.com/wday/cxs/{b['token']}/{b['site']}"
    extra = [t.lower() for t in b.get("local_terms", [])]

    def here(loc):
        l = (loc or "").lower()
        return is_local(l) or any(t in l for t in extra)

    # Employers based here: read every listing. Others: search by city, then check the place.
    terms = [""] if b["hq_local"] else ["San Diego", "La Jolla", "Carlsbad", "Oceanside", "Vista, CA", "Poway"]
    cands, total, ok = {}, 0, False
    for term in terms:
        offset = 0
        while True:
            d = post_json(base + "/jobs", {"appliedFacets": {}, "limit": 20, "offset": offset, "searchText": term})
            if not d:
                if offset:
                    print(f"  ! {b['company']}: list stopped early at {offset}; some roles are missing", file=sys.stderr)
                break
            ok = True
            posts = d.get("jobPostings") or []
            if offset == 0:
                total += d.get("total") or 0
            for p in posts:
                loc = p.get("locationsText") or ""
                if p.get("externalPath") and (here(loc) or re.search(r"\d+ Locations", loc) or (b["hq_local"] and "remote" in loc.lower())):
                    cands[p["externalPath"]] = p
            offset += len(posts)
            if len(posts) < 20 or offset >= 2000:
                break
            time.sleep(0.3)
    if not ok:
        return None

    def detail(path):
        time.sleep(0.25)
        raw = get(base + path)
        if not raw:
            # Could not read the role's own record: keep the role with what the list says.
            p = cands[path]
            missed.append(path)
            return dict(title=(p.get("title") or "").strip(), location=p.get("locationsText") or "", dept="",
                        url=f"https://{b['host']}.myworkdayjobs.com/{b['site']}{path}", posted=None, pay=None)
        i = json.loads(raw).get("jobPostingInfo") or {}
        locs = [i.get("location") or ""] + [l for l in i.get("additionalLocations") or [] if l]
        local = [l for l in locs if here(l)]
        if local:
            # Lead with the local site; office names without a city get the region added.
            first = local[0] if is_local(local[0]) else f"{local[0]} (San Diego)"
            rest = [l for l in locs if l != local[0]]
            loc = first + (f" + {len(rest)} more" if len(rest) > 2 else "".join("; " + l for l in rest))
        else:
            loc = locs[0]
        return dict(title=(i.get("title") or "").strip(), location=loc, dept="", url=i.get("externalUrl"),
                    posted=iso(i.get("startDate")), pay=pay_from_text(strip_html(i.get("jobDescription"))))

    missed = []
    with cf.ThreadPoolExecutor(2) as ex:
        rows = [r for r in ex.map(detail, list(cands)) if r and r["title"]]
    if missed:
        print(f"  ! {b['company']}: {len(missed)} roles kept without pay or date (record unreadable)", file=sys.stderr)
    b["_listed"] = total
    return rows


def text_of(url):
    raw = get(url)
    return raw.decode("utf-8", "replace") if raw else ""


def fill_pay(rows, read):
    """Each role's own page carries the pay range; read them a few at a time."""
    def one(r):
        time.sleep(0.2)
        try:
            r["pay"] = r.get("pay") or read(r)
        except Exception as e:  # one unreadable page must not lose the employer
            print(f"  ! pay not read for {r['url']}: {e}", file=sys.stderr)
        return r
    with cf.ThreadPoolExecutor(3) as ex:
        return list(ex.map(one, rows))


def ukg(b):
    """UKG (UltiPro) job boards. An employer can run more than one board."""
    out, ok = [], False
    for board in b["boards"]:
        base = f"https://{b['host']}/{b['token']}/JobBoard/{board}"
        skip = 0
        while True:
            body = {"opportunitySearch": {"Top": 50, "Skip": skip, "QueryString": "", "Filters": [],
                                          "OrderBy": [{"Value": "postedDateDesc", "PropertyName": "PostedDate", "Ascending": False}]},
                    "matchCriteria": {"PreferredJobs": [], "Educations": [], "LicenseAndCertifications": [], "Skills": [],
                                      "hasNoLicenses": False, "SkippedSkills": []}}
            d = post_json(base + "/JobBoardView/LoadSearchResults", body)
            if not d:
                break
            ok = True
            ops = d.get("opportunities") or []
            for o in ops:
                places = []
                for l in o.get("Locations") or []:
                    a = l.get("Address") or {}
                    city, st = a.get("City"), (a.get("State") or {}).get("Code")
                    if city:
                        places.append(f"{city}, {st}" if st else city)
                loc = "; ".join(dict.fromkeys(places)) or "Remote"
                out.append(dict(title=(o.get("Title") or "").strip().title() if (o.get("Title") or "").isupper() else (o.get("Title") or "").strip(),
                                location=loc, dept=o.get("JobCategoryName") or "",
                                url=f"{base}/OpportunityDetail?opportunityId={o['Id']}", posted=iso(o.get("PostedDate")), pay=None))
            skip += len(ops)
            if len(ops) < 50 or skip >= (d.get("totalCount") or 0):
                break
    if not ok:
        return None
    b["_listed"] = len(out)
    out = [r for r in out if is_local(r["location"]) or (b["hq_local"] and is_open_remote(r["location"]))]

    def read(r):
        m = re.search(r"CandidateOpportunityDetail\((\{.*?\})\);", text_of(r["url"]), re.S)
        det = json.loads(m.group(1)) if m else {}
        lo, hi = det.get("CompensationAnnualMinimum"), det.get("CompensationAnnualMaximum")
        if lo and hi:
            return int(lo), int(hi), "year"
        return pay_from_text(strip_html(det.get("Description")))
    return fill_pay(out, read)


def paylocity(b):
    page = text_of(f"https://recruiting.paylocity.com/recruiting/jobs/All/{b['token']}/{b['slug']}")
    m = re.search(r"window\.pageData\s*=\s*(\{.*?\});\s*</script>", page, re.S)
    if not m:
        return None
    out = []
    for j in json.loads(m.group(1)).get("Jobs") or []:
        a = j.get("JobLocation") or {}
        loc = ", ".join(x for x in (a.get("City"), a.get("State")) if x) or (j.get("LocationName") or "")
        if j.get("IsRemote"):
            loc = f"{loc} (remote possible)" if loc else "Remote"
        out.append(dict(title=(j.get("JobTitle") or "").strip(), location=loc, dept=j.get("HiringDepartment") or "",
                        url=f"https://recruiting.paylocity.com/Recruiting/Jobs/Details/{j['JobId']}",
                        posted=iso(j.get("PublishedDate")), pay=None))
    b["_listed"] = len(out)
    out = [r for r in out if is_local(r["location"]) or (b["hq_local"] and is_open_remote(r["location"]))]
    return fill_pay(out, lambda r: pay_from_text(strip_html(text_of(r["url"]))))


def smartrecruiters(b):
    """SmartRecruiters. Large employers are searched city by city."""
    base = f"https://api.smartrecruiters.com/v1/companies/{b['token']}/postings"
    found, ok = {}, False
    for city in CFG["funding_cities"]:
        offset = 0
        while True:
            raw = get(f"{base}?limit=100&offset={offset}&country=us&city={urllib.parse.quote(city)}")
            if not raw:
                break
            ok = True
            d = json.loads(raw)
            for j in d.get("content") or []:
                found[j["id"]] = j
            offset += 100
            if offset >= (d.get("totalFound") or 0):
                break
    if not ok:
        return None
    out = []
    for j in found.values():
        l = j.get("location") or {}
        if (l.get("region") or "").upper() not in ("CA", "CALIFORNIA"):
            continue
        loc = ", ".join(x for x in (l.get("city"), l.get("region")) if x) + (" (remote possible)" if l.get("remote") else "")
        out.append(dict(title=(j.get("name") or "").strip(), location=loc, dept=(j.get("function") or {}).get("label") or "",
                        url=f"https://jobs.smartrecruiters.com/{b['token']}/{j['id']}", posted=iso(j.get("releasedDate")), pay=None, _id=j["id"]))
    b["_listed"] = len(out)

    def read(r):
        det = json.loads(get(f"{base}/{r['_id']}") or b"{}")
        r["url"] = det.get("postingUrl") or r["url"]
        c = det.get("compensation") or {}
        if c.get("min") and c.get("max") and c.get("currency", "USD") == "USD":
            return (c["min"], c["max"], "hour") if "HOUR" in (c.get("period") or "").upper() else (int(c["min"]), int(c["max"]), "year")
        secs = ((det.get("jobAd") or {}).get("sections") or {}).values()
        return pay_from_text(strip_html(" ".join((x or {}).get("text") or "" for x in secs)))
    rows = fill_pay(out, read)
    for r in rows:
        r.pop("_id", None)
    return rows


def workable(b):
    base = f"https://apply.workable.com/api/v3/accounts/{b['token']}/jobs"
    out, token = [], None
    while True:
        body = {"query": "", "location": [], "department": [], "worktype": [], "remote": []}
        if token:
            body["token"] = token
        d = post_json(base, body)
        if not d:
            # A page that fails leaves the list incomplete. Report a failed read so the last
            # full pull is kept, instead of marking the unread roles as closed.
            return None
        for j in d.get("results") or []:
            places =[", ".join(x for x in (l.get("city"), l.get("region")) if x) for l in (j.get("locations") or [j.get("location") or {}])]
            loc = "; ".join(dict.fromkeys(x for x in places if x)) or ("Remote" if j.get("remote") else "")
            out.append(dict(title=(j.get("title") or "").strip(), location=loc, dept=", ".join(j.get("department") or []),
                            url=f"https://apply.workable.com/{b['token']}/j/{j['shortcode']}/", posted=iso(j.get("published")), pay=None,
                            _code=j["shortcode"]))
        token = d.get("nextPage")
        if not token or len(out) >= 1000:
            break
    b["_listed"] = len(out)
    out = [r for r in out if is_local(r["location"]) or (b["hq_local"] and is_open_remote(r["location"]))]

    def read(r):
        det = json.loads(get(f"https://apply.workable.com/api/v2/accounts/{b['token']}/jobs/{r['_code']}") or b"{}")
        return pay_from_text(strip_html(" ".join(str(det.get(k) or "") for k in ("description", "requirements", "benefits"))))
    rows = fill_pay(out, read)
    for r in rows:
        r.pop("_code", None)
    return rows


def oracle(b):
    """Oracle Recruiting. Searched by city name, then checked against the role's stated place."""
    api = f"https://{b['host']}/hcmRestApi/resources/latest"
    found, ok = {}, False
    for city in ["San Diego", "La Jolla", "Carlsbad", "Oceanside", "Vista", "Poway"]:
        finder = (f"findReqs;siteNumber={b['site']},facetsList=LOCATIONS%3BTITLES%3BCATEGORIES%3BPOSTING_DATES,limit=200,"
                  f"keyword=%22{urllib.parse.quote(city)}%22,sortBy=POSTING_DATES_DESC")
        raw = get(f"{api}/recruitingCEJobRequisitions?onlyData=true&expand=requisitionList.secondaryLocations&finder={finder}")
        if not raw:
            continue
        ok = True
        for r in ((json.loads(raw).get("items") or [{}])[0].get("requisitionList") or []):
            found[r["Id"]] = r
    if not ok:
        return None
    out = []
    for r in found.values():
        places = [r.get("PrimaryLocation") or ""] + [x.get("Name") or "" for x in r.get("secondaryLocations") or []]
        local = [x for x in places if is_local(x)]
        if not local:
            continue
        rest = [x for x in places if x and x != local[0]]
        loc = local[0] + (f" + {len(rest)} more" if len(rest) > 2 else "".join("; " + x for x in rest))
        out.append(dict(title=(r.get("Title") or "").strip(), location=loc, dept=r.get("JobFamily") or r.get("JobFunction") or "",
                        url=f"https://{b['host']}/hcmUI/CandidateExperience/en/sites/{b['site']}/job/{r['Id']}",
                        posted=iso(r.get("PostedDate")), pay=None, _id=r["Id"]))
    b["_listed"] = len(found)

    def read(r):
        raw = get(f"{api}/recruitingCEJobRequisitionDetails?expand=all&onlyData=true&finder=ById;Id=%22{r['_id']}%22,siteNumber={b['site']}")
        det = (json.loads(raw or b"{}").get("items") or [{}])[0]
        return pay_from_text(strip_html(" ".join(str(v) for k, v in det.items() if v and k.endswith("Str"))))
    rows = fill_pay(out, read)
    for r in rows:
        r.pop("_id", None)
    return rows


def icims(b):
    """iCIMS careers sites: a paged list, then each role's own page for date and pay."""
    base, out, pg, pages = f"https://{b['host']}/jobs/search?ss=1&in_iframe=1", [], 0, 1
    while pg < pages and pg < 40:
        t = text_of(f"{base}&pr={pg}")
        if not t:
            if pg == 0:
                return None
            break
        m = re.search(r"Page \d+ of (\d+)", t)
        pages = int(m.group(1)) if m else 1
        for card in t.split('class="iCIMS_JobCardItem"')[1:]:
            link = re.search(r'<a href="([^"]+/jobs/\d+/[^"]+)"[^>]*class="iCIMS_Anchor"', card)
            title = re.search(r"<h3[^>]*>\s*(.*?)\s*</h3>", card, re.S)
            place = re.search(r"Job Locations\s*</span>\s*<span[^>]*>\s*(.*?)\s*</span>", card, re.S)
            if not (link and title):
                continue
            # "US-CA-San Diego | US-MA-Bedford" -> "San Diego, CA; Bedford, MA"
            places = []
            for part in strip_html(place.group(1) if place else "").split("|"):
                bits = [x.strip() for x in part.strip().split("-", 2)]
                places.append(f"{bits[2]}, {bits[1]}" if len(bits) == 3 else part.strip())
            out.append(dict(title=strip_html(title.group(1)), location="; ".join(x for x in places if x), dept="",
                            url=html.unescape(link.group(1)).split("?")[0], posted=None, pay=None))
        pg += 1
        time.sleep(0.3)
    b["_listed"] = len(out)
    out = [r for r in out if is_local(r["location"]) or (b["hq_local"] and is_open_remote(r["location"]))]

    def read(r):
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', text_of(r["url"] + "?in_iframe=1"), re.S):
            try:
                o = json.loads(block)
            except ValueError:
                continue
            # Some sites fill in a made-up date: the moment of the request, moved back whole years.
            made_up = str(o.get("datePosted"))[4:] == str(o.get("validThrough"))[4:]
            r["posted"] = None if made_up else iso(o.get("datePosted"))
            r["dept"] = o.get("occupationalCategory") or ""
            return pay_from_text(strip_html(o.get("description")))
        return None
    return fill_pay(out, read)


def successfactors(b):
    """SAP SuccessFactors careers sites, searched by city."""
    found, ok = {}, False
    for city in b.get("search") or ["San Diego", "Carlsbad", "Vista", "Oceanside"]:
        start = 0
        while start < 500:
            t = text_of(f"https://{b['host']}/search/?q=&locationsearch={urllib.parse.quote(city)}&startrow={start}")
            if not t:
                break
            ok = True
            rows = t.split('<tr class="data-row">')[1:]
            for row in rows:
                link = re.search(r'<a href="(/job/[^"]+)" class="jobTitle-link">\s*(.*?)\s*</a>', row, re.S)
                place = re.search(r'<span class="jobLocation">\s*([^<]+?)\s*</span>', row)
                when = re.search(r'<span class="jobDate">\s*([^<]+?)\s*</span>', row)
                if not link:
                    continue
                posted = None
                try:
                    posted = dt.datetime.strptime(when.group(1), "%b %d, %Y").date().isoformat() if when else None
                except ValueError:
                    pass
                loc = re.sub(r",\s*US\b.*$", "", strip_html(place.group(1))) if place else ""
                found[link.group(1)] = dict(title=strip_html(link.group(2)), location=loc, dept="",
                                            url=f"https://{b['host']}{link.group(1)}", posted=posted, pay=None)
            if len(rows) < 25:
                break
            start += 25
    if not ok:
        return None
    b["_listed"] = len(found)
    out = [r for r in found.values() if is_local(r["location"])]
    return fill_pay(out, lambda r: pay_from_text(strip_html(text_of(r["url"]))))


def adp(b):
    """ADP Workforce Now career centers. The list already carries the pay range."""
    q = f"cid={b['token']}&ccId={b['cc']}&lang=en_US"
    raw = get(f"https://workforcenow.adp.com/mascsr/default/careercenter/public/events/staffing/v1/job-requisitions?{q}&locale=en_US&$top=200")
    if not raw:
        return None
    out = []
    for r in json.loads(raw).get("jobRequisitions") or []:
        g = r.get("customFieldGroup") or {}
        strings = {f["nameCode"]["codeValue"]: f.get("stringValue") for f in g.get("stringFields") or []}
        codes = {f["nameCode"]["codeValue"]: f.get("shortName") for f in g.get("codeFields") or []}
        places = [((l.get("nameCode") or {}).get("shortName") or "").strip() for l in r.get("requisitionLocations") or []]
        loc = "; ".join(re.sub(r",\s*US$", "", x) for x in places if x) or "Remote"
        pg, pay = r.get("payGradeRange") or {}, None
        lo, hi = (pg.get("minimumRate") or {}).get("amountValue"), (pg.get("maximumRate") or {}).get("amountValue")
        if lo and hi:
            pay = (round(lo, 2), round(hi, 2), "hour") if "hour" in (codes.get("SalaryType") or "").lower() else (int(lo), int(hi), "year")
        out.append(dict(title=(r.get("requisitionTitle") or "").strip(), location=loc, dept=strings.get("JobClass") or "",
                        url=f"https://workforcenow.adp.com/mascsr/default/mdf/recruitment/recruitment.html?{q}&jobId={strings.get('ExternalJobID')}",
                        posted=iso(r.get("postDate")), pay=pay))
    b["_listed"] = len(out)
    return [r for r in out if is_local(r["location"]) or (b["hq_local"] and is_open_remote(r["location"]))]


def bamboohr(b):
    base = f"https://{b['token']}.bamboohr.com/careers"
    raw = get(base + "/list")
    if not raw:
        return None
    out = []
    for j in json.loads(raw).get("result") or []:
        l = j.get("location") or j.get("atsLocation") or {}
        loc = ", ".join(x for x in (l.get("city"), l.get("state") or l.get("province")) if x)
        if j.get("isRemote") or str(j.get("locationType")) == "1":
            loc = f"{loc} (remote possible)" if loc else "Remote"
        out.append(dict(title=(j.get("jobOpeningName") or "").strip(), location=loc, dept=j.get("departmentLabel") or "",
                        url=f"{base}/{j['id']}", posted=None, pay=None, _id=j["id"]))
    b["_listed"] = len(out)
    out = [r for r in out if is_local(r["location"]) or (b["hq_local"] and is_open_remote(r["location"]))]

    def read(r):
        jo = (json.loads(get(f"{base}/{r['_id']}/detail") or b"{}").get("result") or {}).get("jobOpening") or {}
        r["posted"] = iso(jo.get("datePosted"))
        return pay_from_text(str(jo.get("compensation") or "")) or pay_from_text(strip_html(jo.get("description")))
    rows = fill_pay(out, read)
    for r in rows:
        r.pop("_id", None)
    return rows


FETCH = {"greenhouse": greenhouse, "lever": lever, "ashby": ashby, "workday": workday, "ukg": ukg, "paylocity": paylocity,
         "smartrecruiters": smartrecruiters, "workable": workable, "oracle": oracle, "icims": icims,
         "successfactors": successfactors, "adp": adp, "bamboohr": bamboohr}


def pull_jobs():
    jobs, boards, seen_keys = [], [], set()

    def one(b):
        return b, FETCH[b["ats"]](b)

    with cf.ThreadPoolExecutor(6) as ex:
        for b, rows in ex.map(one, CFG["job_boards"]):
            status = "ok" if rows is not None else "failed"
            kept = 0
            for r in rows or []:
                local = is_local(r["location"])
                remote = is_remote(r["location"])
                # Keep roles based here, plus remote/field roles at companies headquartered here.
                if not (local or (b["hq_local"] and is_open_remote(r["location"]))):
                    continue
                if re.search(r"talent community|general interest|future opportunit|open application|general application|symposium|non-?paid|unpaid", r["title"], re.I):
                    continue  # a sign-up form, not an open role
                key = (re.sub(r"[^a-z0-9]", "", r["title"].lower()), r["location"].lower(), r["posted"])
                if key in seen_keys:
                    continue  # the same posting listed on a parent and a subsidiary board
                seen_keys.add(key)
                fn, lvl = classify(r["title"], r["dept"])
                where = "San Diego" if local and not remote else ("San Diego or remote" if local else "Remote")
                age = (TODAY - dt.date.fromisoformat(r["posted"])).days if r["posted"] else None
                jobs.append(dict(
                    id=hashlib.sha1(r["url"].encode()).hexdigest()[:10], company=b["company"], title=r["title"], location=r["location"],
                    where=where, dept=r["dept"], fn=fn, level=lvl, url=r["url"], posted=r["posted"], age=age,
                    pay_min=r["pay"][0] if r["pay"] else None, pay_max=r["pay"][1] if r["pay"] else None,
                    pay_unit=r["pay"][2] if r["pay"] else None, source=b["ats"].capitalize(),
                ))
                kept += 1
            boards.append(dict(company=b["company"], ats=b["ats"], status=status, total=b.pop("_listed", len(rows or [])), kept=kept, kind=b["kind"], hq_local=b["hq_local"]))
            print(f"  {b['company']:28} {status:6} {len(rows or []):4} postings, {kept:3} kept", file=sys.stderr)
    return jobs, boards


def carry_over(jobs, boards, prev_jobs):
    """If an employer's site could not be read today, keep its roles from the last pull rather than drop them."""
    for b in boards:
        if b["status"] != "failed":
            continue
        rows = [j for j in prev_jobs if j["company"] == b["company"]]
        if rows:
            jobs.extend(rows)
            b["status"], b["kept"] = "stale", len(rows)
            print(f"  {b['company']}: not readable today, kept {len(rows)} roles from the last pull", file=sys.stderr)


def track(jobs, boards):
    """Record when each posting was first seen. Marks roles new today and counts roles that closed."""
    path, today = DATA / "seen.json", TODAY.isoformat()
    seen = json.loads(path.read_text()) if path.exists() else {"since": today, "last_pull": None, "prev_pull": None, "roles": {}}
    if seen["last_pull"] != today:
        seen["prev_pull"], seen["last_pull"] = seen["last_pull"], today
    roles, since = seen["roles"], seen["since"]
    # The day each employer was first read. Its roles on that day were already open, so they are not "new".
    added = seen.setdefault("companies", {})
    for e in roles.values():
        added[e["company"]] = min(added.get(e["company"], e["first"]), e["first"])
    for b in boards:
        added.setdefault(b["company"], today)
    current = set()
    for j in jobs:
        current.add(j["url"])
        e = roles.setdefault(j["url"], dict(first=today, company=j["company"], title=j["title"], posted=j["posted"]))
        e["last"] = today
        e.pop("closed", None)
        j["first_seen"] = e["first"]
        # Roles already open on the first day of tracking are not "new".
        j["new"] = e["first"] == today and today != since and added[j["company"]] != today
        if j["posted"]:
            j["age"] = max(0, (TODAY - dt.date.fromisoformat(j["posted"])).days)
        elif e["first"] not in (since, added[j["company"]]):
            j["age"], j["age_min"] = (TODAY - dt.date.fromisoformat(e["first"])).days, True  # open at least this long
        else:
            j["age"] = None
    read_ok = {b["company"] for b in boards if b["status"] == "ok"}
    for url, e in roles.items():
        if url not in current and "closed" not in e and e["company"] in read_ok:
            e["closed"] = today
    cutoff = (TODAY - dt.timedelta(days=365)).isoformat()
    seen["roles"] = {u: e for u, e in roles.items() if e.get("closed", today) >= cutoff}
    path.write_text(json.dumps(seen, indent=1))
    new = sum(1 for j in jobs if j["new"])
    closed = sum(1 for e in seen["roles"].values() if e.get("closed") == today)
    jobs.sort(key=lambda j: (j["age"] if j["age"] is not None else 10**6, j["company"].lower(), j["title"].lower()))
    hpath = DATA / "history.json"
    hist = [h for h in (json.loads(hpath.read_text()) if hpath.exists() else []) if h["date"] != today]
    hist.append(dict(date=today, jobs=len(jobs), new=new, closed=closed, with_pay=sum(1 for j in jobs if j["pay_min"])))
    hpath.write_text(json.dumps(hist, indent=1))
    return dict(new_today=new, closed_today=closed, tracking_since=since, prev_pull=seen["prev_pull"])


# ---------- funding (SEC Form D) ----------

FUND_WORDS = re.compile(r"\b(fund|lp|l\.p\.?|capital|partners|ventures|investors|holdings?|reit|dst|opportunity|series|spv|trust|equity|co-invest|investments?|real estate|apartments|properties|portfolio|feeder|storage|yieldco|llc|bancorp|jv)\b|^rtp-", re.I)
LIFE_WORDS = re.compile(r"therap|bio|pharm|medic|health|genom|diagnos|neuro|cell|onc|dna|\bmd\b|surg|prosthet|sensor|path\b|lab", re.I)
NOT_LIFE = {"Nuvve Holding", "Shield AI", "BlueNalu", "Greenview Labs", "Mottainai Labs", "Serafin Labs", "Fabric8Labs", "Obsidian Sensors", "Hydrocean"}
ALSO_LIFE = {"Meduloc", "Mindera", "Cooler Heads Care", "Qureator", "InferenceMD"}


FIX_WORDS = {"vst": "VST", "iqhq": "IQHQ", "9amhealth": "9amHealth", "dna": "DNA", "gpods": "GPods", "uflo1": "UFLO1", "llc": "LLC", "ai": "AI", "jv": "JV"}


def clean_name(n):
    n = re.sub(r"\s+\(CIK.*$", "", n).strip()
    ticker = None
    m = re.search(r"\s+\(([A-Z, ]+)\)$", n)
    if m:
        ticker = m.group(1).split(",")[0].strip()
        n = n[: m.start()].strip()
    n = re.sub(r"/DE$", "", n).strip().rstrip(",")
    letters = [c for c in n if c.isalpha()]
    if letters and sum(c.isupper() for c in letters) / len(letters) > 0.6:
        n = " ".join(FIX_WORDS.get(w.lower().strip(".,"), w.capitalize()) for w in n.split())
    n = re.sub(r",?\s+(Inc|Corp|Corporation|Co)\.?$", "", n, flags=re.I).strip().rstrip(",")
    return n, ticker


HEALTH_INDUSTRIES = {"Biotechnology", "Pharmaceuticals", "Other Health Care", "Hospitals & Physicians", "Health Insurance"}


def pull_funding():
    seen = {}
    for form in ("D", "D/A"):
        for city in CFG["funding_cities"]:
            frm = 0
            while True:
                q = urllib.parse.urlencode({"q": f'"{city}"', "forms": form, "dateRange": "custom",
                                            "startdt": CFG["funding_start"], "enddt": TODAY.isoformat(), "from": frm})
                raw = get("https://efts.sec.gov/LATEST/search-index?" + q)
                if not raw:
                    break
                hits = json.loads(raw)["hits"]["hits"]
                for h in hits:
                    s = h["_source"]
                    locs = [l for l in (s.get("biz_locations") or []) if l]
                    if not any(l.lower().startswith(c.lower()) and l.upper().endswith(", CA") for l in locs for c in CFG["funding_cities"]):
                        continue
                    seen[s["adsh"]] = dict(adsh=s["adsh"], cik=str(int(s["ciks"][0])), raw_name=s["display_names"][0],
                                           date=s["file_date"], form=s["form"], city=locs[0].split(",")[0])
                frm += len(hits)
                if len(hits) < 100 or frm >= 3000:
                    break
                time.sleep(0.2)
    # One row per company: latest filing, count of filings this year.
    by = {}
    for f in seen.values():
        name, ticker = clean_name(f["raw_name"])
        if FUND_WORDS.search(name):
            continue
        k = f["cik"]
        row = by.setdefault(k, dict(company=name, ticker=ticker, cik=k, city=f["city"], filings=0, latest=None, first=None, new_filing=False))
        row["filings"] += 1
        if f["form"] == "D":
            row["new_filing"] = True
        if not row["latest"] or f["date"] > row["latest"]:
            row["latest"], row["adsh"] = f["date"], f["adsh"]
        if not row["first"] or f["date"] < row["first"]:
            row["first"] = f["date"]
    rows = []
    for r in by.values():
        r["life"] = (bool(LIFE_WORDS.search(r["company"])) and r["company"] not in NOT_LIFE) or r["company"] in ALSO_LIFE
        r["sector"] = "Life sciences" if r["life"] else "Other"
        r["public"] = bool(r["ticker"])
        r["url"] = f"https://www.sec.gov/Archives/edgar/data/{r['cik']}/{r['adsh'].replace('-', '')}/"
        r["days_ago"] = (TODAY - dt.date.fromisoformat(r["latest"])).days
        r["amount_sold"] = r["amount_offered"] = None
        rows.append(r)
    if not SEC_CONTACT and (DATA / "funding.json").exists():
        # No contact set for this run: carry over what an earlier run read from the same filings.
        old = {f.get("adsh"): f for f in json.loads((DATA / "funding.json").read_text())}
        for r in rows:
            o = old.get(r["adsh"])
            if o:
                for k in ("amount_sold", "amount_offered", "industry", "life", "sector"):
                    if k in o:
                        r[k] = o[k]
    if SEC_CONTACT:
        ua = f"{UA} {SEC_CONTACT}"
        for r in rows:
            raw = get(r["url"] + "primary_doc.xml", ua=ua)
            if not raw:
                continue
            try:
                x = ET.fromstring(raw)
                def t(p):
                    e = x.find(p)
                    return e.text.strip() if e is not None and e.text else None
                sold, offered = t("offeringData/offeringSalesAmounts/totalAmountSold"), t("offeringData/offeringSalesAmounts/totalOfferingAmount")
                r["amount_sold"] = int(float(sold)) if sold and sold.replace(".", "").isdigit() else None
                r["amount_offered"] = int(float(offered)) if offered and offered.replace(".", "").isdigit() else None
                r["industry"] = t("offeringData/industryGroup/industryGroupType")
                # The filer's own industry choice beats a guess from the company name.
                if r["industry"] in HEALTH_INDUSTRIES:
                    r["life"], r["sector"] = True, "Life sciences"
            except ET.ParseError:
                pass
            time.sleep(0.15)
    rows.sort(key=lambda r: r["latest"], reverse=True)
    print(f"  funding: {len(seen)} filings -> {len(rows)} operating companies ({sum(r['life'] for r in rows)} life sciences)", file=sys.stderr)
    return rows


# ---------- trials ----------

def pull_trials():
    out = {}

    def one(name):
        q = urllib.parse.urlencode({"query.lead": name, "filter.overallStatus": "RECRUITING", "countTotal": "true", "pageSize": 50,
                                    "fields": "protocolSection.sponsorCollaboratorsModule.leadSponsor.name,protocolSection.designModule.phases"})
        raw = get("https://clinicaltrials.gov/api/v2/studies?" + q)
        if not raw:
            return name, None
        d = json.loads(raw)
        key = re.sub(r"[^a-z0-9]", "", name.lower().split(" ")[0])
        n, phases = 0, set()
        for s in d.get("studies", []):
            p = s.get("protocolSection", {})
            lead = p.get("sponsorCollaboratorsModule", {}).get("leadSponsor", {}).get("name", "")
            if key not in re.sub(r"[^a-z0-9]", "", lead.lower()):
                continue  # the search is fuzzy; keep only trials this company leads
            n += 1
            for ph in p.get("designModule", {}).get("phases", []) or []:
                phases.add(ph.replace("PHASE", "Phase ").replace("EARLY_", "Early ").strip())
        return name, dict(recruiting=n, phases=sorted(phases))

    with cf.ThreadPoolExecutor(4) as ex:
        for name, res in ex.map(one, CFG["trial_sponsors"]):
            if res is not None:
                out[name] = res
    print(f"  trials: {sum(1 for v in out.values() if v['recruiting'])} of {len(out)} sponsors recruiting", file=sys.stderr)
    return out


# ---------- companies ----------

def norm(n):
    n = re.sub(r"[^a-z0-9 ]", "", n.lower())
    n = re.sub(r"\b(inc|corp|corporation|co|llc|ltd)\b", "", n)
    return re.sub(r"\s+", " ", n).strip()


def build_companies(jobs, boards, funding, trials):
    co = {}

    def row(name):
        return co.setdefault(norm(name), dict(company=name, kind=None, roles=0, tracked=False, filing=None, filing_url=None,
                                               reported=None, round=None, trials=None, phases=[], signals=0))

    for b in boards:
        r = row(b["company"])
        r["kind"], r["tracked"], r["roles"], r["hq_local"] = b["kind"], b["status"] == "ok", b["kept"], b["hq_local"]
    for f in funding:
        if not f["life"]:
            continue
        r = row(f["company"])
        r["filing"], r["filing_url"], r["city"] = f["latest"], f["url"], f["city"]
        r["amount_sold"] = f.get("amount_sold")
    for rr in CFG["reported_rounds"]:
        r = row(rr["company"])
        r["reported"], r["round"] = rr["amount_usd"], rr["round"]
    for name, t in trials.items():
        if t["recruiting"]:
            r = row(name)
            r["trials"], r["phases"] = t["recruiting"], t["phases"]
    for r in co.values():
        r["signals"] = sum(bool(x) for x in (r["roles"], r["filing"] or r["reported"], r["trials"]))
    out = sorted(co.values(), key=lambda r: (-r["signals"], -r["roles"], r["company"].lower()))
    return out


def main():
    DATA.mkdir(exist_ok=True)
    print("jobs", file=sys.stderr)
    jobs, boards = pull_jobs()
    prev_path = DATA / "jobs.json"
    prev_jobs = json.loads(prev_path.read_text()) if prev_path.exists() else []
    carry_over(jobs, boards, prev_jobs)
    if prev_jobs and len(jobs) < 0.8 * len(prev_jobs) and "--force" not in sys.argv:
        sys.exit(f"stopped: only {len(jobs)} roles read against {len(prev_jobs)} last time. Nothing was saved. "
                 "Run again, or pass --force if the drop is real.")
    tracked = track(jobs, boards)
    print("funding", file=sys.stderr)
    funding = pull_funding()
    print("trials", file=sys.stderr)
    trials = pull_trials()
    companies = build_companies(jobs, boards, funding, trials)
    meta = dict(
        built=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), date=TODAY.isoformat(), region=CFG["region"],
        jobs=len(jobs), employers=sum(1 for b in boards if b["kept"]), boards=boards,
        with_pay=sum(1 for j in jobs if j["pay_min"]), funding_companies=len(funding),
        funding_life=sum(1 for f in funding if f["life"]), funding_start=CFG["funding_start"],
        amounts_from_sec=any(f.get("amount_sold") for f in funding), reported_rounds=CFG["reported_rounds"],
        **tracked,
    )
    for name, obj in (("jobs", jobs), ("funding", funding), ("companies", companies), ("meta", meta)):
        (DATA / f"{name}.json").write_text(json.dumps(obj, indent=1))
    print(f"done: {len(jobs)} jobs ({tracked['new_today']} new, {tracked['closed_today']} closed since the last pull), "
          f"{len(funding)} funded companies, {len(companies)} companies", file=sys.stderr)


if __name__ == "__main__":
    main()
