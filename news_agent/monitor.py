#!/usr/bin/env python3
"""
Breaking-news monitor: pulls RSS from preferred sources, tags region + category,
scores each item, strips duplicates against the published log, and writes a
ranked candidate queue for the editorial pass.

Usage:
    python3 monitor.py                 # full cycle
    python3 monitor.py --hours 6       # only items newer than 6 hours
    python3 monitor.py --limit 15      # top N candidates in queue
"""
import argparse
import html
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

BASE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(BASE, "state")
IST = timezone(timedelta(hours=5, minutes=30))

CFG = json.load(open(os.path.join(BASE, "config.json"), encoding="utf-8"))

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"

# --------------------------------------------------------------------------
# keyword maps
# --------------------------------------------------------------------------
REGION_KEYS = {
    "hyderabad": ["hyderabad", "secunderabad", "cyberabad", "malkajgiri", "rachakonda",
                  "shamshabad", "rgia", "ghmc", "kukatpally", "gachibowli", "madhapur",
                  "uppal", "charminar", "nampally", "bowenpally", "jubilee hills",
                  "banjara hills", "masab tank", "medchal", "rangareddy", "ranga reddy",
                  "khairatabad", "balapur", "tolichowki", "ameerpet", "shamshabad",
                  "musi river", "old city", "telangana police"],
    "telangana": ["telangana", "warangal", "karimnagar", "nizamabad", "khammam",
                  "nalgonda", "mahbubnagar", "mahabubnagar", "adilabad", "siddipet",
                  "sangareddy", "vikarabad", "mancherial", "jagtial", "sircilla",
                  "gadwal", "nagarkurnool", "yadadri", "bhadradri", "telangana assembly",
                  "revanth reddy", "hydraa", "zaheerabad", "kamareddy"],
    "india": ["india", "new delhi", "mumbai", "pm modi", "supreme court", "high court",
              "parliament", "bsf", "crpf", "nia court", "cbi", "isro", "rbi", "brics",
              "bengaluru", "chennai", "kolkata", "jammu and kashmir", "punjab police",
              "maharashtra", "kerala", "keralam", "tamil nadu", "gujarat", "uttar pradesh",
              "central government", "union government", "andhra pradesh",
              "manipur", "imphal", "kuki", "assam", "meghalaya", "tripura", "mizoram",
              "nagaland", "arunachal", "odisha", "bhubaneswar", "bihar", "patna",
              "jharkhand", "ranchi", "chhattisgarh", "raipur", "madhya pradesh", "bhopal",
              "rajasthan", "jaipur", "uttarakhand", "dehradun", "himachal", "shimla",
              "haryana", "chandigarh", "goa", "puducherry", "karnataka", "mysuru",
              "mangaluru", "hubballi", "thiruvananthapuram", "kozhikode", "kochi",
              "coimbatore", "madurai", "vijayawada", "visakhapatnam", "amaravati",
              "tirupati", "aiims", "drdo", "iiser", "iit ", "ediic", "delhi",
              "jammu", "kashmir", "srinagar", "j&k", "leh", "ladakh",
              "morena", "kuno", "gwalior", "indore", "bengal", "west bengal",
              "mamata", "stalin", "dmk", "aiadmk", "tvk", "naidu", "apepdcl",
              "ap cm", "chandrababu", "lokesh", "andhra", "telugu desam",
              "tdp", "ysrcp", "janasena", "pawan kalyan", "kcr", "ktr",
              "bjd", "naveen", "shiv sena", "udhav", "thackeray",
              "rjd", "jd(u)", "samajwadi", "akhilesh", "mayawati", "bsp",
              "trinamool", "tmc",
              # NOT "congress" - it also means the US Congress, and this URL check
              # runs before the /international/ check, so "us-congress-passes-bill"
              # would have been misfiled as an Indian story.
              "election commission of india", "eci", "chief election commissioner"],
}

CATEGORY_RULES = [
    # 20 Nov owner "add cricket and football news if available". Sport had no
    # category at all, so every match report scored 0 for content and was
    # truncated out of the 120-story candidate pool before the card was even
    # built. Weighted below politics and elections, so local hard news still
    # leads and sport takes the slot the owner gave it.
    ("sports", ["cricket", "cricketer", "ipl", "bcci", "icc", "t20", "odi",
                "ranji", "duleep", "ashes", "asia cup", "world cup",
                "champions trophy", "test match", "test series", "wicket",
                "wickets", "batsman", "batsmen", "batter", "bowler", "bowling",
                "innings", "all-rounder", "wicket-keeper", "half-century",
                "hat-trick", "run chase", "playing xi", "net run rate",
                "football", "soccer", "fifa", "uefa", "premier league",
                "champions league", "la liga", "serie a", "bundesliga",
                "indian super league", "isl", "i-league", "santosh trophy",
                "messi", "ronaldo", "mbappe", "real madrid", "barcelona",
                "manchester united", "manchester city", "liverpool",
                "hockey", "kabaddi", "badminton", "wimbledon", "grand slam",
                "olympics", "asian games", "commonwealth games",
                "gold medal", "silver medal", "bronze medal",
                # 21 Nov owner: "CRICKET , FOOTBALL, TENNIS PREFERRED,
                # CRICKET MORE, MAN OF THE MATCH, MORE SIXES, HATTRICK".
                # Tennis had only "wimbledon" and "grand slam", so the ATP /
                # WTA tour - which runs all year - was invisible to the
                # pipeline.
                "tennis", "atp", "wta", "us open", "french open",
                "australian open", "roland garros", "atp finals",
                "wta finals", "davis cup", "billie jean king cup",
                "djokovic", "alcaraz", "sinner", "swiatek", "sabalenka",
                "medvedev", "zverev", "gauff", "rublev", "tsitsipas",
                "man of the match", "player of the match",
                "man of the series", "player of the series",
                "sixes", "hat trick", "hattrick", "five-wicket haul",
                "double hundred", "triple century", "stumps", "run out",
                "duleep trophy", "vijay hazare", "syed mushtaq ali",
                "ranji trophy", "wpl", "sa20", "ilt20", "bbl", "psl",
                "county championship", "the hundred",
                # scoreline wording a match report always uses
                "wickets", "stumps", "scorecard",
                "smat", "syed mushtaq ali", "vijay hazare", "wtc",
                "t20i", "odis", "spinner", "pacer", "seamer", "allrounder",
                "century", "centuries", "fifty", "sixes", "boundaries",
                "batting", "fielding", "squad", "toss", "overs", "captaincy",
                "selectors", "innings", "bowling", "icc"]),
    # owner 16 Nov "cover full up election": election and poll coverage gets its
    # own category so it can be ranked on merit instead of being buried inside
    # political_major. All matching rules are collected, so this ADDS a tag
    # without taking anything away from the existing categories.
    # "run-off" is absent on purpose - it also means rain running off a dam.
    ("election_poll", ["election", "elections", "electoral", "polls", "polling",
                       "ballot", "voter", "voters", "voting", "votes", "vote chori",
                       "vote chor", "candidate", "candidates", "nomination",
                       "nominations", "constituency", "constituencies",
                       "by-election", "bypoll", "by-poll", "booth", "booths",
                       "franchise", "suffrage", "referendum", "plebiscite",
                       "canvassing", "manifesto", "mlc", "mla",
                       "member of parliament", "legislative council",
                       "legislative assembly", "assembly polls", "local body polls",
                       "municipal election", "panchayat polls", "graduate constituency",
                       "teachers constituency", "election commission",
                       "chief electoral officer", "electoral rolls", "repoll"]),
    ("fire_explosion", ["fire breaks", "fire erupts", "blast", "explosion", "boiler burst",
                        "gas leak", "fire at", "major fire", "caught fire"]),
    ("accident_casualty", ["dead", "killed", "dies", "death toll", "casualties", "injured",
                           "accident", "collapses", "derail", "crash", "runs over", "hits truck",
                           "capsize", "electrocut", "drowned", "suicide", "murder", "stabbed",
                           "strangled", "body found"]),
    ("disaster_weather", ["flood", "heavy rain", "rains lash", "red alert", "orange alert",
                          "cyclone", "depression", "earthquake", "tremor", "landslide",
                          "heatwave", "heat wave", "cloudburst", "imd warns", "waterlogging",
                          "dam water released", "influx"]),
    ("security_terror", ["terror", "terrorist", "let", "jem", "isis", "naxal", "maoist",
                         "encounter", "arms seized", "weapon", "armoury", "ammunition",
                         "hijack", "bomb scare", "ied", "grenade", "hafiz saeed", "attack on"]),
    ("major_crime", ["rape", "sexual assault", "molestation", "kidnap", "abduct", "robbery",
                     "dacoity", "cheating", "fraud", "scam", "extortion", "human trafficking",
                     "chain snatch", "drug", "ganja", "narcotic", "gold smuggling"]),
    ("police_operation", ["arrested", "arrests", "apprehend", "detained", "busts", "busted",
                          "crackdown", "seized", "seizes", "raids", "police operation",
                          "non-bailable warrant", "warrant against", "chargesheet", "custody"]),
    ("court_judgment", ["supreme court", "high court", "court orders", "court directs",
                        "convicted", "sentenced", "acquitted", "bail", "judgment", "verdict",
                        "tribunal", "stays", "notice to"]),
    ("govt_announcement", ["government announces", "cabinet clears", "cabinet approves",
                           "government order issued", "notified", "scheme launched", "sanction",
                           "assembly passes", "bill passed", "passes bill", "ordinance",
                           "free of cost", "waiver", "subsidy", "recruitment", "notification"]),
    ("traffic_disruption", ["traffic diversion", "traffic alert", "strike", "bandh",
                            "road blocked", "halt services", "off the road", "boycott",
                            "metro services", "bus services suspended", "rally",
                            "congestion", "road closed", "jam"]),
    ("public_safety_warning", ["food safety", "advisory", "warning issued", "alert issued",
                               "unsafe", "contaminated", "ban on", "suspended licence",
                               "suspends fssai", "recall", "health hazard", "spike in cases",
                               "outbreak", "water crisis", "power cut", "outage",
                               "quality check", "show cause notice"]),
    ("infrastructure_failure", ["bridge", "collapse", "pothole", "power failure",
                                "pipeline burst", "water supply", "metro delay",
                                "signal failure", "crack", "retaining wall", "flyover"]),
    ("political_major", ["resigns", "resignation", "expelled", "suspended from", "defect",
                         "joins", "alliance", "mla", "member of parliament", "minister", "chief minister",
                         "chief minister", "prime minister", "president", "election", "polls", "manifesto",
                         "house arrest", "dharna", "protest"]),
    ("protest_major", ["protest", "dharna", "march", "rally", "stir", "hunger strike",
                       "demonstration"]),
    ("economic_major", ["rupee", "inflation", "gdp", "sensex", "nifty", "crude oil",
                        "gold price", "fii", "rate cut", "repo rate", "layoffs",
                        "investment", "fdi", "export", "import ban"]),
    ("international_conflict", ["war", "airstrike", "missile", "ceasefire", "conflict",
                                "invasion", "sanctions", "un security council", "nato",
                                "hostage"]),
    ("missing_person", ["missing", "untraceable", "lost contact", "search on for"]),
]

# things that must never be published
BLOCKLIST = ["bigg boss", "instagram trend", "photo trend", "horoscope",
             "astrolog", "recipe", "movie review", "box office", "trailer",
             "song release", "fashion show", "celebrity wedding", "viral video",
             "salaries of all", "microlot", "bespoke", "luxury villas",
             "infinite dots", "weaver showcases", "take the leap", "yayoi",
             "king oyo", "cricket world cup squad", "jersey launch", "first look",
             "teaser", "ott release", "music video", "birthday wishes", "wedding photos"]

# entertainment / lifestyle vocabulary -> routine unless a genuine incident is stated
SOFT_DOMAINS = ["entertainment", "bollywood", "tollywood", "hollywood", "sports",
                "cricket", "cinema", "celebrity", "lifestyle", "travel feature",
                "food feature", "fashion", "music", "television"]

# real-incident verbs that rescue a story sitting in a soft domain
HARD_INCIDENT_VERBS = ["arrested", "killed", "dead", "dies", "murder", "rape",
                       "accident", "fire", "blast", "collision", "stabbed",
                       "assaulted", "robbed", "looted", "suicide", "injured"]

PREFERRED_ONLY_HINT = "Prefer The Hindu / Munsif. Use others only to confirm."


def log(*a):
    print(*a, file=sys.stderr, flush=True)


# --------------------------------------------------------------------------
# fetching
# --------------------------------------------------------------------------
def strip_cdata(s):
    if not s:
        return ""
    s = re.sub(r"<!\[CDATA\[(.*?)\]\]>", r"\1", s, flags=re.S)
    return html.unescape(s).strip()


def fetch(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


BOILERPLATE = [
    r"Get the latest updates in Hyderabad City News.*$",
    r"\*\s*Siasat\.com.*$",
    r"Tags Sidebar.*$",
    r"Menu\s*\*\s*Siasat.*$",
    r"Also Read.*$",
    r"\(Source:\s*X\s*@\w+\)\s*$",
    r"Follow us on (Twitter|Facebook|Instagram).*$",
    r"Advertisement\s*$",
]


def clean_excerpt(text):
    t = re.sub(r"\s+", " ", text or "").strip()
    for pat in BOILERPLATE:
        t = re.sub(pat, "", t, flags=re.I).strip()
    return t


# --- feed artwork (owner 6 Oct: the digest card now carries a news photo) -----
# Feeds publish their lead image in four different shapes. All four are tried,
# most reliable first, so the card can use the story's OWN picture.
_IMG_TAG = re.compile(r"<(?:media:content|enclosure)\b([^>]*)>", re.I)
_IMG_THUMB = re.compile(r"<media:thumbnail\b([^>]*)>", re.I)
_ATTR_URL = re.compile(r"""\b(?:url|href)\s*=\s*["']([^"']+)["']""", re.I)
_ATTR_TYPE = re.compile(r"""\btype\s*=\s*["']([^"']*)["']""", re.I)
_ATTR_MEDIUM = re.compile(r"""\bmedium\s*=\s*["']([^"']*)["']""", re.I)
_IMG_SRC = re.compile(r"""<img\b[^>]*\bsrc\s*=\s*["']([^"']+)["']""", re.I)


def _attr(rx, attrs):
    m = rx.search(attrs)
    return m.group(1).strip() if m else ""


def _item_image(block, desc_html):
    """The artwork a feed published with this item, or "".

    Order: media:content / enclosure (only when it declares itself an image -
    many feeds attach audio/video enclosures we must never try to render),
    then media:thumbnail, then an <img> inside the description HTML.
    """
    for m in _IMG_TAG.finditer(block or ""):
        attrs = m.group(1)
        typ = _attr(_ATTR_TYPE, attrs).lower()
        med = _attr(_ATTR_MEDIUM, attrs).lower()
        if "image" not in typ and med != "image":
            continue
        u = _attr(_ATTR_URL, attrs)
        if u.lower().startswith(("http://", "https://")):
            return u
    for m in _IMG_THUMB.finditer(block or ""):
        u = _attr(_ATTR_URL, m.group(1))
        if u.lower().startswith(("http://", "https://")):
            return u
    if desc_html:
        u = _attr(_IMG_SRC, desc_html)
        if u.lower().startswith(("http://", "https://")):
            return u
    # last resort: any <img> anywhere in the item. Telangana Today (and other
    # WordPress feeds) publish their lead art inside <content:encoded> rather
    # than the description, so scanning only the description missed it.
    u = _attr(_IMG_SRC, block or "")
    if u.lower().startswith(("http://", "https://")):
        return u
    return ""


def parse_rss(xml_text):
    out = []
    blocks = re.findall(r"<item[\s>](.*?)</item>", xml_text, re.S)
    if not blocks:  # atom fallback
        blocks = re.findall(r"<entry[\s>](.*?)</entry>", xml_text, re.S)
    for b in blocks:
        title = strip_cdata((re.search(r"<title[^>]*>(.*?)</title>", b, re.S) or [None, ""])[1])
        link = strip_cdata((re.search(r"<link[^>]*>(.*?)</link>", b, re.S) or [None, ""])[1])
        if not link:
            m = re.search(r'<link[^>]*href="([^"]+)"', b)
            link = m.group(1) if m else ""
        pub = strip_cdata((re.search(r"<pubDate[^>]*>(.*?)</pubDate>", b, re.S)
                           or re.search(r"<published[^>]*>(.*?)</published>", b, re.S)
                           or re.search(r"<updated[^>]*>(.*?)</updated>", b, re.S)
                           or [None, ""])[1])
        desc = strip_cdata((re.search(r"<description[^>]*>(.*?)</description>", b, re.S)
                            or re.search(r"<summary[^>]*>(.*?)</summary>", b, re.S)
                            or [None, ""])[1])
        image = _item_image(b, desc)          # before the HTML strip
        desc = re.sub(r"<[^>]+>", " ", desc)
        desc = clean_excerpt(desc)
        if not title:
            continue
        out.append({"title": title, "url": link, "pub_raw": pub,
                    "excerpt": desc[:900], "image": image})
    return out


def parse_date(raw):
    if not raw:
        return None
    raw = raw.strip()
    fmts = ["%a, %d %b %Y %H:%M:%S %z", "%a, %d %b %Y %H:%M:%S %Z",
            "%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S.%f%z",
            "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%SZ"]
    for f in fmts:
        try:
            d = datetime.strptime(raw.replace("Z", "+0000") if f.endswith("Z") else raw, f)
            if d.tzinfo is None:
                d = d.replace(tzinfo=timezone.utc)
            return d.astimezone(IST)
        except ValueError:
            continue
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})", raw)
    if m:
        return datetime(*[int(x) for x in m.groups()], tzinfo=IST)
    return None


# --------------------------------------------------------------------------
# analysis
# --------------------------------------------------------------------------
FALSE_LOCAL = ["hyderabad house", "hyderabad metro phase 2 noc"]


def kw_hit(text, kw):
    """Word-boundary match so 'let' never hits 'bullet' and 'ed' never hits 'reduced'."""
    return re.search(r"(?<![a-z0-9])" + re.escape(kw.lower()) + r"(?![a-z0-9])", text) is not None


# 16 Nov: a Hyderabad outlet (Siasat, Munsif) runs wire copy from abroad, and the
# domain prior below tags EVERY story on those domains "hyderabad". Ten stories in
# the live pool were decided by that prior alone, and two of them were foreign:
#   "Saudi Aramco unsafe for investors, lost USD 100 billion..."
#   "Israel election outcome makes no difference to Tehran: Iran..."
# Both then took the guaranteed hyderabad slot and pushed a real Hyderabad story
# off the card. This regex is checked on the SUBJECT of the headline (first 6 words
# only) and ONLY after every Indian signal has already failed, so a local story
# that merely mentions a foreign place later on ("...Nepal-based gang held") keeps
# its correct region.
# "US: Republican leader Haley reaffirms..." - an uppercase country code at
# the very start of a headline is unambiguous (unlike the pronoun "us"), and
# it beats every domain prior underneath.
FOREIGN_LEAD_RE = re.compile(r"^(US|U\.S\.|UK|U\.K\.|EU|UN|UAE|NATO|WHO)\b\s*[:,-]")

FOREIGN_SUBJECT_RE = re.compile(
    r"(?<![a-z0-9])(saudi|saudi arabia|aramco|riyadh|uae|emirates|dubai|abu dhabi|"
    r"qatar|doha|kuwait|bahrain|oman|muscat|yemen|houthi|sanaa|iran|tehran|"
    r"khamenei|iraq|baghdad|syria|damascus|assad|lebanon|beirut|hezbollah|"
    r"jordan|amman|israel|israeli|gaza|jerusalem|netanyahu|hamas|palestine|"
    r"west bank|turkey|ankara|erdogan|istanbul|egypt|cairo|pakistan|pakistani|"
    r"islamabad|karachi|lahore|peshawar|quetta|imran khan|shehbaz|bangladesh|"
    r"dhaka|hasina|sri lanka|colombo|nepal|kathmandu|myanmar|yangon|afghanistan|"
    r"kabul|taliban|china|chinese|beijing|xi jinping|taiwan|taipei|hong kong|"
    r"japan|japanese|tokyo|south korea|seoul|north korea|pyongyang|russia|"
    r"russian|moscow|putin|kremlin|ukraine|kyiv|zelensky|belarus|poland|warsaw|"
    r"germany|berlin|france|french|paris|macron|britain|british|london|uk |"
    r"england|starmer|scotland|europe|european union|nato|united nations|"
    r"united states|u s |u\.s\.|usa|america|american|washington|white house|"
    r"pentagon|trump|biden|canada|ottawa|australia|canberra|sydney|new zealand|"
    r"brazil|lula|mexico|nigeria|lagos|kenya|nairobi|ethiopia|somalia|"
    r"south africa|johannesburg|pretoria|ghana|senegal|sudan|khartoum|libya|"
    r"morocco|tunisia|algeria|greece|athens|italy|rome|spain|madrid|barcelona|"
    r"netherlands|amsterdam|belgium|brussels|sweden|stockholm|norway|oslo|"
    r"denmark|copenhagen|finland|helsinki|austria|vienna|switzerland|zurich|"
    r"portugal|lisbon|ireland|dublin|"
    # 21 Nov: an Alaska quake on telanganatoday.com was tagged Telangana by
    # the domain prior because no foreign subject matched. US states and the
    # remaining large countries close that hole.
    r"alaska|california|texas|florida|hawaii|new york|chicago|los angeles|"
    r"san francisco|seattle|boston|houston|philippines|manila|indonesia|"
    r"jakarta|malaysia|kuala lumpur|singapore|thailand|bangkok|vietnam|"
    r"hanoi|cambodia|laos|mongolia|kazakhstan|uzbekistan|azerbaijan|armenia|"
    r"georgia|argentina|buenos aires|chile|santiago|colombia|bogota|"
    r"venezuela|caracas|peru|lima|cuba|havana|haiti|jamaica|zimbabwe|"
    r"uganda|tanzania|rwanda|congo|cameroon|mali|niger|chad|iceland|"
    r"hungary|budapest|czech|prague|slovakia|romania|bucharest|bulgaria|"
    r"serbia|belgrade|croatia|bosnia|albania|estonia|latvia|lithuania|"
    r"maldives|male|bhutan|thimphu|fiji|papua new guinea"
    r")(?![a-z0-9])")


def detect_region(item):
    """Region is decided from the TITLE and URL only.
    Excerpts mention Hyderabad in passing far too often (taglines, related links,
    'Get the latest updates in Hyderabad City News...') and caused false tagging."""
    title = item["title"].lower()
    if any(f in title for f in FALSE_LOCAL):
        return "india"
    url = item.get("url", "").lower()
    # 21 Nov: these matched the whole URL including the HOST, so every story
    # on telanganatoday.com was tagged telangana - "Magnitude 7.4 quake
    # triggers Alaska tsunami advisory" came through as Telangana news, and
    # siasat.com made "US: Republican leader Haley..." a Hyderabad story.
    # A local outlet's wire copy is not local news. Only the PATH counts.
    _host_end = url.find("/", url.find("//") + 2) if "//" in url else -1
    path = url[_host_end:] if _host_end != -1 else ""
    # an explicit foreign subject at the head of the headline outranks any
    # URL or domain signal below
    if FOREIGN_LEAD_RE.match(item["title"].strip()):
        return "world"
    # a Hyderabad/Telangana URL slug is a strong, reliable signal
    if any(kw_hit(path, k) for k in REGION_KEYS["hyderabad"]) or "/hyderabad" in path:
        return "hyderabad"
    if any(kw_hit(path, k) for k in REGION_KEYS["telangana"]) or "/telangana" in path:
        return "telangana"
    # now the title
    for region in ("hyderabad", "telangana", "india"):
        if any(kw_hit(title, k) for k in REGION_KEYS[region]):
            return region
    # 16 Nov: seven Indian stories were being tagged "world" because their only
    # Indian signal was in the URL slug -- /nation/, /india-news/, or a city name
    # like .../cities/Visakhapatnam/ or .../andhra-pradesh/. Normalise hyphens so
    # "andhra pradesh" can match "andhra-pradesh", then re-run the india keys over
    # the whole URL before anything is allowed to fall through to world.
    url_norm = path.replace("-", " ").replace("/", " ").replace("_", " ")
    if any(kw_hit(url_norm, k) for k in REGION_KEYS["india"]):
        return "india"
    if "/nation" in url or "india-news" in url or "national-news" in url:
        return "india"
    # URL section path is a reliable editorial signal
    if "/international/" in url or "/world/" in url:
        return "world"
    if "/national/" in url or "/india/" in url:
        return "india"
    # 16 Nov: foreign wire copy on a local domain must not inherit that domain's
    # region. Only the SUBJECT of the headline counts, so "...4 members of a
    # Nepal-based gang held" (a Hyderabad crime story) keeps its region while
    # "Saudi Aramco unsafe for investors..." and "Israel election outcome..." do
    # not steal the hyderabad slot from a real Hyderabad story.
    if FOREIGN_SUBJECT_RE.search(" ".join(title.split()[:6])):
        return "world"
    # domain priors for locally-focused outlets
    if "telanganatoday.com" in url:
        return "telangana"
    if "siasat.com" in url or "munsifdaily.com" in url:
        return "hyderabad"
    # last resort: a strict dateline, e.g. "Hyderabad: police said..." -- only at the
    # very start of the excerpt. Loose excerpt matching was picking up Siasat's
    # boilerplate tagline ("Get the latest updates in Hyderabad City News...").
    head = item.get("excerpt", "").lower()[:90]
    m = re.match(r"^(hyderabad|secunderabad|telangana|warangal|new delhi|india)\s*[:\-]", head.strip())
    if m:
        d = m.group(1)
        return {"secunderabad": "hyderabad", "warangal": "telangana",
                "new delhi": "india"}.get(d, d)
    return "world"


FIRE_METAPHOR = re.compile(r"(fires?\s+back|under\s+fire|opening\s+fire|"
                           r"opened\s+fire|fired\s+shots|ceasefire|crossfire|"
                           r"line\s+of\s+fire|fire\s+brands)")


MILITARY_RX = re.compile(
    r"\b(missile|air ?strikes?|airstrikes?|drone (?:attack|strike)s?|"
    r"shelling|shelled|bombard\w+|artillery|war ?planes?|fighter jets?|"
    r"troops|soldiers|militants?|insurgents?|rebels?|militia|ceasefire|"
    r"invasion|incursion|front ?line|air defence|air defense|"
    r"military (?:strike|operation|offensive|action|base)|war)\b", re.I)
# a conflict EVENT plus a conflict PLACE is also war ("Iran attacks on
# Kuwait") - the event word alone would drag in "heart attack" and "knife
# attack", and the place alone would drag in ordinary foreign politics.
WAR_EVENT_RX = re.compile(
    r"\b(attacks?|attacked|strikes?|struck|shelled|killed|offensive|"
    r"raids?|retaliat\w+|bombed|bombing)\b", re.I)
WAR_PLACE_RX = re.compile(
    r"\b(Ukraine|Russia|Russian|Crimea|Kyiv|Odesa|Moscow|Gaza|Israel|"
    r"Israeli|Palestin\w+|West Bank|Lebanon|Beirut|Syria|Damascus|Yemen|"
    r"Houthi|Iran|Iranian|Tehran|Iraq|Baghdad|Kuwait|Bahrain|Qatar|Qeshm|"
    r"Saudi|Riyadh|Jordan|Sudan|Khartoum|Somalia|Libya|Mali|Nigeria|"
    r"Afghanistan|Kabul|Taiwan|Myanmar|Armenia|Azerbaijan|Hamas|Hezbollah|"
    r"Al-?Qaeda|ISIS|Islamic State|NATO|Pentagon)\b", re.I)
LABOUR_RX = re.compile(
    r"\b(bandh|trade union|workers|employees|hunger strike|dharna|"
    r"rail roko|transport strike|auto strike|bus strike|rtc)\b", re.I)


# 21 Nov: these words are sport ONLY in a headline. Found in an excerpt they
# tagged a land-resurvey story and a PhD complaint as sport, because "century"
# matched "19th century" and "icc" matched the International Criminal Court.
# 21 Nov: "US judge blocks part of Trump's ICC sanctions order" was tagged
# sport because ICC is also the International Criminal Council. A legal or
# diplomatic context means the acronym is not cricket.
SPORT_ANTI = re.compile(
    r"\b(criminal court|prosecutor|sanctions?|tribunal|war crimes|"
    r"arrest warrant|genocide|indictment|judge|hague|treaty|"
    r"harassment|complaint|probe)\b", re.I)

SPORT_TITLE_ONLY = ["icc", "century", "centuries", "fifty", "sixes",
                    "boundaries", "batting", "fielding", "squad", "toss",
                    "overs", "captaincy", "selectors", "innings", "bowling"]


SPORTS_RESERVE = 14      # candidate slots held open for the sports card

# 21 Nov: these words are sport only in the company of a real sport word.
# On their own they tagged "King tides and big waves batter coastal
# California" and "Jensen Huang needs a new playbook for his second innings
# at Nvidia" as sport, and both were ranked as cricket for the sports card.
SPORT_WEAK = {"innings", "century", "centuries", "fifty", "sixes",
              "boundaries", "batting", "fielding", "squad", "toss", "overs",
              "captaincy", "selectors", "batter", "batters", "stumps",
              "run out", "duck", "pitch", "icc", "test match", "derby"}

# a match report, not a think-piece: these outrank features inside the
# sports block so the card carries results, not columns
SPORT_CRICKET_RX = re.compile(
    r"\b(cricket|Test|Tests|ODI|T20I?|IPL|BCCI|Ranji|Duleep|WPL|PSL|BBL|"
    r"SA20|ILT20|Ashes|wickets?|batsman|batsmen|bowler|bowlers|innings|"
    r"all-rounder|stumps|hat-?trick|sixes|half-century|century|"
    r"Vijay Hazare|Syed Mushtaq Ali|The Hundred|county)\b", re.I)

SPORT_RESULT_RX = re.compile(
    r"\b(beat|beats|beaten|defeat|defeats|defeated|thrash|thrashed|won|wins|"
    r"win|lose|loses|lost|held to|draw|draws|drew|stumps|declared|"
    r"hat-?trick|five-wicket|wickets?|century|centuries|fifty|fifties|"
    r"sixes|runs|not out|all out|ruled out|out of|clinch|clinches|clinched|"
    r"seals?|sealed|title|final|semi-final|qualify|qualifies|qualified|"
    r"man of the match|player of the match|record|retires?|retirement)\b",
    re.I)


def detect_categories(item):
    """Category is decided from the TITLE. Excerpt is only used to corroborate,
    never to invent a category -- this is what keeps celebrity fluff from
    being tagged as a fire or a terror story."""
    title = item["title"].lower()
    excerpt = item.get("excerpt", "").lower()[:400]
    hits = []
    _sport_keys = []
    for cat, keys in CATEGORY_RULES:
        for k in keys:
            _where = (title,) if (cat == "sports" and k in SPORT_TITLE_ONLY) \
                else (title, excerpt)
            if any(kw_hit(t, k) for t in _where):
                if cat == "sports":
                    _sport_keys.append(k)
                    continue        # collect them all, judge below
                hits.append(cat)
                break
    # one unambiguous sport word, or two weak ones together ("scores
    # century in second innings" is cricket; "second innings at Nvidia" and
    # "waves batter California" are not).
    _sport_keys = set(_sport_keys)   # the list has duplicates ("innings")
    if _sport_keys and (any(k not in SPORT_WEAK for k in _sport_keys)
                        or len(_sport_keys) >= 2):
        hits.append("sports")
    if "fire_explosion" in hits and FIRE_METAPHOR.search(title):
        hits.remove("fire_explosion")
    # a legal/diplomatic story that merely contains ICC, Test or a club name
    # is not sport - it would otherwise land on the sports card
    if "sports" in hits and SPORT_ANTI.search(title):
        hits.remove("sports")
    # 16 Nov: a MILITARY strike is not a labour strike. "Kuwait, Bahrain face
    # new Iran attacks after US strike on Qeshm Island" was tagged
    # traffic_disruption on the word "strike" and framed as a bandh, so war
    # news could never be written up correctly.
    _war_txt = title + " " + excerpt
    if MILITARY_RX.search(_war_txt) or \
            (WAR_EVENT_RX.search(_war_txt) and WAR_PLACE_RX.search(_war_txt)):
        if "international_conflict" not in hits:
            hits.append("international_conflict")
        if "traffic_disruption" in hits and not LABOUR_RX.search(_war_txt):
            hits.remove("traffic_disruption")
    return hits or ["routine"]


def detect_soft_domain(item):
    blob = (item.get("feed_url", "") + " " + item.get("url", "") + " " + item["title"]).lower()
    return any(kw_hit(blob, d) for d in SOFT_DOMAINS)


def is_blocked(item):
    title = item["title"].lower()
    if any(b in title for b in BLOCKLIST):
        return True
    if detect_soft_domain(item):
        # entertainment/lifestyle item: only survives if it reports a real incident
        if not any(kw_hit(title, v) for v in HARD_INCIDENT_VERBS):
            return True
    return False


# 16 Nov: only these countries/actors count as "important world news". Anything
# foreign that names none of them is minor world news and gets demoted in score().
WORLD_MAJOR = re.compile(
    r"(?<![a-z0-9])(united states|u\.s\.|u s |usa|america|american|washington|"
    r"white house|pentagon|trump|biden|iran|tehran|khamenei|israel|israeli|gaza|"
    r"jerusalem|netanyahu|russia|russian|moscow|putin|ukraine|kyiv|zelensky|"
    r"china|chinese|beijing|xi jinping|taiwan|hong kong|united kingdom|britain|"
    r"british|london|europe|european union|nato|un security council|united nations|"
    r"pakistan|pakistani|islamabad|japan|japanese|tokyo|south korea|north korea|"
    r"saudi|saudi arabia|riyadh|syria|iraq|afghanistan|taliban|france|french|paris|"
    r"germany|german|berlin|india|indian|modi)(?![a-z0-9])")

# a real mass-casualty incident abroad stays important even without a named power
WORLD_SEVERE_CATS = {"accident_casualty", "fire_explosion", "security_terror",
                     "disaster_weather", "infrastructure_failure",
                     "public_safety_warning"}


def region_confidence(item):
    """1.0 = region named in title/URL, 0.4 = only inferred from dateline."""
    region = item["region"]
    keys = REGION_KEYS.get(region)
    if not keys:  # world -> nothing local to confirm
        return 1.0
    title = item["title"].lower()
    url = item.get("url", "").lower()
    if any(kw_hit(url, k) for k in keys):
        return 1.0
    if any(kw_hit(title, k) for k in keys):
        return 1.0
    return 0.4


def score(item):
    region = item["region"]
    cats = item["categories"]
    s = CFG["scoring"]["region_weights"].get(region, 10)
    conf = region_confidence(item)
    item["region_confidence"] = conf
    if conf < 1.0:
        # region only inferred -> treat as weak, it may not be a local story at all
        s = CFG["scoring"]["region_weights"]["world"]
    s += max(CFG["scoring"]["category_weights"].get(c, 0) for c in cats)
    title = item["title"].lower()
    # magnitude signals
    if re.search(r"\b\d+\s?(dead|killed|died|injured|arrested)\b", title):
        s += 8
    if any(w in title for w in ["major", "massive", "fatal", "deadly", "biggest", "rare"]):
        s += 5
    if item["source_preferred"]:
        s += 6
    # freshness
    age_h = item.get("age_hours")
    if age_h is not None:
        if age_h <= 2:
            s += 10
        elif age_h <= 6:
            s += 6
        elif age_h <= 12:
            s += 2
        elif age_h > 24:
            s -= 8
    if "sports" in cats and SPORT_RESULT_RX.search(title):
        s += 14   # a result or a performance, not a column about the game
    if "sports" in cats and SPORT_CRICKET_RX.search(title):
        s += 6    # owner 21 Nov: "CRICKET MORE" - cricket leads the card
    if is_blocked(item):
        s -= 60
    # 16 Nov owner instruction: "lessen world news, only important world news like
    # US, IRAN, ISREAL". A foreign story naming no major power is minor world news
    # and sinks below every local/national story, so the card's slots go to
    # Hyderabad / Telangana / India. A mass-casualty incident abroad is exempt:
    # that is important world news by severity, not by geography.
    if region == "world" and not WORLD_MAJOR.search(title) \
            and "sports" not in cats:
        # 21 Nov owner: sport is wanted explicitly ("TEST MATCHES ARE GOING
        # ON SO YOU WILL EASILY GET SPORTS NEWS"). An India tour of New
        # Zealand is tagged region=world, so the minor-world penalty was
        # taking 24 points off every overseas Test and sinking all of it
        # below the candidate cut - which is why no sports card could ever
        # be built. The penalty exists to keep trivial foreign politics off
        # the news card; it must not apply to the sport the owner asked for.
        if not (set(cats) & WORLD_SEVERE_CATS) or \
           not re.search(r"\b\d+\s?(dead|killed|died|injured)\b", title):
            s -= CFG["scoring"].get("world_minor_penalty", 24)
    return max(0, min(100, s))


def classify(item):
    """A breaking / B important / C developing / D routine / E dup / F unverified"""
    s = item["score"]
    cats = item["categories"]
    hard = {"accident_casualty", "fire_explosion", "disaster_weather", "security_terror",
            "infrastructure_failure", "public_safety_warning", "traffic_disruption"}
    strong_region = item.get("region_confidence", 1.0) >= 1.0
    if s >= 78 and (set(cats) & hard) and strong_region:
        return "A"
    if s >= 78 and strong_region:
        return "B"
    if s >= CFG["rules"]["min_score_to_publish"]:
        return "C"
    return "D"


HEADLINE_MAP = {
    "hyderabad": "\U0001F4F0 LATEST NEWS \u2014 HYDERABAD",
    "telangana": "\U0001F4F0 LATEST NEWS \u2014 TELANGANA",
    "india": "\U0001F4F0 LATEST NEWS \u2014 INDIA",
    "world": "\U0001F30D LATEST \u2014 WORLD",
}


def norm_title(t):
    t = t.lower()
    t = re.sub(r"[^a-z0-9\s]", " ", t)
    return " ".join(t.split())


def jaccard(a, b):
    sa, sb = set(norm_title(a).split()), set(norm_title(b).split())
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


# --------------------------------------------------------------------------
# state
# --------------------------------------------------------------------------
def load_published():
    p = os.path.join(STATE, "published.json")
    if os.path.exists(p):
        return json.load(open(p, encoding="utf-8"))
    return []


def load_seen():
    p = os.path.join(STATE, "seen.json")
    if os.path.exists(p):
        return json.load(open(p, encoding="utf-8"))
    return {}


def save_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)


def duplicate_of(item, published, thresh):
    for rec in published:
        if jaccard(item["title"], rec.get("headline", "")) >= thresh:
            return rec
        if rec.get("url") and item["url"] and rec["url"].split("?")[0] == item["url"].split("?")[0]:
            return rec
    return None


# --------------------------------------------------------------------------
def run_cycle(max_age_hours, limit):
    now = datetime.now(IST)
    published = load_published()
    seen = load_seen()
    thresh = CFG["rules"]["duplicate_similarity_threshold"]

    items, errors = [], []
    for feed in CFG["feeds"]:
        for url in feed["urls"]:
            try:
                parsed = parse_rss(fetch(url))
            except Exception as e:
                errors.append(f"{feed['name']} {url}: {type(e).__name__} {e}")
                continue
            for it in parsed:
                d = parse_date(it["pub_raw"])
                it["published_at"] = d.isoformat() if d else None
                it["age_hours"] = round((now - d).total_seconds() / 3600, 2) if d else None
                if feed.get("strip_title_suffix"):
                    it["title"] = re.sub(r"\s+-\s+[^-]{2,40}$", "",
                                         it.get("title") or "").strip()
                it["source"] = feed["name"]
                it["source_key"] = feed["source_key"]
                it["source_preferred"] = feed["preferred"]
                it["feed_url"] = url
                items.append(it)
            log(f"[ok] {feed['name']}: {len(parsed)} items from {url}")

    # de-dup identical URLs across feeds (keep preferred source copy)
    by_url = {}
    for it in items:
        key = it["url"].split("?")[0] if it["url"] else it["title"]
        prev = by_url.get(key)
        if prev is None or (it["source_preferred"] and not prev["source_preferred"]):
            by_url[key] = it
    items = list(by_url.values())

    # freshness window
    fresh = []
    for it in items:
        if it["age_hours"] is None:
            continue
        if 0 <= it["age_hours"] <= max_age_hours:
            fresh.append(it)
    log(f"[fresh] {len(fresh)}/{len(items)} items within {max_age_hours}h")

    analysed = []
    for it in fresh:
        it["region"] = detect_region(it)
        it["categories"] = detect_categories(it)
        it["score"] = score(it)
        it["class"] = classify(it)
        dup = duplicate_of(it, published, thresh)
        if dup:
            it["class"] = "E"
            it["duplicate_of"] = dup.get("headline")
            it["score"] = 0
        analysed.append(it)

    analysed.sort(key=lambda x: (-x["score"], x["age_hours"]))

    # cluster near-identical candidates so one event does not appear 4 times
    queue, clusters = [], []
    for it in analysed:
        if it["class"] == "E":
            continue
        match = next((c for c in clusters if jaccard(it["title"], c[0]["title"]) >= 0.55), None)
        if match:
            match.append(it)
            it.setdefault("corroborating_sources", [])
            match[0].setdefault("corroborating_sources", [])
            if it["source"] not in [match[0]["source"]] and it["source"] not in match[0]["corroborating_sources"]:
                match[0]["corroborating_sources"].append(it["source"])
            continue
        clusters.append([it])

    for c in clusters:
        head = c[0]
        head["corroboration"] = [x["source"] for x in c[1:]]
        queue.append(head)

    # 21 Nov owner: the sports card needs 3-5 stories every cycle. Sport
    # scores below hard local news by design, so a pure score cut left 2 of
    # 98 sports stories in the pool and the card could never be built. Keep
    # a reserved block of the best sport, trimming the weakest tail of the
    # general pool - the top-ranked news is never touched.
    _cap = queue[:limit]
    _have = sum(1 for q in _cap if "sports" in (q.get("categories") or []))
    _need = max(0, SPORTS_RESERVE - _have)
    if _need:
        _extra = [q for q in queue[limit:]
                  if "sports" in (q.get("categories") or [])][:_need]
        if _extra:
            _cap = _cap[:max(0, limit - len(_extra))] + _extra
            log(f"[queue] reserved {len(_extra)} sports slots for the "
                f"sports card")
    queue = _cap

    cycle = {
        "cycle_id": now.strftime("%Y%m%d-%H%M"),
        "generated_at": now.isoformat(),
        "feeds_ok": len(CFG["feeds"]) - len(set(e.split(" ")[0] for e in errors)),
        "errors": errors,
        "counts": {
            "fetched": len(items),
            "fresh": len(fresh),
            "candidates": len(queue),
            "duplicates_suppressed": sum(1 for i in analysed if i["class"] == "E"),
        },
        "candidates": [
            {
                "rank": n + 1,
                "class": c["class"],
                "score": c["score"],
                "region": c["region"],
                "region_confidence": c.get("region_confidence", 1.0),
                "suggested_headline": HEADLINE_MAP[c["region"]],
                "title": c["title"],
                "url": c["url"],
                "source": c["source"],
                "source_preferred": c["source_preferred"],
                "published_at": c["published_at"],
                "age_hours": c["age_hours"],
                "categories": c["categories"],
                "excerpt": c["excerpt"][:500],
                "corroboration": c.get("corroboration", []),
                # 6 Oct (owner: "add photos to the card"): carry the feed's
                # artwork through to the candidate so build_digest can put the
                # story's own picture on the card. Without this the image is
                # parsed and then dropped here.
                "image": (c.get("image") or "").strip(),
            }
            for n, c in enumerate(queue)
        ],
    }
    save_json(os.path.join(STATE, "candidates.json"), cycle)
    save_json(os.path.join(STATE, "seen.json"), seen)
    log(f"[queue] {len(queue)} candidates written to state/candidates.json")
    return cycle


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=CFG["rules"]["max_post_age_hours"])
    ap.add_argument("--limit", type=int, default=14)
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()
    cycle = run_cycle(a.hours, a.limit)
    if a.quiet:
        return
    print(f"\nCYCLE {cycle['cycle_id']}  |  fetched {cycle['counts']['fetched']}  "
          f"fresh {cycle['counts']['fresh']}  dups suppressed {cycle['counts']['duplicates_suppressed']}\n")
    for c in cycle["candidates"]:
        flag = {"A": "PUBLISH", "B": "publish", "C": "maybe", "D": "skip",
                "E": "DUP", "F": "unverified"}[c["class"]]
        star = "*" if c["source_preferred"] else " "
        print(f"{c['rank']:>2}. [{c['class']}={flag}{star}] {c['score']:>3}  "
              f"{c['region']:<9}{'~' if c.get('region_confidence',1)<1 else ' '} {c['title'][:80]}")
        print(f"      {c['source']} | {c['age_hours']}h ago | {', '.join(c['categories'][:3])}")
        if c["corroboration"]:
            print(f"      also reported by: {', '.join(c['corroboration'])}")
    if cycle["errors"]:
        print("\nFeed errors:")
        for e in cycle["errors"]:
            print("  -", e)


if __name__ == "__main__":
    main()
