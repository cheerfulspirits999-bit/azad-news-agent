import json
import re
import os
MT_VERB_UR = {"\u06c1\u06d2","\u06c1\u06cc\u06ba","\u06af\u0627",
 "\u06af\u06cc","\u06af\u06cc\u0627","\u06af\u0626\u06cc","\u06af\u0626\u06d2",
 "\u06c1\u0648\u0627","\u06c1\u0648\u0626\u06cc","\u06c1\u0648","\u06a9\u06cc\u0627",
 "\u06a9\u0631","\u062f\u06cc\u0627","\u062f\u06cc","\u0644\u06cc\u0627",
 "\u0631\u06c1\u0627","\u0631\u06c1\u06cc","\u062a\u06be\u0627",
 "\u062a\u06be\u06cc","\u0686\u06a9\u0627","\u0686\u06a9\u06cc",
 "\u062c\u0627\u0626\u06d2","\u062c\u0627\u0626\u06cc\u06af\u06cc",
 "\u0645\u06cc\u0644\u06cc","\u0645\u06cc\u0644","\u0645\u0627\u0631\u0627",
 "\u0632\u062e\u0645\u06cc","\u06c1\u0644\u0627\u06a9","\u06af\u0631\u0641\u062a\u0627\u0631",
 "\u0628\u06be\u06cc\u062c","\u062c\u0627\u0631\u06cc"}


AWAIT_EN = "More details are awaited."
AWAIT_UR = "Mazeed details ka intezar hai."

MONEY = re.compile(r"(?:Rs|₹)\s?\d[\d,.]*\s?(?:lakh|crore|thousand|per km|km)?", re.I)

WORD_NUM = {"one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
            "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10"}
HELD_VERBS = (r"(?:killed|dead|died|injured|missing|rescued|detained|arrested|"
              r"held|booked|nabbed)")
PEOPLE_COUNT = [
    re.compile(r"(\d[\d,]{0,6})\s+(?:people|persons|workers|students|protesters|"
               r"drivers|pilgrims|tourists|men|women|peddlers|smugglers|accused)"
               r"\s+(?:were\s+)?(killed|dead|injured|hospitalised|missing|"
               r"rescued|detained|arrested|held|booked|nabbed)", re.I),
    re.compile(r"(\d[\d,]{0,6})\s+(?:[\w\-]+\s+){0,3}?" + HELD_VERBS, re.I),
    re.compile(r"(?::|^|\s)(" + HELD_VERBS + r")[:\s]+(\d[\d,]{0,6})", re.I),
    re.compile(r"^(one|two|three|four|five|six|seven|eight|nine|ten)\s+"
               r"(?:[\w\-]+\s+){0,4}?" + HELD_VERBS, re.I),
]
VEHICLE_COUNT = re.compile(r"(\d[\d,]{0,6})\s+(cabs|taxis|vehicles|buses|autos|"
                           r"drivers|workers)", re.I)

POLICE_ORGS = [
    r"((?:Hyderabad|Telangana|Cyberabad|Rachakonda|City|State|Delhi|Mumbai)\s+"
    r"(?:Traffic\s+|Counter\s+)?Police)",
    r"\b(NIA|CBI|ED|ACB|EAGLE\s+Force|Counter\s+Intelligence|Enforcement\s+"
    r"Directorate|Customs|Anti-Corruption\s+Bureau)\b",
]
UNION_ORGS = [
    r"\b(TGPWU|TADF|GHMC|HYDRAA|TG\s?SAFE|FSSAI|IMD|NHAI|KNRUHS|HMWSSB)\b",
    r"\b([A-Z][A-Za-z&]+(?:\s+[A-Za-z&]+){0,4}\s+(?:Union|Forum|Sangham|Samithi|"
    r"Association|Sena))\b",
]
COURTS = re.compile(r"(Supreme\s+Court|[A-Za-z]+\s+High\s+Court|NIA\s+Court|"
                    r"Sessions\s+Court|High\s+Court| tribunal)", re.I)
GOVT = re.compile(r"(Telangana\s+Government|State\s+Government|Central\s+Government|"
                  r"Union\s+Government|Cabinet|Telangana\s+Assembly|Assembly|"
                  r"Government)", re.I)
VENUE = re.compile(r"\b(international airport|airport|hospital|school|college|mall|"
                   r"market|bridge|flyover|temple|station|godown|factory|apartment|"
                   r"building|hotel|restaurant|bakery|spa|lake|reservoir|canal|"
                   r"expressway|highway|junction)\b", re.I)
PLACE = re.compile(r"\b(Hyderabad|Secunderabad|Telangana|Warangal|Karimnagar|"
                   r"Nizamabad|Khammam|Nalgonda|Mahbubnagar|Adilabad|Siddipet|"
                   r"Sangareddy|Vikarabad|Mancherial|Jagtial|Sircilla|Gadwal|"
                   r"Shamshabad|Medchal|Nepal|Delhi|Mumbai|Chennai|Bengaluru|"
                   r"Kerala|Punjab|Kashmir|J&K)\b", re.I)

ISSUE_MAP = [  # (keyword, roman urdu) - word-bounded both sides; compounds first
    ("arms theft", "asla chori"), ("gold smuggling", "gold smuggling"),
    ("drug racket", "mandiyat racket"), ("cyber fraud", "cyber dhokadhadi"),
    ("fares", "kiraaye (fares)"), ("fare", "kiraaye (fares)"),
    ("wages", "majdoori"), ("salaries", "tankhwa"), ("dues", "baqaya jira"),
    ("water", "paani"), ("power", "bijli"), ("electricity", "bijli"),
    ("land", "zameen"), ("jobs", "naukriyan"), ("recruitment", "bharti"),
    ("reservation", "reservation"), ("prices", "qeemat"),
    ("rain", "baarish"), ("floods", "silab"), ("fire", "aag"),
    ("theft", "chori"), ("scam", "ghotala"), ("fraud", "dhokadhadi"),
    ("murder", "qatl"), ("rape", "rape"), ("drugs", "mandiyat"),
    ("ganja", "ganja"), ("smuggling", "smuggling"), ("arms", "asla"),
    ("weapons", "asla"), ("licence", "licence"), ("license", "licence"),
    ("ban", "pabandi"), ("pollution", "aloodgi"),
    ("compensation", "muawza"), ("pension", "pension"), ("fees", "fees"),
    ("elections", "elections"), ("survey", "survey"),
    ("encroachments", "encroachment"), ("traffic", "traffic"),
]
CAUSE_MAP = [("short circuit", "short circuit"), ("gas leak", "gas leak"),
             ("cylinder", "cylinder phatne"), ("electrical", "bijli ke tale")]
EVENT_MAP = [("bus", "bus haadse"), ("train", "train haadse"), ("boat", "kashti"),
             ("building", "imarat girne"), ("collapse", "imarat girne"),
             ("electrocution", "current lagne"), ("drown", "doobne"),
             ("fire", "aag"), ("crash", "haadse"), ("accident", "haadse")]
ORDER_MAP = [("non-bailable warrant", "non-bailable warrant"), ("warrant", "warrant"),
             ("bail", "zamanat"), ("stay", "rok"), ("notice", "notice"),
             ("sentenced", "saza"), ("convicted", "saza"), ("fine", "jurmana"),
             ("ban", "pabandi")]


# --------------------------------------------------------------------------
DATELINE = re.compile(r"(?:^|\s)(Hyderabad|Secunderabad|Telangana|New Delhi|Delhi|"
                      r"Mumbai|Bengaluru|Chennai|Amaravati|Vijayawada|Warangal|"
                      r"Khammam|Nizamabad|Karimnagar|Shamshabad)\s*:\s*", re.I)


def _dedateline(t):
    return DATELINE.sub(" ", t or "")


def _m(rx, text, default=None, group=1):
    m = rx.search(text or "")
    if not m:
        return default
    g = m.group(group) if group <= len(m.groups()) else None
    return (g or default)


def _first_group(rx, text, default=None):
    """First non-None group of a multi-alternation match."""
    m = rx.search(text or "")
    if not m:
        return default
    return next((g for g in m.groups() if g), default)


def _strip_money(text):
    return MONEY.sub(" ", text or "")


DEAD_ADJ = re.compile(
    r"\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|"
    r"\d[\d,]{0,6})\s*(?:people?|persons?|passengers?|pilgrims?|workers?|"
    r"men|women|children|youths?)?\s*(?:killed|dead|died)\b", re.I)
DEAD_AFTER = re.compile(r"\b(?:killed|dead|died)\s*[:\-]?\s*"
                        r"(one|two|three|four|five|six|seven|eight|nine|ten|"
                        r"\d[\d,]{0,6})", re.I)


ARREST_HOLD = (r"(?:arrested|held|detained|nabbed|apprehended|booked|"
               r"taken into custody|remanded)")
ARREST_WHO = (r"(?:members?|persons?|people|men|women|accused|suspects?|"
              r"youths?|individuals?|workers?|smugglers?|militants?|"
              r"students?|officials?|activists?|miscreants?)")
# "arrested four members of a gang" / "4 members of a gang held"
ARREST_N_A = re.compile(ARREST_HOLD + r"\s+(\w+)\s+" + ARREST_WHO, re.I)
ARREST_N_B = re.compile(r"\b(\w+)\s+" + ARREST_WHO +
                        r"\b[^.;]{0,45}?\b(?:were\s+|was\s+|have been\s+|"
                        r"has been\s+)?" + ARREST_HOLD, re.I)


def _arrest_count(text):
    """How many people were ARRESTED - never how many were killed.

    21 Nov: the police frame read its number from _people_count(), which is a
    DEATH-TOLL counter. On "Ex-IPS officer wife's murder: 4 members of
    Nepal-based gang held" it found no toll, fell back to a hardcoded "one"
    and published "arrested one accused" when four were held. On a story that
    did mention a toll it would have published the victim count as the number
    of arrests. Counts now come from words next to the arrest itself.
    """
    t = _strip_money(_dedateline(text or ""))
    for rx in (ARREST_N_A, ARREST_N_B):
        m = rx.search(t)
        if not m:
            continue
        v = m.group(1).strip(" ,.").lower()
        if v in WORD_NUM:
            return str(WORD_NUM[v])
        if re.fullmatch(r"\d[\d,]{0,5}", v) and v != "0":
            return v
    return None


def _people_count(text):
    """Death toll ONLY from a number adjacent to killed/dead/died.
    Never from an injured/rescued count (that caused a 50-dead error)."""
    t = _strip_money(_dedateline(text))
    for rx in (DEAD_ADJ, DEAD_AFTER):
        m = rx.search(t)
        if not m:
            continue
        v = m.group(1).strip(" ,.")
        if v.lower() in WORD_NUM:
            return WORD_NUM[v.lower()]
        if re.fullmatch(r"\d[\d,]{0,6}", v) and v != "0":
            return v
    return None


def _issue(text):
    low = re.sub(r"[^a-z\s]", " ", (text or "").lower())
    low = " " + " ".join(low.split()) + " "
    for k, ur in ISSUE_MAP:
        if f" {k} " in low:
            return k, ur
    return None, None


def _case_phrase(title):
    """Case topic from the TITLE only, never from excerpt glue."""
    m = re.search(r"(?:in|over|amid|in connection with)\s+(?:the\s+|alleged\s+)?"
                  r"((?:[A-Z][A-Za-z]+\s+)?[a-z][a-z\s\-]{2,38}?"
                  r"(?:case|scam|fraud|theft|murder|rape|death|fire|blast|"
                  r"incident|riot))", title or "")
    if m:
        phrase = re.sub(r"\s+", " ", m.group(1)).strip()
        return phrase, (_issue(phrase.lower())[1] or phrase)
    k, ur = _issue(title)
    if k:
        return k, ur
    return None, None


def _sanitize(bullets):
    out = []
    for b in bullets:
        b = re.sub(r"\s+", " ", (b or "").strip())
        if not b or len(b) < 12 or len(b) > 200:
            return None
        if re.search(r"\bNone\b|\bnan\b|\{|\}|\bXX\b", b):
            return None
        if re.search(r"^(Hyderabad|Secunderabad|Telangana|Delhi|New Delhi|Mumbai|"
                     r"Chennai|Bengaluru)\s*:", b):
            return None
        if re.search(r"\bon (Saturday|Sunday|Monday|Tuesday|Wednesday|Thursday|"
                     r"Friday)\b.*\bofficials said\b.*\bofficials said\b", b):
            return None
        if not b.endswith("."):
            b += "."
        out.append(b)
    # 21 Nov: a two-bullet floor here is what forced every frame to pad
    # itself with "More details are awaited." just to survive. One real
    # sentence is allowed through; build()'s `subst` gate still demands two
    # substantive bullets for everything except a complete one-line report
    # (sport, war, a long political statement).
    return out if 1 <= len(out) <= 5 else None


# --------------------------------------------------------------------------
STRIKE_ACTOR = re.compile(
    r"\b((?:[A-Z][A-Za-z&.]*\s+){0,3}"
    r"(?:students?|doctors?|nurses?|employees?|workers?|drivers?|staff|"
    r"teachers?|farmers?|lawyers?|residents?|traders?|conductors?|"
    r"mechanics?|labourers?|labors?|union|unions|sangham|samithi|"
    r"association|forum))\b")


def _strike_actor(title, excerpt):
    """WHO is striking. 21 Nov owner: a card said "The union has begun a
    strike" when the story was "MBBS students of Karimnagar GMC on strike".
    Inventing an actor is wrong news. If the text does not name one, refuse.
    """
    org = _first_group(re.compile("|".join(UNION_ORGS)), title + " " + excerpt)
    if org:
        return org
    for src in (title, excerpt):
        m = STRIKE_ACTOR.search(src or "")
        if m:
            actor = re.sub(r"\s+", " ", m.group(1)).strip()
            # keep the qualifier that identifies them ("MBBS students")
            return actor
    return None


REASON_RX = re.compile(
    r"\b(demanding|seeking|protesting|over|against)\s+"
    r"((?:the\s+)?[a-z][^.,;:]{5,58})", re.I)
NO_X_RX = re.compile(r"^No\s+([a-z][^,.;]{3,40})\s*,")


def _strike_reason(title, excerpt):
    """WHY they are striking, in the SOURCE'S OWN WORDS - never invented.

    Returns (english, roman_urdu) or (None, None). The excerpt is searched
    first because it carries the demand ("demanding permanent hostels").
    """
    for src in (excerpt, title):
        m = REASON_RX.search(src or "")
        if m:
            verb = m.group(1).lower()
            why = re.sub(r"\s+", " ", m.group(2)).strip().lower()
            why = re.sub(r"\s+(?:and|but|while|as|is|are|was|were)$", "", why)
            if len(why) < 6:
                continue
            if verb in ("demanding", "seeking"):
                return (f"They are {verb} {why}.",
                        f"Woh {why} ka mutalba kar rahe hain.")
            return (f"The strike is over {why}.",
                    f"Yeh strike {why} ke masle par hai.")
    m = NO_X_RX.match(title or "")
    if m:
        x = m.group(1).strip().lower()
        return (f"They said there are no {x}.",
                f"Un ke mutabiq {x} nahi hain.")
    return (None, None)


def _frame_strike(c):
    title, excerpt = c["title"], _dedateline(c["excerpt"])
    if not re.search(r"\b(strike|strikes|bandh|boycott|halt|halted|off the road|"
                     r"go off road)\b", title, re.I):
        return None
    text = title + " " + excerpt
    actor = _strike_actor(title, excerpt)
    if not actor:
        return None            # no named actor -> no post
    place = _m(PLACE, title) or _m(PLACE, excerpt)
    venue = _m(VENUE, title)
    loc = " ".join(x for x in (place, venue) if x)
    if not loc:
        return None            # no place -> no post
    veh = _m(VEHICLE_COUNT, _strip_money(text))
    issue_en, issue_ur = _issue(text)

    # Only claim a service is disrupted when the TEXT says so. The Karimnagar
    # story said "No hostels or buses" - the students lacked buses, the strike
    # did not stop them - and the card wrongly reported "affecting bus services".
    hit = re.search(r"\b(cab|taxi|auto|bus|delivery|metro|train|flight)\w*\s+"
                    r"(?:services\s+)?(?:were\s+|was\s+|are\s+|is\s+)?"
                    r"(?:hit|affected|disrupted|suspended|cancelled|halted|"
                    r"stopped|off the road)", text, re.I)
    if hit:
        service = hit.group(1).lower()
        en = [f"{actor} have begun a strike in {loc}, and {service} services "
              f"were affected."]
        ur = [f"{actor} ne {loc} mein strike shuru ki hai, jis se {service} "
              f"services mutasir huin."]
    else:
        en = [f"{actor} have begun a strike in {loc}."]
        ur = [f"{actor} ne {loc} mein strike shuru ki hai."]

    fare = re.search(r"Rs\s?([\d,]+)(?:\s?to\s?Rs\s?([\d,]+))?\s+per\s+km",
                     text, re.I)
    notified = re.search(r"(?:notified|prescribes|fixed|must receive|must get|"
                         r"fare of)\s+Rs\s?([\d,]+)\s+per\s+km", text, re.I)
    if fare and notified and notified.group(1) != fare.group(1):
        paid = f"Rs {fare.group(1)}" + (f"-{fare.group(2)}" if fare.group(2) else "")
        en.append(f"Drivers receive {paid} per km against the notified "
                  f"Rs {notified.group(1)} per km, the union said.")
        ur.append(f"Union ke mutabiq drivers ko notified Rs {notified.group(1)} "
                  f"per km ke muqable {paid} per km mil rahe hain.")
    elif veh and issue_en:
        en.append(f"{veh} stayed off the road over {issue_en}.")
        ur.append(f"{issue_ur} ke masle par {veh} sadak par nahi utre.")
    elif issue_en:
        en.append(f"The strike is over {issue_en}.")
        ur.append(f"Yeh strike {issue_ur} ke masle par hai.")
    else:
        why_en, why_ur = _strike_reason(title, excerpt)
        if why_en:
            en.append(why_en)
            ur.append(why_ur)
    # NOTE: no "asked the government for talks and a written resolution" line.
    # 21 Nov owner deleted a card carrying it: nothing in the source said it.
    en.append(AWAIT_EN)
    ur.append(AWAIT_UR)
    return en, ur


def _frame_casualty(c):
    text = c["title"] + " " + _dedateline(c["excerpt"])
    n = _people_count(text)
    if not n:
        return None
    verb_m = re.search(r"(killed|dead|died|injured|missing|rescued)", text, re.I)
    verb = verb_m.group(1).lower()
    # 20 Nov owner: "6 people died in a building incident at the area" - the
    # frame had thrown away a perfectly concrete headline ("6 dead, including
    # child, after suspected gas explosion levels building in Georgia") and
    # replaced it with a placeholder. No place, no bullet.
    place = _m(PLACE, c["title"]) or _m(PLACE, c["excerpt"])
    if not place:
        return None
    # 21 Nov owner ("give proper details"): say what actually happened -
    # "a bus crash", "a fire" - not the filler noun "a crash incident".
    EVENT_EN = {"bus": "a bus accident", "train": "a train accident",
                "boat": "a boat accident", "building": "a building collapse",
                "collapse": "a building collapse",
                "electrocution": "an electrocution",
                "drown": "a drowning", "fire": "a fire",
                "crash": "a road crash", "accident": "an accident"}
    event_en, event_ur = "an incident", "haadse"
    for k, ur in EVENT_MAP:
        if re.search(r"\b" + k + r"\w*", text, re.I):
            event_en, event_ur = EVENT_EN.get(k, f"a {k}"), ur
            break
    died = verb in ("killed", "dead", "died")
    if n == "1":
        en1 = (f"1 person {'died' if died else 'was ' + verb} in "
               f"{event_en} in {place}, reports said.")
        ur1 = (f"Reports ke mutabiq {place} mein {event_ur} mein ek shakhs "
               + ("ki maut ho gayi." if died else f"{verb} hai."))
    else:
        en1 = (f"{n} people {'died' if died else 'were ' + verb} in "
               f"{event_en} in {place}, reports said.")
        ur1 = (f"Reports ke mutabiq {place} mein {event_ur} mein {n} log "
               + ("mare gaye." if died else f"{verb} hain."))
    n2 = None
    if died:
        m2 = re.search(r"(\d[\d,]{0,6})\s+(?:people|persons)?\s*(?:were\s+)?injured",
                       _strip_money(text), re.I)
        n2 = m2.group(1).strip(" ,.") if m2 else None
    if n2:
        en2, ur2 = (f"{n2} people were injured, officials said.",
                    f"Officials ke mutabiq {n2} log zakhmi hain.")
    elif re.search(r"rescue", text, re.I):
        en2, ur2 = ("Officials said rescue and relief work is underway.",
                    "Officials ne kaha ke rescue aur relief ka kaam jaari hai.")
    else:
        # 21 Nov: an investigation nobody reported is not news. Stay silent.
        return [en1, AWAIT_EN], [ur1, AWAIT_UR]
    return [en1, en2, AWAIT_EN], [ur1, ur2, AWAIT_UR]


FILLER_EN = {AWAIT_EN, "More updates on this development will follow."}
LOC_RX = re.compile(r"\b(?:in|at|near)\s+[A-Z][A-Za-z]{2,}(?:\s[A-Z][A-Za-z]+)?")


def _has_loc(text):
    return bool(_m(PLACE, text) or LOC_RX.search(text))


def _frame_fire(c):
    text = c["title"] + " " + _dedateline(c["excerpt"])
    venue = _m(VENUE, text)
    place = _m(PLACE, c["title"]) or _m(PLACE, c["excerpt"])
    if not place:
        mloc = LOC_RX.search(c["title"]) or LOC_RX.search(_dedateline(c["excerpt"]))
        if mloc:
            place = mloc.group(0).split(None, 1)[1].strip()
    if not place and not venue:
        return None  # never publish a fire without a location
    loc = " ".join(x for x in (place, venue) if x)
    # 21 Nov: "Fire broke out at ..." asserted a word the story never used.
    _toll = _conflict_toll(text)
    if _toll:
        en1 = f"A fire at {loc} killed at least {_toll} people."
        ur1 = f"{loc} mein aag se kam az kam {_toll} afraad halak ho gaye."
    else:
        en1 = f"A fire was reported at {loc}."
        ur1 = f"{loc} mein aag lagne ki ittila hai."
    cause = next((ur for k, ur in CAUSE_MAP if re.search(r"\b" + k, text, re.I)), None)
    if cause:
        en2, ur2 = (f"Reports suggest the fire started due to {cause}.",
                    f"Pehli reports ke mutabiq {cause} ki wajah se aag lagi.")
    else:
        en2 = ur2 = None
    out_en, out_ur = [en1], [ur1]
    if en2:
        out_en.append(en2)
        out_ur.append(ur2)
    _hurt = re.search(r"(\d{1,4})\s+(?:others?\s+)?(?:were\s+)?"
                      r"(?:injured|wounded|hurt)|(?:injur\w+|wound\w+)\s+"
                      r"(\d{1,4})", _strip_money(text), re.I)
    if _hurt:
        _j = _hurt.group(1) or _hurt.group(2)
        out_en.append(f"{_j} people were injured, officials said.")
        out_ur.append(f"Officials ke mutabiq {_j} afraad zakhmi hue.")
    elif re.search(r"\b(control|extinguish|doused)", text, re.I):
        out_en.append("The fire was brought under control, officials said.")
        out_ur.append("Officials ke mutabiq aag par qaboo pa liya gaya.")
    out_en.append(AWAIT_EN)
    out_ur.append(AWAIT_UR)
    return out_en, out_ur


def _frame_police(c):
    title, excerpt = c["title"], _dedateline(c["excerpt"])
    if not re.search(r"\b(arrest|arrests|arrested|detain|detained|apprehend|"
                     r"apprehended|busts|busted|seize|seized|raids|held|booked)\b",
                     title, re.I):
        return None
    text = title + " " + excerpt
    actor = _first_group(re.compile("|".join(POLICE_ORGS), re.I), text) or "Police"
    detained = bool(re.search(r"\bdetain", title, re.I))
    n = _people_count(text) or _m(VEHICLE_COUNT, _strip_money(text))
    case_en, case_ur = _case_phrase(title)
    if case_en is None:
        case_en, case_ur = "a case", "ek case"
    if isinstance(case_en, tuple):
        case_en, case_ur = case_en
    if detained:
        near = re.search(r"near\s+([A-Z][A-Za-z]+(?:\s[A-Z][A-Za-z]+){0,2})", title)
        place = near.group(1) if near else (_m(PLACE, title) or _m(PLACE, excerpt)
                                            or "")
        if not place:
            return None  # no real place: refuse rather than say "the area"
        en1 = f"{n or 'Several'} protesters were detained near {place}, police said."
        ur1 = f"Police ke mutabiq {place} ke qareeb {n or 'kai'} pradarshankartaon ko hirasat mein liya gaya."
    else:
        # 21 Nov: "Police arrested one accused in connection with a case."
        # went out on a FOOD SAFETY RAID story. No arrest, no accused, no
        # case. An arrest is only reported when the story reports one.
        if not re.search(r"\b(arrest|arrested|held|nabbed|apprehended|"
                         r"detained|taken into custody|booked)\b", text, re.I):
            return None
        _wrx = re.compile(r"(?:arrested|held|apprehended)\s+with\s+"
                          r"([^;,:]{4,70}?)(?:\.\s|[;,]|$)", re.I)
        _withx = _wrx.search(title) or _wrx.search(excerpt)
        if case_en == "a case" and not n and not _withx:
            # Named person + place is still a complete, sourced report:
            # "Kannada writer Ravi Hanj arrested at Kochi airport" ->
            # "Ravi Hanj was arrested at Kochi airport, police said."
            _nm = re.search(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2})\s+"
                            r"(?:was\s+|were\s+)?(?:arrested|held|detained|"
                            r"booked|nabbed)\b", title)
            _pl2 = _m(PLACE, title) or _m(PLACE, excerpt)
            if _nm and _pl2:
                return ([f"{_nm.group(1)} was arrested at {_pl2}, police said.",
                         AWAIT_EN],
                        [f"Police ke mutabiq {_nm.group(1)} ko {_pl2} se "
                         f"giraftaar kiya gaya.", AWAIT_UR])
            return None        # nothing specific to say about the arrest
        if case_en == "a case" and _withx:
            # "Passenger Held with Live Ammunition at RGIA"
            _it = re.sub(r"\s+", " ", _withx.group(1)).strip().rstrip(",; .")
            _pl = _m(PLACE, title) or _m(PLACE, excerpt) or ""
            _at = f" at {_pl}" if _pl and _pl.lower() not in _it.lower() else ""
            return ([f"A person was held with {_it}{_at}, police said.",
                     AWAIT_EN],
                    [f"Police ke mutabiq ek shakhs ko {_it} ke saath{_at} "
                     f"giraftaar kiya gaya.", AWAIT_UR])
        _an = _arrest_count(text)
        if not _an:
            return None       # unknown number of arrests: say nothing, not "one"
        count_en = f"{_an} accused" if _an != "1" else "one accused"
        count_ur = f"{_an} mulzameen" if _an != "1" else "ek mulzim"
        en1 = f"{actor} arrested {count_en} in connection with {case_en}."
        ur1 = f"{actor} ne {case_ur} ke silsile mein {count_ur} ko giraftaar kar liya."
    # seizure details come from the BODY only - the headline's own "seized"
    # would otherwise swallow the next sentence as if it were the haul
    m_seiz = re.search(r"seized\s+([^;,:]{4,60}?)(?:\s+and\b|\s+arrested|"
                       r"\s+along|\s+in\b|\s+from\b|\s+during\b|\.\s|"
                       r"[;,]|$)", excerpt, re.I)
    if not m_seiz:
        m_seiz = re.search(r"seized\s+([^;,:]{4,60}?\d[^;,:]{0,40}?"
                           r"(?:kg|gm|litre|grams|packets|phones|cash|gold|lbs|"
                           r"kg\.|lakh|crore))", excerpt, re.I)
    m_with = None
    if not m_seiz:
        m_with = re.search(r"(?:arrested|held|apprehended)\s+with\s+"
                           r"([^;,:]{4,70}?)(?:\.\s|[;,]|$)", excerpt, re.I) or \
                 re.search(r"(?:arrested|held|apprehended)\s+with\s+"
                           r"([^;,:]{4,70}?)(?:\.\s|[;,]|$)", title, re.I)
    if m_seiz and not detained and len(
            re.sub(r"\s+", " ", m_seiz.group(1)).strip().rstrip(",; .")) >= 4:
        seized = re.sub(r"\s+", " ", m_seiz.group(1)).strip().rstrip(",; .")
        if len(seized) < 4:
            m_seiz = None
        en2 = f"Police seized {seized} during the operation, officials said."
        ur2 = f"Officials ke mutabiq police ne operation ke dauran {seized} zabt kiya."
    elif m_with and not detained:
        withs = re.sub(r"\s+", " ", m_with.group(1)).strip().rstrip(",; .")
        en2 = f"The accused were held with {withs}, officials said."
        ur2 = f"Officials ke mutabiq mulzameen ko {withs} ke saath giraftaar kiya gaya."
    else:
        # 21 Nov: "Police said the investigation is underway" attributes a
        # statement nobody made. Say nothing rather than invent it.
        return [en1, AWAIT_EN], [ur1, AWAIT_UR]
    return [en1, en2, AWAIT_EN], [ur1, ur2, AWAIT_UR]


def _frame_court(c):
    title, text = c["title"], c["title"] + " " + _dedateline(c["excerpt"])
    # 21 Nov: "Supreme Court issued ban against Decide." was emitted for
    # "Karnataka to Decide on Bike Taxis After Talks With AG" - no court, no
    # ban, no such order. The court AND the order must both be in the HEADLINE.
    court = _m(COURTS, title)
    if not court:
        return None
    order_en, order_ur = next(((k, ur) for k, ur in ORDER_MAP
                               if re.search(r"\b" + k, title, re.I)),
                              (None, None))
    if not order_en:
        return None
    against = re.search(r"(?:against|to)\s+([A-Z][A-Za-z]+(?:\s[A-Z][A-Za-z]+){0,2})", title)
    who = against.group(1) if against else None
    en1 = f"{court} issued {order_en}" + (f" against {who}" if who else "") + "."
    ur1 = f"{court} ne {who + ' ke khilaf ' if who else ''}{order_ur} jaari kiya."
    return [en1, AWAIT_EN], [ur1, AWAIT_UR]


def _frame_govt(c):
    title, text = c["title"], c["title"] + " " + _dedateline(c["excerpt"])
    actor = _m(GOVT, text, "The government")
    m = re.search(r"(?:announces?|announced|clears|cleared|approves|approved|"
                  r"passes|passed|launches|launched|issues|issued|notifies|"
                  r"notified|bans?|banned)\s+(.{10,100}?)(?:[.,;:]|$)", title, re.I)
    if not m:
        return None
    what = re.sub(r"\s+", " ", m.group(1)).strip()
    if len(what) < 10:
        return None
    en1 = f"{actor} announced {what}."
    ur1 = f"{actor} ne {what} ka elaan kiya."
    issue_en, issue_ur = _issue(text)
    if issue_en:
        en2 = f"Officials said the decision relates to {issue_en}."
        ur2 = f"Officials ke mutabiq yeh faisla {issue_ur} se mutalliq hai."
    else:
        en2 = "Officials said implementation details will follow shortly."
        ur2 = "Officials ne kaha ke nafaaz ki tafseelat jald aayengi."
    en3 = "Implementation details are awaited."
    ur3 = "Nafaaz ki tafseelat ka intezar hai."
    return [en1, en2, en3], [ur1, ur2, ur3]


def _frame_weather(c):
    text = c["title"] + " " + _dedateline(c["excerpt"])
    if not re.search(r"\bIMD|alert|warning", text, re.I):
        return None
    place = _m(PLACE, c["title"]) or _m(PLACE, c["excerpt"])
    if not place:
        m_in = re.search(r"\b(?:in|for|over)\s+([A-Z][A-Za-z]+)", c["title"])
        place = m_in.group(1) if m_in else None
    if not place:
        return None
    if not re.search(r"\b(alert|warning|warned|warns)\b", text, re.I):
        return None        # 21 Nov: no alert in the story, no alert on the card
    issuer = "IMD" if re.search(r"\bIMD\b", text) else "The weather office"
    col = re.search(r"\b(red|orange|yellow)\s+alert\b", text, re.I)
    kind = (col.group(0).lower() if col
            else ("an alert" if re.search(r"\balert\b", text, re.I)
                  else "a warning"))
    art = "a " if col else ""
    en1 = f"{issuer} issued {art}{kind} for {place}."
    ur1 = f"{issuer} ne {place} ke liye {kind} jaari kiya."
    # 21 Nov: the old frame asserted "Heavy rain is expected over the next few
    # hours" on stories that never said it. Only name what the story names.
    phen = re.search(r"\b(heavy rain|very heavy rain|rain|thunderstorm|"
                     r"cyclone|snow|heatwave|cold wave|hailstorm|squall)\b",
                     text, re.I)
    if phen:
        p = phen.group(1).lower()
        return ([en1, f"The alert is for {p} in {place}.", AWAIT_EN],
                [ur1, f"Yeh alert {place} mein {p} ke liye hai.", AWAIT_UR])
    return [en1, AWAIT_EN], [ur1, AWAIT_UR]


EXTENSIONS = [
    ("cash", re.compile(r"(?:and|with|,)\s+Rs\s?([\d,]+)\s?(?:in\s+)?cash", re.I),
     "Police also seized Rs {v} in cash.",
     "Police ne Rs {v} cash bhi zabt kiya."),
    ("amount", re.compile(r"(?:\u20b9|Rs)\s?([\d.,]+\s?(?:lakh|crore)?)"),
     "The case involves Rs {v}, police said.",
     "Police ke mutabiq case mein Rs {v} shamil hai."),
    ("value", re.compile(r"(?:valued|worth)\s+(?:at\s+)?(?:approximately\s+)?"
                         r"(Rs\s?[\d.,]+\s?(?:lakh|crore)?)", re.I),
     "The seized material is valued at {v}, police said.",
     "Police ke mutabiq zabt maal ki qeemat {v} hai."),
    ("ndps", re.compile(r"\bNDPS\b"),
     "A case has been registered under the NDPS Act.",
     "NDPS Act ke tehat case darj kiya gaya hai."),
    # 21 Nov owner: "GIVE MORE DETAILS". A card with one fact used to take
    # "More details are awaited." as its second line; these pull a real one
    # out of the body instead, with Roman Urdu written here (never the raw
    # English clause, which is what the politics frame used to paste in).
    ("probe", re.compile(r"\burges?\s+(?:the\s+)?([A-Z]{2,6}|police|"
                         r"government)\s+to\s+(?:probe|investigate|"
                         r"order a probe)", re.I),
     "The party urges the {v} to probe the allegations.",
     "Party ne {v} se ilzamaat ki tehqiqat ka mutalba kiya hai."),
    ("locs", re.compile(r"\bat\s+(\d{1,3})\s+locations?\b", re.I),
     "The complaint covers {v} locations.",
     "Shikayat mein {v} maqamat shamil hain."),
    ("toll2", re.compile(r"\b(\d{1,4})\s+(?:others?\s+)?(?:were\s+)?"
                         r"injured\b", re.I),
     "{v} people were injured, officials said.",
     "Officials ke mutabiq {v} afraad zakhmi hue."),
    ("day", re.compile(r"\bon\s+(Saturday|Sunday|Monday|Tuesday|Wednesday|"
                       r"Thursday|Friday)"),
     "The incident came to light on {v}.",
     "Waqia {v} ko samne aaya."),
]

ALLOWED_TOKENS = {"Police", "Union", "Officials", "Reports", "Government",
                  "Court", "The", "More", "Details", "Fire", "IMD", "English",
                  "Roman", "Urdu", "Accused", "Drivers", "Assembly", "Cabinet",
                  "State", "Central", "Task", "Force", "NDPS", "Act",
                  "Saturday", "Sunday", "Monday", "Tuesday", "Wednesday",
                  "Thursday", "Friday", "Hyderabad", "Telangana", "India",
                  "Railway", "Station", "Airport", "Services", "Workers"}


UR_TOKENS = {"Zarai", "Hamla", "Halak", "Afraad", "Larai", "Mazeed", "Waqia", "Mutabiq", "Mulzameen", "Mulzim", "Giraftaar",
             "Zabt", "Tehqiqat", "Jaari", "Kaha", "Ne", "Ke", "Ko", "Mein",
             "Par", "Hai", "Hain", "Gaya", "Gayi", "Kar", "Liya", "Ka", "Ki",
             "Kiya", "Gaye", "Lon", "Log", "Silsile", "Tehat", "Darj", "Qeemat",
             "Maal", "Cash", "Bhi", "Aur", "Se", "Ke", "Baatcheet", "Mutalba"}


def _grounded(bullets, source):
    """STRICT: every digit and every proper noun in a bullet must appear in
    the verified source text. Anything else = invented = refuse."""
    src = source or ""
    # 21 Nov: the capture is greedy over "." and ",", so a bullet ending in
    # a number took the sentence's own full stop with it - "SA20." never
    # equalled "SA20" and the bullet was refused as ungrounded. Every number
    # is compared without trailing punctuation.
    def _num(x):
        return x.strip(".,")

    src_nums = {_num(x) for x in re.findall(r"\d[\d,.]*", src)}
    # word numerals in the source count as their digits ("Two held" -> 2)
    src_nums |= {str(WORD_NUM[w.lower()]) for w in
                 re.findall(r"\b(one|two|three|four|five|six|seven|eight|nine|"
                            r"ten)\b", src, re.I)}
    low = src.lower()
    for b in bullets:
        for n in re.findall(r"\d[\d,.]*", b):
            if _num(n) not in src_nums:
                return False
        for w in re.findall(r"\b[A-Z][a-z]{3,}\b", b):
            if w in ALLOWED_TOKENS or w in UR_TOKENS:
                continue
            if w.lower() in low:
                continue
            # A country derived from a demonym IS grounded: a source that says
            # "8 Ukrainians killed" supports a bullet that says "Ukraine", and
            # "Israeli strikes" supports "Israel". Stem match, >=5 chars only,
            # so this cannot ground an unrelated proper noun.
            if len(w) >= 5 and w[:5].lower() in low:
                continue
            return False
    return True


def _extend(c, en, ur):
    # 21 Nov: "The incident came to light on Saturday." has no place on a
    # cricket card.
    if "sports" in set(c.get("categories") or []):
        return en, ur
    text = c["title"] + " " + _dedateline(c["excerpt"])
    cats = set(c.get("categories", []))
    non_incident = bool(cats & {"disaster_weather", "govt_announcement",
                                "court_judgment", "traffic_disruption",
                                "protest_major", "political_major",
                                "economic_major"})
    for key, rx, en_t, ur_t in EXTENSIONS:
        if len(en) >= 5:
            break
        if key in ("day", "place") and non_incident:
            continue
        m = rx.search(text)
        if not m:
            continue
        v = (m.group(1).strip() if m.groups() else "")
        line_en = en_t.format(v=v) if v else en_t
        line_ur = ur_t.format(v=v) if v else ur_t
        if key == "place" and (v.lower() in en[0].lower()):
            continue
        if any(line_en == x for x in en):
            continue
        en.append(line_en)
        ur.append(line_ur)
    # 16 Nov: this used to pad the post with raw excerpt sentences whose
    # "Roman Urdu" was the SAME English sentence behind "Zarai ke mutabiq",
    # which (a) put English in the Urdu line and (b) failed the grounding
    # check on the word "Zarai", refusing the whole post. Owner's rule is
    # English + clean Roman Urdu, so the padding is gone: build() completes
    # short posts with a properly written Roman-Urdu line instead.
    return en, ur


POLI_VERBS = [
    ("seeks", "maang"), ("demands", "maang"), ("urges", "maang"),
    ("calls for", "maang"), ("wants", "maang"), ("asks for", "maang"),
    ("opposes", "virodh"), ("objects to", "virodh"),
    ("questions", "sawal"), ("slams", "tankeed"), ("criticises", "tankeed"),
    ("supports", "taid"), ("backs", "taid"),
    ("says", "kaha"), ("said", "kaha"), ("claims", "kaha"), ("claimed", "kaha"),
    ("alleges", "ilzaam"), ("alleged", "ilzaam"),
    ("accuses", "ilzaam"), ("accused", "ilzaam"),
    ("raises", "uthaya"), ("raised", "uthaya"),
    ("offers", "kaha"), ("offered", "kaha"),
    ("assures", "kaha"), ("assured", "kaha"),
    ("warns", "kaha"), ("warned", "kaha"),
    ("announces", "elaan"), ("announced", "elaan"),
    ("approves", "elaan"), ("approved", "elaan"),
    ("bars", "elaan"), ("barred", "elaan"),
    ("launches", "elaan"), ("launched", "elaan"),
    ("releases", "elaan"), ("released", "elaan"),
]
POLI_ACTOR = re.compile(r"^([A-Z][A-Za-z().,'& ]{2,40}?)\s+(?:seeks|demands|urges|"
                        r"calls for|wants|asks for|opposes|objects to|questions|"
                        r"slams|criticises|supports|backs|says|said|claims|claimed|"
                        r"alleges|alleged|accuses|accused|raises|raised|offers|"
                        r"offered|assures|assured|warns|warned|announces|announced|"
                        r"approves|approved|bars|barred|launches|launched|"
                        r"releases|released)\b")


# function words that mark a clause as untranslated English
UR_PASTE_FUNC = re.compile(
    r"\b(?:of|in|the|to|and|for|on|with|from|that|which|over|after|before|"
    r"against|between|into|during|is|are|was|were|has|have|had|will|their|"
    r"its|this|these|not|by|at|as)\b", re.I)


def _frame_politics(c):
    if len(c["title"].strip()) < 55:
        return None  # stub feed titles twist meanings - refuse
    title = c["title"].strip()
    title = re.sub(r"^[A-Za-z0-9'\-\. ,]{3,40}:\s*", "", title)  # drop "Tag:" prefix
    m = POLI_ACTOR.match(title)
    if not m:
        return None
    actor = m.group(1).strip()
    rest = title[m.end(1):].strip()
    verb = None
    for en_v, ur_kind in POLI_VERBS:
        if rest.lower().startswith(en_v):
            verb = (en_v, ur_kind)
            break
    if not verb:
        return None
    what = rest[len(verb[0]):].strip().rstrip(".")
    if len(what) < 16 or len(what) > 90:
        return None  # stub "what" phrases twist the meaning - refuse
    if verb[1] in ("maang", "virodh") and len(what) < 20:
        return None
    kind = verb[1]
    # 21 Nov: every template below interpolates the ENGLISH clause {what}
    # into its Roman Urdu line, so "CPI(M) accuses TDP cadre of obstructing
    # nominations in local body polls" published the Urdu bullet "CPI(M) ne
    # ilzaam lagaya ke TDP cadre of obstructing nominations in local body
    # polls." - an Urdu sentence that is mostly English. A clause carrying
    # English function words cannot be pasted into Urdu, so the card is
    # refused instead of shipped half-translated.
    if len(UR_PASTE_FUNC.findall(what or "")) >= 2:
        return None
    if kind == "kaha":
        en1 = f"{actor} {verb[0]} {what}."
        if len(en1) > 95 and "," in what:  # split long claims at the comma
            i = what.rindex(",")
            p1, p2 = what[:i].strip(), what[i + 1:].strip()
            if len(p1) >= 20 and 12 <= len(p2) <= 90:
                return ([f"{actor} {verb[0]} {p1}.",
                         f"{actor} also {p2}.", AWAIT_EN],
                        [f"{actor} ne kaha ke {p1}.",
                         f"{actor} ne kaha ke woh {p2}.", AWAIT_UR])
            return None
        if len(en1) > 95:
            return None  # never overflow the card bullet limit
        return ([en1, AWAIT_EN], [f"{actor} ne kaha ke {what}.", AWAIT_UR])
    if kind == "ilzaam":
        # "accuse X of Y" takes no "that": the inserted conjunction produced
        # "CPI(M) accuses that TDP cadre of obstructing nominations".
        return ([f"{actor} {verb[0]} {what}.", AWAIT_EN],
                [f"{actor} ne ilzaam lagaya ke {what}.", AWAIT_UR])
    if kind == "uthaya":
        return ([f"{actor} {verb[0]} {what}.", AWAIT_EN],
                [f"{actor} ne {what} ka masla uthaya hai.", AWAIT_UR])
    if kind == "elaan":
        return ([f"{actor} {verb[0]} {what}.", AWAIT_EN],
                [f"{actor} ne {what} ka elaan kiya hai.", AWAIT_UR])
    if kind == "maang":
        en1 = f"{actor} has sought {what}."
        ur1 = f"{actor} ne {what} ki maang ki hai."
    elif kind == "virodh":
        en1 = f"{actor} has opposed {what}."
        ur1 = f"{actor} ne {what} ka virodh kiya hai."
    elif kind == "sawal":
        en1 = f"{actor} has raised questions over {what}."
        ur1 = f"{actor} ne {what} par sawal uthaye hain."
    elif kind == "tankeed":
        en1 = f"{actor} has criticised {what}."
        ur1 = f"{actor} ne {what} ki tankeed ki hai."
    else:
        en1 = f"{actor} has backed {what}."
        ur1 = f"{actor} ne {what} ki himayat ki hai."
    text = title + " " + _dedateline(c["excerpt"])
    issue_en, issue_ur = _issue(text)
    if issue_en:
        en2 = f"The remarks relate to {issue_en}."
        ur2 = f"Yeh remarks {issue_ur} se mutalliq hain."
        return [en1, en2, AWAIT_EN], [ur1, ur2, AWAIT_UR]
    return [en1, AWAIT_EN], [ur1, AWAIT_UR]


# --------------------------------------------------------------------------
# 16 Nov owner "cover all war news ... for war news you have to see either BBC
# or Al-Jazeera". There was no war frame at all: a BBC/Al Jazeera war story hit
# the casualty or labour-strike builder and was refused, so it could never be
# posted as breaking news. This frame reports a conflict plainly and keeps
# every proper noun and digit inside the source text.
CONFLICT_PLACE = re.compile(
    r"\b(Ukraine|Russia|Russian|Crimea|Odesa|Kyiv|Moscow|Gaza|Israel|Israeli|"
    r"Palestinian|Palestinians|West Bank|Lebanon|Beirut|Syria|Damascus|Yemen|"
    r"Houthi|Iran|Iranian|Tehran|Iraq|Baghdad|Kuwait|Bahrain|Qatar|Qeshm|"
    r"Saudi|Riyadh|Jordan|Egypt|Sudan|Khartoum|Somalia|Mali|Nigeria|Libya|"
    r"Afghanistan|Kabul|Pakistan|Taiwan|China|Myanmar|Armenia|Azerbaijan|"
    r"Kashmir|Manipur|Imphal|Poland|Belarus|Estonia|Finland|Venezuela|"
    # 21 Nov: a drone strike in the Baltic was published as happening "in
    # Finland" purely because Baltic was missing here and Finland was not.
    # A closed whitelist silently relocates any story it does not know, so
    # the waters and regions that actually carry strikes are listed too.
    r"Baltic|Black Sea|Red Sea|Mediterranean|Gulf of Finland|Gulf of Aden|"
    r"Gulf of Oman|Strait of Hormuz|Arabian Sea|South China Sea|Donbas|"
    r"Kherson|Kharkiv|Zaporizhzhia|Sumy|Dnipro|Lviv|Sevastopol|Belgorod|"
    r"Rafah|Khan Younis|Deir al-Balah|Sanaa|Hodeidah|Latakia|Idlib)\b")

# names that read wrong without an article: "reported in Baltic" -> "in the
# Baltic Sea". Display form only; detection still matches the bare token.
PLACE_ARTICLE = {
    "Baltic": "the Baltic Sea", "Black Sea": "the Black Sea",
    "Red Sea": "the Red Sea", "Mediterranean": "the Mediterranean",
    "Gulf of Finland": "the Gulf of Finland",
    "Gulf of Aden": "the Gulf of Aden", "Gulf of Oman": "the Gulf of Oman",
    "Strait of Hormuz": "the Strait of Hormuz",
    "Arabian Sea": "the Arabian Sea",
    "South China Sea": "the South China Sea",
    "West Bank": "the West Bank", "Donbas": "the Donbas",
}
CONFLICT_MEANS = re.compile(
    r"\b(missile|drone|rocket|artillery|shelling|air ?strike|airstrike|"
    r"bomb|bombing|gunfire|shooting|explosion)\b", re.I)
CONFLICT_EVENT = re.compile(
    r"\b(attack|attacks|attacked|strike|strikes|struck|shelling|shelled|"
    r"bombard\w*|offensive|invasion|incursion|raid|raids|war|fighting|"
    r"clash|clashes|killed|kill|kills|militants?|rebels?|troops|forces|"
    r"blast|explosion|collapse|collapses|collapsed|operation|drone|"
    r"missile|ceasefire|captured|seizes|advance)\b", re.I)


DEMONYM = {"Russian": "Russia", "Israeli": "Israel", "Iranian": "Iran",
           "Ukrainian": "Ukraine", "Syrian": "Syria", "Yemeni": "Yemen",
           "Iraqi": "Iraq", "Afghan": "Afghanistan", "Pakistani": "Pakistan",
           "Lebanese": "Lebanon", "Egyptian": "Egypt", "Sudanese": "Sudan",
           "Palestinians": "Palestinian", "Houthi": "Yemen"}
CONFLICT_TOLL = re.compile(
    r"(?:kill\w*|dead|died|death toll\w*)\D{0,24}?\b(\d{1,4}|one|two|three|"
    r"four|five|six|seven|eight|nine|ten)\b|"
    r"\b(\d{1,4}|one|two|three|four|five|six|seven|eight|nine|ten)\b"
    r"\D{0,16}?(?:killed|dead|died)", re.I)


NATIONALITY = {
    "ukrainians": "Ukraine", "ukrainian": "Ukraine", "russians": "Russia",
    "israelis": "Israel", "palestinians": "Gaza", "yemenis": "Yemen",
    "syrians": "Syria", "iraqis": "Iraq", "afghans": "Afghanistan",
    "lebanese": "Lebanon", "sudanese": "Sudan", "iranians": "Iran",
    "pakistanis": "Pakistan", "indians": "India",
}
# where the people were HURT. "kill" bare is included on purpose: without it
# "Saudi airstrikes kill 41 in Yemen ... claims strikes on Saudi power plant"
# matched only the counter-claim and the card said 41 died in Saudi Arabia.
VICTIM_RX = re.compile(
    r"\b(?:kill|kills|killed|dead|died|deaths?|casualties|wounded|injured|"
    r"attacks?|attacked|strikes?|struck|shelling|shelled|raids?|bombing|"
    r"bombed|blast|explosion|fighting|clashes?|offensive)\b", re.I)
# 21 Nov: this captured ONE capitalised word, so every multi-word location
# ("Red Sea", "Gulf of Finland", "West Bank") was unmatchable no matter what
# the whitelist contained - the resolver skipped it and settled on whatever
# single-word country appeared elsewhere in the sentence.
PREP_PLACE = re.compile(
    r"\b(?:in|on|at|inside|across|off)\s+(?:the\s+)?"
    r"([A-Z][A-Za-z-]+(?:\s+(?:of\s+)?[A-Z][A-Za-z-]+){0,2})")


def _place_prefixes(run):
    """'Russian cargo Ship' -> that, then 'Russian cargo', then 'Russian'.

    Longest first, so "Red Sea" is tested before the bare "Red".
    """
    words = (run or "").split()
    for k in range(len(words), 0, -1):
        yield " ".join(words[:k]).rstrip("'\u2019s")
VICTIM_NAT = re.compile(
    r"\b([A-Z][a-z]+(?:s|is))\b[^.;]{0,20}?"
    r"\b(?:[Kk]illed|[Dd]ead|[Dd]ied|[Ww]ounded|[Ii]njured)\b")
# 21 Nov: a country named right before a REPORTING verb is the source of the
# report, not the scene of it. The Hindu ran "Finland detects drone attack on
# Russian cargo ship in Baltic" and this frame published "Drone attacks were
# reported in Finland" - it moved the attack onto the country that merely
# DETECTED it, dropped the Russian cargo ship entirely, and so told readers
# something the article never said. Same failure class as the Yemen story that
# was published as "in Saudi": a grammatical subject is not a location.
# The possessive branch is deliberate: "Finland's military detected ..." is a
# country reporting, while a bare "Gaza officials said ..." normally IS the
# scene - so only a possessive may carry intervening words before the verb.
OWN_TERRITORY = re.compile(
    r"\b(?:its|their)\s+(?:own\s+)?(?:airspace|air space|waters|territory|"
    r"territorial|soil|border|borders|coast|coastline|skies|land|"
    r"capital|east|west|north|south)\b", re.I)
REPORTER_NEXT = re.compile(
    r"^\s*(?:['\u2019]s\s+(?:\w+\s+){0,2})?"
    r"(?:detects?|detected|reports?|reported|says?|said|claims?|claimed|"
    r"confirms?|confirmed|denies|denied|accuses?|accused|alleges?|alleged|"
    r"announces?|announced|warns?|warned|investigates?|investigated|"
    r"probes?|probed|monitors?|monitored|suspects?|suspected|observes?|"
    r"observed|identifies|identified|tracks?|tracked)\b", re.I)
# 21 Nov owner: "WHEN POSTING THIS TYPE OF NEWS GIVE MORE DETAILS". Real
# second/third facts a war report usually carries, so the card can say
# something instead of padding itself out with "More details are awaited."
CONFLICT_FIRE = re.compile(
    r"\b(ship|vessel|tanker|boat|ferry|building|depot|refinery|warehouse|"
    r"plant|market|bus|train|aircraft|plane|house|shop)\b[^.;]{0,70}?"
    r"\b(?:caught|catches|burst into) fire\b", re.I)
CONFLICT_NOCLAIM = re.compile(
    r"\b(?:did not|did n't|didn't|has not|have not|has yet to|"
    r"not immediately)\s+\w{0,12}\s*(?:specify|say|name|named|identify|"
    r"identified|claim|claimed|confirm|confirmed)\b[^.;]{0,60}?"
    r"\b(?:who|responsibility)\b", re.I)
# a country named right before its weapons is the ATTACKER, not the place
ATTACKER_NEXT = re.compile(
    r"^\s*(?:air ?strikes?|airstrikes?|strikes?|forces|troops|army|military|"
    r"soldiers|drones?|missiles?|jets?|warplanes?|shelling|attacks?|"
    r"bombers?|artillery)\b", re.I)


def _place_ok(cand):
    return bool(cand) and bool(CONFLICT_PLACE.fullmatch(cand)) \
        and cand not in DEMONYM


def _conflict_place(title, excerpt):
    """Where the casualties actually are.

    Three passes, strictest first:
      1. the first casualty verb, then the first REAL place after it - so
         "killed in encounter with security forces in Manipur" skips
         "encounter" and reaches Manipur, and "Saudi airstrikes kill 41 in
         Yemen ... strikes on Saudi power plant" stays on Yemen.
      2. the first place named in the headline that is not the attacker, so
         "Three Kyiv bridges hit ..." is reported as Kyiv.
      3. the victims' nationality ("8 Ukrainians Killed" -> Ukraine).
    """
    for src in (title, excerpt):
        if not src:
            continue
        for v in VICTIM_RX.finditer(src):
            window = src[v.end():v.end() + 70]
            for p in PREP_PLACE.finditer(window):
                for cand in _place_prefixes(p.group(1)):
                    if _place_ok(cand):
                        return cand
    for src in (title, excerpt):
        if not src:
            continue
        for m in re.finditer(r"\b([A-Z][A-Za-z-]+(?:\s+(?:of\s+)?"
                             r"[A-Z][A-Za-z-]+){0,2})\b", src):
            run = m.group(1)
            for cand in _place_prefixes(run):
                if not _place_ok(cand):
                    continue
                rest = src[m.start() + len(cand):]
                if ATTACKER_NEXT.match(rest):
                    break       # "Russian missiles" / "Saudi airstrikes"
                if REPORTER_NEXT.match(rest):
                    # "Poland detects a missile over ITS airspace" happened
                    # in Poland - a country reporting on its own territory
                    # is still the scene, unlike Finland reporting a strike
                    # on someone else's ship in international waters.
                    if OWN_TERRITORY.search(rest[:90]):
                        return cand
                    break       # reporter, not scene
                return cand
    for src in (title, excerpt):
        m = VICTIM_NAT.search(src or "")
        if m:
            nat = NATIONALITY.get(m.group(1).lower())
            if nat:
                return nat
    recv = re.compile(
        r"^([A-Z][\w-]+)(?:,\s*[A-Z][\w-]+)?\s+(?:faces?|faced|hit|hits|"
        r"struck|mourns?|reels?|braces?|repels?)\b")   # NOT says/reports:
    # "Finland says drone hit a Russian ship" does not put the ship in Finland
    m = recv.match(title or "")
    if m and _place_ok(m.group(1)):
        return m.group(1)
    return None


def _conflict_toll(text):
    m = CONFLICT_TOLL.search(_strip_money(_dedateline(text)))
    if not m:
        return None
    v = (m.group(1) or m.group(2) or "").strip()
    if v.lower() in WORD_NUM:
        return WORD_NUM[v.lower()]
    return v if re.fullmatch(r"\d{1,4}", v) and v != "0" else None


CONFLICT_ACTOR = re.compile(
    r"\b(Saudi|Russian|Russia|Israeli|Israel|Iranian|Iran|Ukrainian|Ukraine|"
    r"US|American|Houthi|Hamas|Hezbollah|Turkish|Syrian|Pakistani|Indian|"
    r"NATO|Taliban|Al-?Qaeda|ISIS|Islamic State)\s+"
    r"(air ?strikes?|airstrikes?|strikes?|forces|troops|army|military|"
    r"soldiers|drones?|missiles?|jets?|warplanes?|shelling|attacks?)\b", re.I)
CONFLICT_ARREST = re.compile(
    r"(\d{1,4})\s+(militants?|suspects?|terrorists?|rebels?|fighters?|people|"
    r"persons?)\s+(?:were\s+)?(?:arrested|detained|held|captured)", re.I)
CONFLICT_HURT = re.compile(
    r"(\d{1,4})\s+(?:others?\s+)?(?:were\s+)?(?:injured|wounded|hurt)"
    r"|(?:injur\w+|wound\w+|hurt)\s+(\d{1,4})", re.I)


ATTACK_RX = re.compile(
    r"\b(?:unleash\w*|launch\w*|strik\w*|hit|hits|attack\w*|bomb\w*|"
    r"shell\w*|pound\w*|target\w*|rain\w*)\b[^.;]{0,40}?"
    r"\b(?:on|at|in|against)\b", re.I)
SINGLE_KILL = re.compile(
    r"^([A-Z][a-z]{3,})\s+(?:was\s+)?(?:killed|shot dead|gunned down)\b")


def _attacker(title, place):
    """The country that struck, taken from before the verb - never the place."""
    for m in re.finditer(r"\b([A-Z][A-Za-z-]+)\b", title or ""):
        cand = m.group(1).rstrip("'\u2019s")
        if cand == place or cand in NATIONALITY.values():
            if cand == place:
                continue
        if cand in DEMONYM or CONFLICT_PLACE.fullmatch(cand):
            if cand == place or not ATTACK_RX.search(title[m.end():]):
                continue
            # 21 Nov: "Finland detects drone attack on a Russian ship" has a
            # country, then an attack word, so this used to read Finland as
            # the attacker and publish "Finland launched an attack on the
            # Baltic Sea" - the exact opposite of the story. A country that
            # DETECTS or REPORTS an attack never launched it.
            if REPORTER_NEXT.match(title[m.end():]):
                continue
            return cand
    return None


def _frame_conflict(c):
    """Report a war story with the facts in it: who, how, how many, where.

    21 Nov owner: "at least 8 people were killed, officials said the situation
    is being monitored, more details awaited ... where, why, you didnt mention,
    give proper details". The old frame printed a placeless toll and two filler
    lines, and once named the WRONG country (41 dead "in Saudi" when they died
    in Yemen). It now refuses outright unless it can say WHERE, and it names
    the attacker and the weapon when the text does.
    """
    title = (c.get("title") or "").strip()
    excerpt = _dedateline(c.get("excerpt") or "")
    if not CONFLICT_EVENT.search(title):
        return None
    text = title + " " + excerpt
    place = _conflict_place(title, excerpt)
    place = PLACE_ARTICLE.get(place, place)   # "in Baltic" -> "in the Baltic Sea"
    # Roman Urdu takes no English article: "Baltic Sea mein", not "the Baltic
    # Sea mein". Every ur-template below interpolates place_ur instead.
    place_ur = re.sub(r"^the\s+", "", place or "")
    if not place:
        return None            # no WHERE -> no post. It rides the card instead.
    n = _conflict_toll(text)
    means = _m(CONFLICT_MEANS, text)
    m_actor = CONFLICT_ACTOR.search(text)
    actor = weapon = None
    if m_actor:
        actor = m_actor.group(1)
        weapon = re.sub(r"\s+", " ", m_actor.group(2)).lower()
        if not weapon.endswith("s"):
            weapon += "s"

    # ---- line 1: the most complete true sentence the text supports ----
    if actor and weapon and n:
        if str(n) == "1":
            en1 = (f"{actor} {weapon} killed at least one person in {place}, "
                   f"reports said.")
            ur1 = (f"{actor} {weapon} se {place_ur} mein kam az kam ek shakhs "
                   f"halak ho gaya.")
        else:
            en1 = (f"{actor} {weapon} killed at least {n} people in {place}, "
                   f"reports said.")
            ur1 = (f"{actor} {weapon} se {place_ur} mein kam az kam {n} afraad "
                   f"halak ho gaye.")
    elif n:
        if str(n) == "1":
            en1 = f"At least one person was killed in {place}, reports said."
            ur1 = f"{place_ur} mein kam az kam ek shakhs halak ho gaya."
        else:
            en1 = f"At least {n} people were killed in {place}, reports said."
            ur1 = f"{place_ur} mein kam az kam {n} afraad halak ho gaye."
    elif actor and weapon:
        # "Russian strikes struck Kyiv" - pick a verb that is not the weapon
        _v = "hit" if "strike" in weapon or "attack" in weapon else "struck"
        en1 = f"{actor} {weapon} {_v} {place}, reports said."
        ur1 = f"{actor} {weapon} ne {place_ur} ko nishana banaya."
    elif ATTACK_RX.search(title) and _attacker(title, place):
        who = _attacker(title, place)
        en1 = f"{who} launched an attack on {place}, reports said."
        ur1 = f"{who} ne {place_ur} par hamla kiya."
    elif SINGLE_KILL.match(title):
        subj = SINGLE_KILL.match(title).group(1).lower()
        en1 = f"A {subj} was killed in {place}, officials said."
        ur1 = f"Officials ke mutabiq {place_ur} mein ek {subj} halak hua."
    elif means:
        en1 = (f"{means.capitalize()} attacks were reported in {place}, "
               f"officials said.")
        ur1 = (f"Officials ke mutabiq {place_ur} mein {means.lower()} hamle "
               f"report hue.")
    else:
        return None            # nothing concrete to say: refuse

    # ---- line 2: a second REAL fact, never "the situation is monitored" ----
    en2 = ur2 = None
    m_ar = CONFLICT_ARREST.search(text)
    m_hu = CONFLICT_HURT.search(_strip_money(text))
    if m_ar:
        k, who = m_ar.group(1), m_ar.group(2).lower()
        if not who.endswith("s"):
            who += "s"
        en2 = f"{k} {who} were arrested during the operation, officials said."
        ur2 = f"Officials ke mutabiq operation ke dauran {k} {who} giraftaar kiye gaye."
    elif m_hu:
        j = m_hu.group(1) or m_hu.group(2)
        en2 = f"{j} people were injured, officials said."
        ur2 = f"Officials ke mutabiq {j} afraad zakhmi hue."
    elif means and means.lower() not in en1.lower():
        en2 = (f"{means.capitalize()} attacks were reported in {place}, "
               f"officials said.")
        ur2 = (f"Officials ke mutabiq {place_ur} mein {means.lower()} hamle "
               f"report hue.")

    # ---- 21 Nov: collect REAL extra facts instead of padding ----
    # The owner's complaint was a card reading "Drone attacks were reported
    # in Finland. / More details are awaited. / More updates on this
    # development will follow." Two of three lines carried no information at
    # all, while the article itself said the ship caught fire and that the
    # ministry would not say who was behind it. Those are the lines a reader
    # wants, so build them when the text supports them - and when it does
    # not, say less rather than padding.
    extras = []
    if en2:
        extras.append((en2, ur2))
    m_fire = CONFLICT_FIRE.search(text)
    if m_fire:
        obj = m_fire.group(1).lower()
        extras.append((
            f"The {obj} caught fire after the attack, officials said.",
            f"Officials ke mutabiq hamle ke baad {obj} mein aag lag gayi."))
    if CONFLICT_NOCLAIM.search(text):
        extras.append((
            "Officials did not say who was behind the attack.",
            "Officials ne nahi bataya ke hamle ke peeche kaun tha."))

    en, ur = [en1], [ur1]
    for _e, _u in extras[:2]:
        if _e.lower() != en[-1].lower():
            en.append(_e)
            ur.append(_u)
    return en, ur


# --------------------------------------------------------------------------
# 21 Nov owner: "add sports news, test matches are going on". Sport reached the
# candidate pool after the 20 Nov fix but never reached a card: with no builder
# of its own every match report fell through to the headline converter, and
# urdu_headline() returns nothing for cricket headlines ("1st Test: Shubman
# Gill becomes first Indian to 3000 WTC runs" -> empty), so the story was
# dropped at the conversion stage every single time. These patterns build the
# English AND the Roman Urdu from the headline itself, so sport no longer
# depends on the translator lane at all.
NAME = r"([A-Z][\w'\u2019-]*(?:\s+[A-Z][\w'\u2019-]*){0,2})"
SP_BEAT = re.compile(
    NAME + r"\s+(?i:beat|beats|defeat|defeats|defeated|thrash|thrashed|"
    r"edge|edged|stun|stunned)\s+" + NAME +
    r"(?:\s+(?i:by)\s+(\d{1,3})\s+(?i:(wickets?|runs?|goals?|points?)))?")
SP_LEAD = re.compile(
    NAME + r"\s+(?i:(century|double century|fifty|ton|hundred))\s+"
    r"(?i:helps|helped|powers|powered|guides|guided)\s+" + NAME +
    r"\s+(?i:to\s+|take\s+a?\s*)([\w-]+(?:\s+[\w-]+){0,3})")
SP_FIRST = re.compile(
    NAME + r"\s+(?i:becomes?)\s+(?i:(first|fastest|youngest|oldest))\s+"
    r"([^,.;]{4,60})")
SP_LEADS = re.compile(
    NAME + r"\s+(?i:to\s+(?:lead|captain))\s+" + NAME +
    r"\s+(?i:in)\s+([^,.;]{4,52})")
SP_POWER = re.compile(
    NAME + r"(?:\u2019s|'s)?\s+(\d{1,3})\s+"
    r"(?i:powers|powered|guides|guided|takes|took)\s+" + NAME +
    r"\s+(?i:to)\s+([^,.;]{4,46})")


SP_DESCRIPTOR = re.compile(
    # 21 Nov owner saw "Brilliant Musetti beat Jodar" on a card: the
    # feed's praise adjective had been swallowed into the name.
    r"^(?:brilliant|superb|clinical|ruthless|dominant|inspired|"
    r"magnificent|stunning|heroic|gritty|sensational|incredible|"
    r"unstoppable|fearless|classy|majestic|rampant|defiant|"
    r"injured|former|ex|star|skipper|captain|veteran|young|debutant|"
    r"record-breaking|in-form|out-of-form|seven-star|\w+-star|opener|"
    r"all-rounder|spinner|pacer|keeper|teen|teenager|rising)\s+", re.I)


def _sp_clean(s):
    s = re.sub(r"\s+", " ", (s or "")).strip().rstrip(".,;:")
    s = re.sub(r"(?:\u2019s|'s)$", "", s)
    # "Injured Hasan Mahmud" / "Seven-star Mulder" - the adjective is not
    # part of the name, and it turned the bullet into an assertion the
    # headline never made about the player.
    prev = None
    while prev != s:
        prev = s
        s = SP_DESCRIPTOR.sub("", s).strip()
    return s


# 21 Nov owner: "FOR SPORTS MAKE 3-5 BULLETS CARD ... CRICKET MORE, MAN OF
# THE MATCH, MORE SIXES, HATTRICK ETC". Measured against 363 live headlines
# from the cricket/football/tennis feeds, the four original patterns framed
# 3% of them - "X beat Y" and almost nothing else - which is why a sports
# card could never be filled. These cover the shapes the feeds actually use.
SP_N = r"(\d{1,3}|one|two|three|four|five|six|seven|eight|nine|ten|eleven)"
SP_WKTS = re.compile(
    NAME + r"\s+(?i:takes?|took|picks? up|picked up|claims?|claimed|grabs?|"
    r"grabbed|bags?|bagged)\s+" + SP_N + r"[- ]?(?i:wickets?|wkts?)\b")
SP_HAUL = re.compile(
    NAME + r"[^,.;]{0,30}?\b" + SP_N + r"[- ](?i:wicket)[- ](?i:haul)\b")
SP_HAT = re.compile(NAME + r"[^,.;]{0,24}?\b(?i:hat-?trick)\b")
SP_MOTM = re.compile(
    NAME + r"[^,.;]{0,30}?\b(?i:named|adjudged|wins?|won|is)\s+"
    r"(?i:(player|man)\s+of\s+the\s+(match|series|tournament))\b")
SP_SIX = re.compile(
    NAME + r"[^,.;]{0,24}?\b(?i:hits?|hit|smashes|smashed|slams|slammed|"
    r"blasts|blasted)\s+" + SP_N + r"\s+(?i:sixes|sixers)\b")
SP_BALLS = re.compile(NAME + r"[^,.;]{0,18}?\b(\d{1,3})-ball\s+(\d{1,3})\b")
SP_RANK = re.compile(
    NAME + r"\s+(?i:(rises?|rose|climbs?|climbed|moves?|moved|jumps?|"
    r"jumped))\s+"
    r"(?i:to)\s+((?:joint-)?(?:first|second|third|fourth|fifth|sixth|"
    r"seventh|eighth|ninth|tenth|No\.?\s?\d{1,2}|\d{1,2}(?:st|nd|rd|th)))"
    r"\s+(?i:in\s+the\s+|in\s+)([^,.;]{4,42}?(?i:rankings?))")
SP_RETIRE = re.compile(
    NAME + r"\s+(?i:retires?|retired|announces? retirement|"
    r"announced retirement)\s*(?i:from)?\s*([^,.;]{0,34})")
SP_SQUAD = re.compile(
    NAME + r"\s+(?i:returns? to|recalled to|named in|included in|added to|"
    r"back in)\s+(?:the\s+)?" + NAME + r"?\s*(?i:squad|team|side)\b")
SP_OUT = re.compile(
    # "Naseem and Shamar ruled out of ILT20" - the card printed only the
    # second name, so the line read as if one man had "injuries"
    r"(?:" + NAME + r"\s+(?i:and|&)\s+)?" +
    NAME + r"\s+(?i:out of|ruled out of|withdraws? from|pulls? out of)\s+"
    r"([^,.;]{4,44}?)"
    r"(?:\s+(?i:due to|because of|owing to|with|after)\s+"
    r"(?:(?i:suffering|sustaining)\s+)?([^,.;]{3,34}))?$")
SP_APPOINT = re.compile(
    r"([A-Z][\w\u2019'-]*(?:\s+[A-Z][\w\u2019'-]*){0,3})\s+"
    r"(?i:(appoints?|appointed|set to appoint|set to name|hires?|hired|"
    r"names?|named))\s+" + NAME + r"\s+(?i:as)\s+([^,.;]{3,34})")
SP_LEADTO = re.compile(
    NAME + r"\s+(?i:leads?|led|guides?|guided|steers?|steered)\s+" + NAME +
    r"\s+(?i:to)\s+([^,.;]{3,44})")
# only a real title, never "wins family battle with a 15-ball fifty" - an
# open-ended capture also truncated mid-word ("15-ball fif")
SP_WINS = re.compile(
    NAME + r"\s+(?i:wins?|won|clinch(?:es|ed)?|lifts?|lifted|seals?|sealed)"
    r"\s+(?:the\s+|their\s+|its\s+)?"
    r"((?:[\w\u2019'-]+\s+){0,4}?"
    r"(?i:Cup|Trophy|Open|Final|Finals|title|series|championship|League|"
    r"gold|medal|crown|Masters|Slam))\b")
# the verb is captured and reused verbatim: writing "picked" where the
# headline says "pick" fails the grounding gate, which is correct - a bullet
# may only use words the story actually used.
SP_PICK = re.compile(
    NAME + r"\s+(?i:(pick|picks|picked|name|names|named|select|selects|"
    r"selected|include|includes|included))\s+" + SP_N +
    r"\s+([\w-]+\s+)?(?i:players?|debutants?)"
    r"(?:\s+(?i:for)\s+([^,.;]{3,40}))?")
SP_HOST = re.compile(
    NAME + r"\s+(?i:to host|will host|hosts|hosted)\s+([^,.;]{4,46})")
SP_BOWOUT = re.compile(
    r"([A-Z][\w\u2019'-]*(?:[,\s]+[A-Z][\w\u2019'-]*){0,2})\s+"
    r"(?i:(bow out of|bows out of|bowed out of|crash out of|"
    r"crashed out of|exit|exits|exited))\s+([^,.;]{4,44})")
SP_DRAW = re.compile(
    NAME + r"\s+(?i:held to|draw with|drew with|play out)\s+"
    r"(?:a\s+)?(?i:draws?|goalless draw|stalemate)\b")


def _sp_num(v):
    v = (v or "").strip().lower()
    return str(WORD_NUM[v]) if v in WORD_NUM else v


# ---- 21 Nov owner: "give proper sports news ... doesnt look complete" ----
# "England beat Australia by seven runs to take unassailable 3-1 series lead"
# was being published as "England beat Australia." Every fact below is lifted
# verbatim from the headline, so the grounding gates still pass.
SP_SCORER = re.compile(
    NAME + r"\s+(?i:scores?|scored|nets?|netted)\s+(?i:the\s+|a\s+)?"
    r"(?i:(lone|only|winner|winning|opening|late|injury-time|stoppage-time))"
    r"\s+(?i:goal)\s+(?i:as)\s+" + NAME +
    r"\s+(?i:beat|beats|defeat|defeats|defeated|edge|edged|stun|stunned|"
    r"down|downed)\s+" + NAME + r"(?:\s+(\d{1,2}-\d{1,2}))?")
SP_SCORE_RX = re.compile(r"^[\s,:-]*(\d{1,2}\s*-\s*\d{1,2})\b")
SP_MARGIN_RX = re.compile(
    r"^[\s,]*by\s+" + SP_N + r"\s+"
    r"(wickets?|runs?|goals?|points?|sets?|balls?|lengths?)\b", re.I)
# the clause that says what the win was FOR - a trophy, a series, a final
SP_PURPOSE_RX = re.compile(
    r"^[\s,]*((?:to|in|at|after|with)\s+[^,;:]{3,64})", re.I)
SP_TROPHY_RX = re.compile(
    r"(?:lift|win|clinch|seal|claim|retain)\s+(?:the\s+|their\s+)?"
    r"([A-Z][\w\u2019'-]*(?:\s+[A-Z][\w\u2019'-]*){0,3}"
    r"(?:\s+(?:Cup|Trophy|Championship|title|series|crown))?)")


def _sp_fullname(name, src):
    """A surname in the headline, the full name in the summary.

    The feeds write "Musetti beats Jodar" and then "Lorenzo Musetti ...
    against Rafael Jodar" underneath. The full name is sourced, so use it.
    """
    if not name or " " in name:
        return name
    _STOP = {"the", "and", "but", "with", "for", "from", "after", "while",
             "when", "that", "this", "his", "her", "its", "their", "cup",
             "trophy", "league", "series", "final", "test", "match", "win",
             "beat", "against", "versus"}
    rx = re.compile(r"\b([A-Z][a-z\u2019'-]{2,})\s+" + re.escape(name) + r"\b")
    # each field separately: src is title+" "+excerpt, so a joined search
    # produced "Davis Cup" + "Italy's..." -> the name "Cup Italy"
    for m in rx.finditer(src or ""):
        first = m.group(1)
        if first.lower() in _STOP:
            continue
        # "Brilliant Musetti" is the headline's praise, not his first name
        if SP_DESCRIPTOR.match(first + " "):
            continue
        return f"{first} {name}"
    # the other way round: the headline gives the first name ("Naseem"),
    # the summary gives the surname ("Naseem Shah suffered a knee injury")
    rx2 = re.compile(r"\b" + re.escape(name) + r"\s+([A-Z][a-z\u2019'-]{2,})\b")
    for m in rx2.finditer(src or ""):
        last = m.group(1)
        if last.lower() in _STOP:
            continue
        return f"{name} {last}"
    return name


def _sp_result_detail(tail):
    """Turn the rest of a result headline into a complete, sourced clause.

    Returns (english_clause, urdu_clause, has_context). Everything is copied
    from the headline, never invented. has_context is True when the clause
    already says where the result happened, so the caller does not append a
    second, vaguer "in the X".
    """
    en, ur, ctx = "", "", False
    rest = tail or ""
    m = SP_SCORE_RX.match(rest)
    if m:
        sc = re.sub(r"\s*-\s*", "-", m.group(1))
        en += f" {sc}"
        ur += f" {sc} se"
        rest = rest[m.end():]
    m = SP_MARGIN_RX.match(rest)
    if m:
        n, unit = _sp_num(m.group(1)), m.group(2).lower()
        if not unit.endswith("s"):
            unit += "s"
        en += f" by {n} {unit}"
        ur += f" {n} {unit} se"
        rest = rest[m.end():]
    m = SP_PURPOSE_RX.match(rest)
    if m:
        clause = re.sub(r"\s+", " ", m.group(1)).strip().rstrip(".,;:")
        # headlines drop articles ("in doubles decider to lift Davis Cup");
        # a card is a sentence, so put them back when a noun phrase follows
        # the feed's colour word is not news: "in incredible Davis Cup
        # encounter" -> "in the Davis Cup encounter"
        clause = re.sub(
            r"\b(in|at|after)\s+(?i:incredible|spellbinding|thrilling|"
            r"dramatic|stunning|brilliant|epic|remarkable|unbelievable|"
            r"sensational|breathtaking|astonishing|pulsating)\s+",
            r"\1 ", clause)
        clause = re.sub(
            r"\b(in|to lift|to win|to clinch|to seal|to claim|to retain|"
            r"to set up|to level|to reach)\s+"
            r"(?!the\b|a\b|an\b|his\b|her\b|their\b|its\b)"
            r"(?=[\w\u2019'-]+\s+[\w\u2019'-]+)",
            r"\1 the ", clause)
        en += f" {clause}"
        ctx = True
        t = SP_TROPHY_RX.search(clause)
        if t:
            ur += f" aur {t.group(1)} jeet liya"
        elif re.search(r"series\s+lead", clause, re.I):
            sl = re.search(r"(\d{1,2}-\d{1,2})", clause)
            ur += (f" aur series mein {sl.group(1)} ki lead le li"
                   if sl else " aur series mein lead le li")
    return en, ur, ctx


def _frame_sport(c):
    title = _dedateline(c["title"]).strip()
    excerpt = _dedateline(c.get("excerpt") or "")
    src = title.rstrip(".") + ". " + excerpt
    # the competition, when the headline names one ("1st Test", "Ranji Trophy")
    _COMP_RX = (r"\b(\d(?:st|nd|rd|th)\s+(?:Test|ODI|T20I)|Test\s+match|"
                r"[A-Z][\w\u2019'-]+\s+Trophy|Ranji\s+Trophy|World\s+Cup|"
                r"Asia\s+Cup|Davis\s+Cup|Champions\s+Trophy|Ashes|ILT20|"
                r"SA20|BBL|WPL|T20\s+series|T20|ODI|IPL|ISL|Premier\s+League)\b")
    # the headline names the competition most of the time; when it does not,
    # the feed's own summary almost always does
    comp = re.search(_COMP_RX, title) or re.search(_COMP_RX, excerpt)
    where = f" in the {comp.group(1)}" if comp else ""
    where_ur = f"{comp.group(1)} mein " if comp else ""

    # ---- owner's named asks first: hat-trick, man of the match, sixes ----
    m = SP_HAT.search(title)
    if m and m.group(1).lower() not in ("the", "a", "his", "her"):
        who = _sp_clean(m.group(1))
        return _sp_out(f"{who} took a hat-trick{where}.",
                       f"{where_ur}{who} ne hat-trick mukammal ki.",
                       title, excerpt)

    m = SP_MOTM.search(title)
    if m:
        who, award = _sp_clean(m.group(1)), m.group(3).lower()
        return _sp_out(f"{who} was named player of the {award}.",
                       f"{who} ko player of the {award} chuna gaya.",
                       title, excerpt)

    m = SP_SIX.search(title)
    if m:
        who, n = _sp_clean(m.group(1)), _sp_num(m.group(2))
        return _sp_out(f"{who} hit {n} sixes{where}.",
                       f"{where_ur}{who} ne {n} chhakke lagaye.",
                       title, excerpt)

    m = SP_HAUL.search(title)
    if m:
        who, n = _sp_clean(m.group(1)), _sp_num(m.group(2))
        return _sp_out(f"{who} took a {n}-wicket haul{where}.",
                       f"{where_ur}{who} ne {n} wickets haasil kiye.",
                       title, excerpt)

    m = SP_WKTS.search(title)
    if m:
        who, n = _sp_clean(m.group(1)), _sp_num(m.group(2))
        return _sp_out(f"{who} took {n} wickets{where}.",
                       f"{where_ur}{who} ne {n} wickets liye.",
                       title, excerpt)

    m = SP_BALLS.search(title)
    if m:
        who, b, r = _sp_clean(m.group(1)), m.group(2), m.group(3)
        return _sp_out(f"{who} made a {b}-ball {r}{where}.",
                       f"{where_ur}{who} ne {b} gendon par {r} runs banaye.",
                       title, excerpt)

    # football: "X scores lone goal as A defeat B 1-0" - the scorer is the
    # story, and a bare "A beat B" threw him away
    m = SP_SCORER.search(title)
    if m:
        who = _sp_fullname(_sp_clean(m.group(1)), src)
        kind = m.group(2).lower()
        a, b = _sp_clean(m.group(3)), _sp_clean(m.group(4))
        sc = f" {m.group(5)}" if m.group(5) else ""
        en = f"{who} scored the {kind} goal as {a} beat {b}{sc}{where}."
        ur = (f"{where_ur}{who} ke {kind} goal se {a} ne {b} ko"
              f"{(' ' + m.group(5) + ' se') if m.group(5) else ''} hara diya.")
        return _sp_out(en, ur, title, excerpt)

    m = SP_BEAT.search(title)
    if m and m.group(1).lower() not in ("the", "a"):
        a, b = _sp_clean(m.group(1)), _sp_clean(m.group(2))
        a, b = _sp_fullname(a, src), _sp_fullname(b, src)
        # everything the headline says after the loser's name: the margin,
        # the score, and what the win won
        det_en, det_ur, _ctx = _sp_result_detail(title[m.end(2):])
        if not det_en and m.group(3):
            n, unit = _sp_num(m.group(3)), m.group(4).lower()
            if not unit.endswith("s"):
                unit += "s"
            det_en, det_ur = f" by {n} {unit}", f" {n} {unit} se"
        # English keeps the richer sourced clause, so the vaguer "in the X"
        # would be a repeat; the Urdu line has no such clause unless the
        # result won something, so it keeps the competition.
        _w = "" if _ctx else where
        _wu = "" if " aur " in det_ur else where_ur
        en = f"{a} beat {b}{det_en}{_w}."
        ur = f"{_wu}{a} ne {b} ko{det_ur} hara diya."
        if det_ur.endswith("le li") or det_ur.endswith("jeet liya"):
            # the Urdu clause already carries its own verb
            _core, _, _extra = det_ur.partition(" aur ")
            ur = (f"{_wu}{a} ne {b} ko{_core} hara diya"
                  f"{(' aur ' + _extra) if _extra else ''}.")
        return _sp_out(en, ur, title, excerpt)

    m = SP_LEAD.search(title)
    if m:
        who, what = _sp_clean(m.group(1)), m.group(2).lower()
        team, rest = _sp_clean(m.group(3)), _sp_clean(m.group(4))
        en = f"{who}'s {what} helped {team} to {rest}."
        # "364-run lead over Hyderabad" -> "Hyderabad par 364 run ki lead"
        m_ov = re.match(r"([\d,]+)[- ]run\s+lead\s+over\s+(.+)$", rest, re.I)
        if m_ov:
            ur = (f"{who} ki {what} se {team} ne {m_ov.group(2)} par "
                  f"{m_ov.group(1)} run ki lead hasil ki.")
        else:
            ur = f"{who} ki {what} se {team} ne {rest} hasil ki."
        return _sp_out(en, ur, title, excerpt)

    m = SP_FIRST.search(title)
    if m:
        who, rank, rest = (_sp_clean(m.group(1)), m.group(2).lower(),
                           _sp_clean(m.group(3)))
        en = f"{who} became the {rank} {rest}{where}."
        rank_ur = {"first": "pehle", "fastest": "sab se tez",
                   "youngest": "sab se kam umr", "oldest": "sab se umr-rasida"
                   }.get(rank, "pehle")
        if " to " in rest:
            desc, feat = rest.split(" to ", 1)
            ur = (f"{who} {where_ur}{feat} tak pohanchne wale {rank_ur} "
                  f"{desc} ban gaye.")
        else:
            ur = f"{where_ur}{who} {rest} wale {rank_ur} khiladi ban gaye."
        return _sp_out(en, ur, title, excerpt)

    m = SP_LEADS.search(title)
    if m:
        who, team, ev = _sp_clean(m.group(1)), _sp_clean(m.group(2)), _sp_clean(m.group(3))
        en = f"{who} will lead {team} in {ev}."
        ur = f"{who} {ev} mein {team} ki qiyadat karenge."
        return _sp_out(en, ur, title, excerpt)

    m = SP_POWER.search(title)
    if m:
        who, n = _sp_clean(m.group(1)), m.group(2)
        team, rest = _sp_clean(m.group(3)), _sp_clean(m.group(4))
        en = f"{who}'s {n} took {team} to {rest}."
        ur = f"{who} ke {n} runs se {team} ne {rest} hasil kiya."
        return _sp_out(en, ur, title, excerpt)

    m = SP_LEADTO.search(title)
    if m:
        who, team, rest = (_sp_clean(m.group(1)), _sp_clean(m.group(2)),
                           _sp_clean(m.group(3)))
        return _sp_out(f"{who} led {team} to {rest}.",
                       f"{who} ki qiyadat mein {team} ne {rest} haasil kiya.",
                       title, excerpt)

    m = SP_RANK.search(title)
    if m:
        who, verb = _sp_clean(m.group(1)), m.group(2).lower()
        rank, what = m.group(3), _sp_clean(m.group(4))
        return _sp_out(f"{who} {verb} to {rank} in the {what}.",
                       f"{who} {what} mein {rank} par pohanch gaye.",
                       title, excerpt)

    m = SP_OUT.search(title)
    if m:
        who = _sp_fullname(_sp_clean(m.group(2)), src)
        _mate = _sp_clean(m.group(1) or "")
        who_ur = who
        if _mate:
            _mate = _sp_fullname(_mate, src)
            who, who_ur = f"{_mate} and {who}", f"{_mate} aur {who}"
        ev = _sp_clean(m.group(3))
        why = (m.group(4) or "").strip().lower()
        _are = "are" if _mate else "is"
        if why:
            return _sp_out(f"{who} {_are} out of {ev} with {why}.",
                           f"{who_ur} {why} ki wajah se {ev} se bahar ho gaye.",
                           title, excerpt)
        return _sp_out(f"{who} {_are} out of {ev}.",
                       f"{who_ur} {ev} se bahar ho gaye.", title, excerpt)

    m = SP_SQUAD.search(title)
    if m:
        who = _sp_clean(m.group(1))
        team = _sp_clean(m.group(2) or "")
        if team:
            return _sp_out(f"{who} is back in the {team} squad.",
                           f"{who} {team} squad mein wapas aa gaye.",
                           title, excerpt)
        return _sp_out(f"{who} is back in the squad.",
                       f"{who} squad mein wapas aa gaye.", title, excerpt)

    m = SP_RETIRE.search(title)
    if m:
        who, what = _sp_clean(m.group(1)), _sp_clean(m.group(2) or "").lower()
        what = what or "the game"
        return _sp_out(f"{who} announced retirement from {what}.",
                       f"{who} ne {what} se retirement ka elaan kar diya.",
                       title, excerpt)

    m = SP_APPOINT.search(title)
    if m:
        team, verb = _sp_clean(m.group(1)), m.group(2).lower()
        who, role = _sp_clean(m.group(3)), _sp_clean(m.group(4))
        # "set to appoint" has not happened yet - never report it as done
        if verb.startswith("set to"):
            return _sp_out(f"{team} are set to appoint {who} as {role}.",
                           f"{team} {who} ko {role} muqarrar karne wale hain.",
                           title, excerpt)
        return _sp_out(f"{team} {verb} {who} as {role}.",
                       f"{team} ne {who} ko {role} muqarrar kiya.",
                       title, excerpt)

    m = SP_PICK.search(title)
    if m:
        team, verb = _sp_clean(m.group(1)), m.group(2).lower()
        n, kind = _sp_num(m.group(3)), (m.group(4) or "").strip()
        series = _sp_clean(m.group(5) or "")
        what = re.sub(r"\s+", " ", f"{n} {kind} players").strip()
        if series:
            return _sp_out(f"{team} {verb} {what} for {series}.",
                           f"{team} ne {series} ke liye {what} chune.",
                           title, excerpt)
        return _sp_out(f"{team} {verb} {what}.",
                       f"{team} ne {what} chune.", title, excerpt)

    m = SP_BOWOUT.search(title)
    if m:
        who, verb = _sp_clean(m.group(1)), m.group(2).lower()
        ev = _sp_clean(m.group(3))
        return _sp_out(f"{who} {verb} {ev}.",
                       f"{who} {ev} se bahar ho gaye.", title, excerpt)

    m = SP_HOST.search(title)
    if m:
        where_, ev = _sp_clean(m.group(1)), _sp_clean(m.group(2))
        return _sp_out(f"{where_} will host {ev}.",
                       f"{where_} {ev} ki mezbani karega.", title, excerpt)

    m = SP_DRAW.search(title)
    if m:
        who = _sp_clean(m.group(1))
        return _sp_out(f"{who} were held to a draw{where}.",
                       f"{where_ur}{who} ka match barabar raha.",
                       title, excerpt)

    m = SP_WINS.search(title)
    if m and m.group(1).lower() not in ("the", "a"):
        who, what = _sp_clean(m.group(1)), _sp_clean(m.group(2))
        return _sp_out(f"{who} won the {what}.",
                       f"{who} ne {what} jeet liya.", title, excerpt)
    return None


def _ur_prep(s):
    """Read the English prepositions the Urdu way."""
    s = re.sub(r"\s+over\s+([A-Z][\w'\u2019-]*(?:\s+[A-Z][\w'\u2019-]*)?)",
               r" \1 par", s)
    s = re.sub(r"\s+against\s+([A-Z][\w'\u2019-]*(?:\s+[A-Z][\w'\u2019-]*)?)",
               r" \1 ke khilaf", s)
    return re.sub(r"\s+", " ", s).strip()


def _sp_out(en1, ur1, title, excerpt):
    """Add a second sourced detail - a score, a milestone or an innings."""
    en, ur = [en1], [_ur_prep(ur1)]
    tail = re.search(r",\s*([A-Z][\w’'-]*(?:\s+[A-Z][\w’'-]*){0,2})\s+"
                     r"(fifty|century|ton|hat-trick|five-for|double century)\b",
                     title)
    if tail:
        who2, feat = _sp_clean(tail.group(1)), tail.group(2).lower()
        en.append(f"{who2} scored a {feat} in the same match.")
        ur.append(f"Isi match mein {who2} ne {feat} banayi.")
    return en, ur


def sport_bullet(c):
    """One sourced EN+UR line for the sports card (owner 21 Nov).

    The sports card carries 3-5 stories, one line each, so it needs a single
    pair rather than a whole card frame. Same grounding gates as build():
    nothing is published that the headline does not say.
    """
    try:
        res = _frame_sport(c)
    except Exception:
        return None
    if not res or not res[0] or not res[1]:
        return None
    en = _sanitize([res[0][0]])
    ur = _sanitize([res[1][0]])
    if not en or not ur:
        return None
    en, ur = en[0], ur[0]
    if PLACEHOLDER_RX.search(en) or PLACEHOLDER_RX.search(ur):
        return None
    src_txt = c["title"] + " " + _dedateline(c.get("excerpt") or "")
    if _unsourced([en], src_txt):
        return None
    if not _grounded([en, ur], src_txt):
        return None
    return en, ur


BUILDERS = [
    (("sports",), _frame_sport),
    # war first: a conflict story must not be framed as a bandh or a road crash
    (("international_conflict",), _frame_conflict),
    (("traffic_disruption", "protest_major"), _frame_strike),
    (("accident_casualty", "missing_person"), _frame_casualty),
    (("fire_explosion",), _frame_fire),
    (("police_operation", "major_crime", "security_terror"), _frame_police),
    (("court_judgment",), _frame_court),
    (("govt_announcement",), _frame_govt),
    (("political_major",), _frame_politics),
    (("disaster_weather",), _frame_weather),
]


GARBLE_RX = re.compile(r"\b(from|by|at|to|against|upon) them\b", re.I)


def _drop_bad_pairs(en, ur):
    """Drop bullet pairs (same index in EN+UR) that are template garbage
    ('Police seized from them ...') or near-duplicates repeating one number."""
    keep, seen = [], []
    for i, b in enumerate(en):
        u = ur[i] if i < len(ur) else ""
        if GARBLE_RX.search(b) or GARBLE_RX.search(u):
            continue
        dig = set(re.findall(r"\d+(?:\.\d+)?", b))
        words = set(re.findall(r"\w+", b.lower()))
        dup = False
        for w2, d2 in seen:
            if dig and dig == d2 and words & w2 and \
               len(words & w2) / max(1, len(words | w2)) > 0.45:
                dup = True
                break
        if dup:
            continue
        seen.append((words, dig))
        keep.append(i)
    return [en[i] for i in keep], [ur[i] for i in keep if i < len(ur)]


# ---------------- Roman-Urdu headline converter -------------------------
UR_SAY = re.compile(r"\b(says?|said|claims?|claimed|alleges?|alleged|warns?|warned)\b", re.I)
UR_DEATH = re.compile(r"\b(killed|died|dead|drowned)\b", re.I)
UR_TO = re.compile(r"\bto\s+(set\s+up|establish|create|build|visit|meet|launch|open|"
                   r"inaugurate|start|begin|hold|organise|organize|discuss|review|ban|bar|"
                   r"approve|postpone|seek|demand|urge|release|arrest|seize|lead)\b", re.I)
TO_FUT = {"set up": "qaim karenge", "establish": "qaim karenge", "create": "qaim karenge",
          "build": "qaim karenge", "visit": "ka daura karenge", "meet": "se mulaqat karenge",
          "launch": "ka elan karenge", "open": "ka iftitah karenge",
          "inaugurate": "ka iftitah karenge", "start": "shuru karenge",
          "begin": "shuru karenge", "hold": "ka inqiad karenge",
          "organise": "ke intezam karenge", "organize": "ke intezam karenge",
          "discuss": "par guftugu karenge", "review": "ka jaiza lenge",
          "ban": "par pabandi lagayenge", "bar": "par pabandi lagayenge",
          "approve": "ki manzuri denge", "postpone": "ko moakhir karenge",
          "seek": "ki maang karenge", "demand": "ki maang karenge",
          "urge": "par zoor denge", "release": "ko riha karenge",
          "arrest": "ko giraftar karenge", "seize": "zabt karenge",
          "lead": "ki qayadat karenge"}
CAN_RX = re.compile(r"\b(can|could|may)\s+(submit|apply|file|register|vote|work|"
                    r"travel|attend|send|claim)\b", re.I)
CAN_V = {"submit": "jama", "apply": "darakhwast", "file": "dakhil", "register": "darj",
         "vote": "vote", "work": "kaam", "travel": "safar", "attend": "shirkat",
         "send": "bhej", "claim": "dawa"}
BEGIN_RX = re.compile(r"\b(begins|began|commences|commenced)\b", re.I)

UR_PAST = [
    (re.compile(r"\b(arrested|arrests|arrest)\b", re.I),
     lambda s, o: (f"{s} ne {o} ko giraftar kar liya." if _AGENT_RX.search(s)
                   else (f"{s} ko {o} ke silsile mein giraftar kiya gaya." if o
                         else f"{s} ko giraftar kiya gaya."))),
    (re.compile(r"\b(seized|seizes)\b", re.I),
     lambda s, o: (f"{s} ne {o} zabt kar liya." if _AGENT_RX.search(s)
                   else (f"{o} mein {s} zabt kiya gaya." if o
                         else f"{s} zabt kiya gaya."))),
    (re.compile(r"\b(won|wins)\b", re.I),
     lambda s, o: f"{s} ne {o or 'muqable'} mein kamyabi hasil ki."),
    (re.compile(r"\b(postponed|postpones)\b", re.I),
     lambda s, o: f"{s} ne {o} moakhir kar diya."),
    (re.compile(r"\b(discussed|discusses)\b", re.I),
     lambda s, o: f"{s} par guftugu hui." if not o else f"{s} ne {o} par guftugu ki."),
    (re.compile(r"\b(protested|protests|protest)\b", re.I),
     lambda s, o: f"{s} ne {o} ke khilaf ehhtejaj kiya."),
    (re.compile(r"\b(announced|announces|launched|launches|unveiled|unveils)\b", re.I),
     lambda s, o: f"{s} ne {o} ka elan kiya."),
    (re.compile(r"\b(approved|approves|cleared|clears|passed|passes)\b", re.I),
     lambda s, o: f"{s} ne {o} ki manzuri de di."),
    (re.compile(r"\b(banned|bans|barred|bars)\b", re.I),
     lambda s, o: f"{s} ne {o} par pabandi laga di."),
    (re.compile(r"\b(sought|seeks|demanded|demands)\b", re.I),
     lambda s, o: f"{s} ne {o} ki maang ki."),
    (re.compile(r"\b(opposed|opposes)\b", re.I),
     lambda s, o: f"{s} ne {o} ki mukhalifat ki."),
    (re.compile(r"\b(supported|supports|backed|backs)\b", re.I),
     lambda s, o: f"{s} ne {o} ki taid ki."),
    (re.compile(r"\b(visited|visits)\b", re.I),
     lambda s, o: f"{s} ne {o} ka daura kiya."),
    (re.compile(r"\b(met|meets)\b", re.I),
     lambda s, o: f"{s} ne {o} se mulaqat ki."),
    (re.compile(r"\b(resigned|resigns)\b", re.I),
     lambda s, o: f"{s} ne istifa de diya."),
    (re.compile(r"\b(released|releases)\b(?=\s+(?:water|funds|payments?|money)\b)", re.I),
     lambda s, o: f"{s} ne {o} chhoda."),
    (re.compile(r"\b(released|releases)\b", re.I),
     lambda s, o: f"{s} ne {o} ko riha kar diya."),
    (re.compile(r"\b(held|holds)\b(?=.*\b(for|over|in connection with)\b)", re.I),
     lambda s, o: f"{s} ko {o} ke silsile mein giraftar kiya gaya."),
    (re.compile(r"\b(held|holds)\b(?=.*\bin\b)", re.I),
     lambda s, o: (f"{s} ne {o} ka inqiad kiya." if _AGENT_RX.search(s)
                   else (f"{s} ko {o} giraftar kiya gaya." if o.rstrip().endswith(
                       ("mein", "par", "se", "ko", "ke baad", "ke liye"))
                         else f"{s} ko {o} ke silsile mein giraftar kiya gaya."))),
    (re.compile(r"\b(held|holds)\b", re.I),
     lambda s, o: f"{s} ne {o} ka inqiad kiya."),
    (re.compile(r"\b(released|releases)\b(?=.*\b(water|funds|payments?|money)\b)", re.I),
     lambda s, o: f"{s} ne {o} chhoda."),
    (re.compile(r"\b(inspected|inspects)\b", re.I),
     lambda s, o: f"{s} ne {o} ka muaina kiya."),
    (re.compile(r"\b(tackled|tackles)\b", re.I),
     lambda s, o: f"{s} ne {o} par karwai ki."),
    (re.compile(r"\b(offered|offers)\b", re.I),
     lambda s, o: f"{s} ne {o} ki peshkash ki."),
    (re.compile(r"\b(joined|joins)\b", re.I),
     lambda s, o: f"{s} {o} mein shamil ho gaye."),
    (re.compile(r"\b(flagged|flags)\b", re.I),
     lambda s, o: f"{s} ne {o} ko ujagar kiya."),
    (re.compile(r"\b(rejected|rejects)\b", re.I),
     lambda s, o: f"{s} ne {o} rad kar di."),
    (re.compile(r"\b(welcomed|welcomes)\b", re.I),
     lambda s, o: f"{s} ne {o} ka khairmaqdam kiya."),
    (re.compile(r"\b(congratulated|congratulates)\b", re.I),
     lambda s, o: f"{s} ne {o} ko mubarakbad di."),
    (re.compile(r"\b(signed|signs)\b", re.I),
     lambda s, o: f"{s} ne {o} par dastakhat kiye."),
    (re.compile(r"\b(allocated|allocates)\b", re.I),
     lambda s, o: f"{s} ne {o} allot kar di."),
    # NOTE: "sanctions/sanctioned" removed 18 Sep - noun-modifier trap
    # ("Russia sanctions bill") produced factually inverted Urdu.
    (re.compile(r"\b(transferred|transfers)\b", re.I),
     lambda s, o: f"{s} ne {o} ka tabadla kiya."),
    (re.compile(r"\b(assured|assures|promised|promises)\b", re.I),
     lambda s, o: f"{s} ne {o} ka yaqeen dilaya."),
    # NOTE: "targeted|targets" removed 24 Sep (same class as the 18 Sep sanctions
    # trap): "State targets 5 GW capacity" is an ASPIRATION, not criticism -
    # mapping it to "par tankeed ki" inverts the fact. Better no auto frame.
    (re.compile(r"\b(criticised|criticises|slammed|slams)\b", re.I),
     lambda s, o: f"{s} ne {o} par tanqeed ki."),
    (re.compile(r"\b(questioned|questions)\b", re.I),
     lambda s, o: f"{s} ne {o} par sawal uthaye."),
    (re.compile(r"\b(celebrated|celebrates|marked|marks|honoured|honours)\b", re.I),
     lambda s, o: f"{s} ko {o} par manaya gaya."),
    (re.compile(r"\b(inaugurated|inaugurates|opened|opens)\b", re.I),
     lambda s, o: f"{s} ne {o} ka iftitah kiya."),
    (re.compile(r"\b(completed|completes)\b", re.I),
     lambda s, o: f"{s} ne {o} mukammal kiya."),
    (re.compile(r"\b(discussed|discusses)\b", re.I),
     lambda s, o: f"{s} par guftugu hui."),
    (re.compile(r"\b(urged|urges)\b", re.I),
     lambda s, o: f"{s} ne {o} par zoor diya."),
    (re.compile(r"\b(cut|cuts)\b", re.I),
     lambda s, o: f"{s} ab {o} tak mehdood hai."),
    (re.compile(r"\b(cancelled|canceled|cancels|cancel)\b", re.I),
     lambda s, o: f"{s} ne {o} rad kar di."),
    (re.compile(r"\b(unites|united)\b", re.I),
     lambda s, o: f"{s} ne {o} ko milaya."),
    (re.compile(r"\b(suspended|suspends)\b", re.I),
     lambda s, o: f"{s} ne {o} muattal kar di."),
    (re.compile(r"\b(escaped|escapes)\b", re.I),
     lambda s, o: f"{s} {o} se bal-bal bache."),
    # ---- v4 templates (18 Sep, pool-starvation fix) ----
    (re.compile(r"\b(probed|probes|probe)\b", re.I),
     lambda s, o: f"{s} ne {o} ki janchn shuru ki."),
    (re.compile(r"\b(raided|raids|raid)\b", re.I),
     lambda s, o: f"{s} ne {o} par chhape maare."),
    (re.compile(r"\b(vetoes|vetoed|veto)\b", re.I),
     lambda s, o: f"{s} ne {o} veto kar diya."),
    (re.compile(r"\b(wished|wishes)\b", re.I),
     lambda s, o: f"{s} ne {o} ko badhai di."),
    (re.compile(r"\b(allows|allowed|lets|let|permits|permitted)\b", re.I),
     lambda s, o: _ijazat(s, o)),
    (re.compile(r"\b(participated|participates)\b", re.I),
     lambda s, o: f"{s} ne {o} mein shirkat ki."),
    (re.compile(r"\b(recalled|recalls)\b", re.I),
     lambda s, o: f"{s} ne {o} ko yad kiya."),
    (re.compile(r"\b(rises|gains|climbs)\b", re.I),
     lambda s, o: f"{s} {o} barha." if o else f"{s} barha."),
    (re.compile(r"\b(falls|drops)\b", re.I),
     lambda s, o: f"{s} {o} gira." if o else f"{s} gira."),
    (re.compile(r"\bcaught\b", re.I),
     lambda s, o: f"{s} ko {_ger(o)} pakda gaya."),
]


CITY_TAG = re.compile(r"^(Hyderabad|Secunderabad|Delhi|Chennai|Mumbai|Bengaluru|"
                      r"Telangana|India|World|New Delhi)\s*:\s*", re.I)


_TAGWORD = (r"(SIR|case|scam|row|probe|investigation|issue|matter|update|budget|"
            r"session|assembly|polls|election|scheme|mission|yatra|utsav)")


def _ur_clean_s(s):
    s = re.sub(r"([A-Za-z]+)[\'\u2019]s\b", r"\1 ke", s)   # China's Xi -> China ke Xi
    s = CITY_TAG.sub("", s.strip()).strip().rstrip(",")
    s = re.sub(r"\s+(to be|being|will be|would be|is|are|was|were|has|have|had)$",
               "", s, flags=re.I)
    # drop leading "Tag:" prefixes (e.g. "Telangana SIR: ...") - owner bans tags
    s = re.sub(r"^[A-Za-z0-9 .'\-]{2,26}\s" + _TAGWORD + r":\s*(?=[A-Za-z0-9].{12,})",
               "", s, flags=re.I)
    return _lex(s)


ATTRIB = r"\s*:\s*(CM|PM|BJP|BRS|TRS|AAP|EC|CBI|NIA|MEA|ED|SP|WHO|UN|officials?)\s*$"


def _ur_clean_o(o):
    o = o.strip().lstrip(",:")
    o = o.split(", to ")[0]
    o = re.sub(r"\s+soon\b", "", o, flags=re.I)
    o = re.sub(r"\s*:\s*(report|reports|sources?|says?|study)\s*$", "", o, flags=re.I)
    o = re.sub(ATTRIB, "", o, flags=re.I)          # trailing ": CM" attribution
    o = re.sub(r",\s*(calls?|calling|says?|saying|adding|adds|claims?)\s+.*$",
               "", o, flags=re.I)
    o = re.split(r",?\s*(?:seize|seizes|seized|recover|recovers|arrest|arrests|"
                 r"held|holds)\b", o, maxsplit=1)[0]   # cut at second verb cluster                  # trailing ", calls him ..." clause
    o = re.sub(r"^(in|at|near|to|into|from|around)\s+", "", o, flags=re.I)
    o = re.sub(r"\s+(in|during)\s+(early|morning|evening|late)\s+trade\s*$", "", o, flags=re.I)
    if len(o) > 45:
        parts, acc = [], ""
        for p in o.split(", "):
            if acc and len(acc) + 2 + len(p) > 60:
                break
            acc = p if not acc else acc + ", " + p
            parts.append(p)
        o = ", ".join(parts)
    return _lex(o.strip().rstrip(","))


# --- v4: English prepositions left inside converter output become Urdu
# postpositions placed AFTER their phrase ("for Telangana" -> "Telangana ke
# liye"). Quoted spans ('Made in India') are masked so names stay intact.
_UR_STOP = ("mein", "par", "ko", "ke", "ki", "ka", "se", "ne", "aur", "hai", "hain",
            "tha", "thi", "gaya", "gayi", "diya", "kiya", "karenge", "karega", "kar",
            "sakte", "sakti", "tak", "ab", "phir", "baad", "tehat", "liye", "saath",
            "zariye", "barha", "gira", "shuru", "manzoor", "pabandi", "elan", "jaiza",
            "zabt", "giraftar", "riha", "inqiad", "muaina", "karwai", "peshkash",
            "maang", "mukhalifat", "taid", "daura", "istifa", "mulaqat", "guftugu",
            "veto", "pakda", "ijazat", "shirkat", "jama", "darj", "dakhil", "vote",
            "kaam", "safar", "bhej", "dawa", "yad", "janchn", "chappe", "badhai",
            "denge", "di", "hui", "hua")
_PREP_MAP = [("in", "mein"), ("into", "mein"), ("at", "par"), ("on", "par"),
             ("for", "ke liye"), ("under", "ke tehat"),
             ("from", "se"), ("after", "ke baad"), ("before", "se pehle"),
             ("with", "ke saath"), ("by", "ke zariye"), ("across", "mein"),
             ("during", "ke dauran"), ("over", "par")]
_PREP_TERMS = r"|".join(p for p, _ in _PREP_MAP) + r"|of|to|and|or|that|which|who|as"


def _ur_postpo(line):
    """Token-scanner: English prep + its phrase -> phrase + Urdu postposition.
    O(n), no regex backtracking. Quoted spans masked ('Made in India')."""
    quotes = []

    def _mask(m):
        quotes.append(m.group(0))
        return f"\x00%d\x00" % (len(quotes) - 1)

    masked = re.sub(r"['\u2018][^'\u2019]{2,40}['\u2019]", _mask, line)
    stop = set(_UR_STOP)
    preps = {p for p, _ in _PREP_MAP}
    terms = stop | preps | {"of", "to", "and", "or", "that", "which", "who", "as"}
    toks = masked.split()
    out, i = [], 0
    pmap = dict(_PREP_MAP)
    while i < len(toks):
        low = toks[i].lower().strip(",.;:")
        if low == "to" and i + 1 < len(toks) and toks[i + 1][:1].isupper():
            low = "to"
            pmap = dict(pmap, to="ko")
        if low == "of" and i + 1 < len(toks) and toks[i + 1][:1].isupper():
            j = i + 1
            phrase = []
            while j < len(toks):
                tl = toks[j].lower().strip(",.;:")
                if tl in terms or toks[j].endswith(","):
                    break
                phrase.append(toks[j])
                j += 1
            if phrase:
                out.append(" ".join(phrase))
                out.append("ke")
                i = j
                continue
        if low in pmap and i + 1 < len(toks):
            j = i + 1
            phrase = []
            while j < len(toks):
                tl = toks[j].lower().strip(",.;:")
                if tl in terms or toks[j].endswith(","):
                    break
                phrase.append(toks[j])
                j += 1
            if phrase:
                out.append(" ".join(phrase))
                out.append(pmap[low])
                i = j
                continue
        out.append(toks[i])
        i += 1
    res = " ".join(out)
    res = re.sub(r"\s+and\s+", " aur ", res)
    res = re.sub(r"((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2}) par",
                 r"\1 ko", res)
    for i2, q in enumerate(quotes):
        res = res.replace("\x00%d\x00" % i2, q)
    return re.sub(r"\s{2,}", " ", res).strip()


NOUN_UR = [
    ("family members", "ghar wale"), ("documents", "kagazat"), ("officials", "ohdedar"),
    ("official", "ohdedar"), ("houses", "ghar"), ("house", "ghar"), ("adult", "baligh"),
    ("hearings", "sunwai"), ("hearing", "sunwai"), ("petition", "darkhwast"),
    ("plea", "darkhwast"), ("investigation", "janchn"), ("inquiry", "janchn"),
    ("probe", "janchn"), ("raids", "chhape"), ("raid", "chhapa"), ("meeting", "baithak"),
    ("talks", "guftugu"), ("agreement", "muahida"), ("scheme", "skim"),
    ("roads", "sadkein"), ("road", "sadak"), ("water", "paani"), ("rains", "barish"),
    ("rain", "barish"), ("floods", "seelab"), ("flood", "seelab"),
    ("victims", "mutasireen"), ("victim", "mutasir"),
    ("drought-prone", "sokha se mutasir"), ("drought", "sokha"),
    ("regions", "ilaqon"), ("region", "ilaqa"), ("own", "apni"),
    ("youth", "nojawan"), ("removal", "barkhtarfi"), ("Assembly", "Assembly"),
    ("workers", "karkunon"), ("worker", "karkun"),
    ("prayers", "duayen"), ("prayer", "dua"),
    ("warning", "intiba"), ("farmers", "kisan"), ("farmer", "kisan"),
    ("students", "talba"), ("jobs", "nokriyan"), ("job", "nokri"),
    ("prices", "qeematein"), ("price", "qeemat"), ("elections", "intekhabat"),
    ("election", "intekhab"), ("constituencies", "halqe"), ("constituency", "halqa"),
    ("opposition", "appozishan"), ("weather", "mausam"), ("Government", "Sarkar"),
    ("government", "sarkar"), ("Govt", "Sarkar"), ("govt", "sarkar"),
    ("heavy", "bhaari"), ("light", "halki"), ("morning", "subah"),
    ("evening", "shaam"), ("night", "raat"), ("bail", "zamanat"),
]
_LOAN_MASK = ["work from home", "red alert", "press meet", "chief minister",
              "prime minister", "high court", "supreme court", "train protection"]


def _lex(text):
    for en, ur in _LOAN_MASK and NOUN_UR:
        text = re.sub(r"\b" + en.replace(" ", r"\s+") + r"\b", ur, text)
    text = re.sub(r"\b(\d+)L\b", r"\1 lakh", text)
    text = re.sub(r"\b(\d+(?:\.\d+)?)\s*cr\b", r"\1 crore", text)
    return text


def _alert_tmpl(s, o):
    col = re.search(r"\b(red|orange|yellow)\s+alert\b", o, re.I)
    dat = re.search(r"\b((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2})", o)
    when = f" {dat.group(1)} ko" if dat else ""
    return f"{s} mein{when} {col.group(1).lower()} alert jaari kiya gaya."


UR_END_OK = ("diya.", "di.", "kiya.", "ki.", "liya.", "kiye.", "kiye.", "hue.",
             "karenge.", "karega.", "kar.",
             "gaya.", "gayi.", "hua.", "hui.", "hai.", "hain.", "sakte.", "sakti.",
             "jayega.", "jayegi.", "hoga.", "hogi.", "raha.", "rahi.", "chuka.",
             "chuki.", "li.", "le.", "denge.", "chhoda.", "chhodenge.", "jeeta.",
             "jeeti.", "baar.", "shuru.", "mehdood.", "gaya.", "bache.", "pakda.",
             "munaqid.", "mila.", "mili.", "hua.", "hui.", "kahi.", "kaha.",
             "maare.", "maari.", "huye.", "huyi.", "gaye.", "karengi.",
             "pareshan.", "barqarar.", "jayenge.", "jayengi.", "honge.",
             "hongi.", "muntaqid.", "iftetah.", "kharidega.", "kharidenge.",
             "dega.", "kholega.", "kholenge.", "rokega.", "rokenge.",
             "barhayega.", "barhayenge.", "lagayega.", "lagayenge.",
             "nikala.", "lenge.", "nahi.", "chahiye.", "karegi.", "payega.",
             "rakha.", "rakhi.", "dein.", "dena.", "rakhte.", "dilaya.",
             "dilayi.", "kiya.", "kiyaa.")


_AGENT_RX = re.compile(r"\b(police|cops?|force|agency|agencies|CBI|NIA|ED|EOW|"
                       r"officials?|court|government|govt|department|cell|team)\b",
                       re.I)


_PP_TOK = {"ke", "liye", "tehat", "baad", "saath", "zariye", "mein", "par", "ko", "se"}


def _reorder(o):
    """Move head noun after its postposition phrase(s): Urdu word order.
    'paani Jurala mein X ke baad' -> 'Jurala mein X ke baad paani'."""
    toks = o.split()
    if toks and toks[0].lower().endswith("ing"):
        return o  # gerund-led object (caught taking...): keep as-is
    idx = next((i for i in range(len(toks) - 1)
                if toks[i + 1].lower() in _PP_TOK and toks[i].lower() not in _PP_TOK),
               None)
    if idx and len(toks[:idx]) <= 2 and len(toks) - idx >= 2:
        return " ".join(toks[idx:] + toks[:idx])
    return o


UR_GLOSS = {
    r"\bthermal power needs\b": "thermal bijli",
    r"\bthermal power\b": "thermal bijli",
    r"\bfamily properties\b": "ke xandaan ki jaidadon",
    r"\bhyperscale\b\s*": "",
    r"\bcapacity\b": "kshamata",
    r"\bparents\b": "waledain",
    r"\bgovernment support\b": "sarkari madad",
}


def _fin(line):
    # 24 Sep night: final safety polish for ALL converter outputs - pasted
    # headline English gets the established house translation before the gate.
    for pat, rep in UR_GLOSS.items():
        line = re.sub(pat, rep, line, flags=re.I)
    line = re.sub(r"  +", " ", line)
    line = _ur_postpo(line)
    return re.sub(r"(ke baad|ke liye|ke saath|ke tehat|ke zariye|mein|par|se) ko ",
                  r"\1 ", line)


def _ger(o):
    G = {"taking": "lete", "accepting": "lete", "receiving": "lete",
         "holding": "rakhte", "selling": "bechte", "buying": "kharidte"}
    w = o.split(" ", 1)
    if w and w[0].lower() in G:
        return G[w[0].lower()] + (" " + w[1] if len(w) > 1 else "")
    return o


_PP_END = ("ke baad", "ke liye", "se", "mein", "par", "ke saath", "ke tehat",
           "ke zariye")


def _ijazat(s, o):
    op = _ur_postpo(o)
    if op.endswith(_PP_END):
        return f"{s} ne {op} ijazat di."
    return f"{s} ne {op} ko ijazat di."



# ---------------------------------------------------------------- 26 Sep
# Machine translation fallback: EN headline -> Urdu script (Google gtx, no
# key, best-effort) -> natural Roman Urdu via the built-in transliterator.
# Used ONLY when the rule converter has no frame, and only if every check
# below passes; anything doubtful returns None (caller falls back to tag or
# drops the bullet). The story FACTS come from the EN verified headline; the
# Urdu line must mirror it - never invent.
_UR_C = {'\u0628':'b','\u067e':'p','\u062a':'t','\u0679':'t','\u062b':'s',
 '\u062c':'j','\u0686':'ch','\u062d':'h','\u062e':'kh','\u062f':'d',
 '\u0688':'d','\u0630':'z','\u0631':'r','\u0691':'r','\u0632':'z',
 '\u0698':'zh','\u0633':'s','\u0634':'sh','\u0635':'s','\u0636':'z',
 '\u0637':'t','\u0638':'z','\u0639':'a','\u063a':'gh','\u0641':'f',
 '\u0642':'q','\u06a9':'k','\u06af':'g','\u0644':'l','\u0645':'m',
 '\u0646':'n','\u0648':'v','\u06c1':'h','\u06be':'h','\u064a':'y',
 '\u06cc':'y','\u06ba':'n'}
_UR_DIA = {'\u064e':'a','\u0650':'i','\u064f':'u','\u0657':'o','\u0670':'a'}
_UR_PUNCT = "\u060c.;:!?()'\u00bb\u00ab \u06d4"


def _ur_word(core):
    out = []
    i = 0
    n = len(core)
    while i < n:
        ch = core[i]
        if i + 1 < n and core[i + 1] in _UR_DIA:
            if ch in _UR_C:
                out.append(_UR_C[ch] + _UR_DIA[core[i + 1]])
                i += 2
                continue
            i += 1
            continue
        if ch == '\u0627':                      # alif
            nxt = core[i + 1] if i + 1 < n else ''
            if not out and nxt == '\u0648':
                out.append('ow')
                i += 2
                if i < n and core[i] in ('\u06cc', '\u064a'):
                    out.pop()
                    out.append('owai' if core[i - 1:i] else 'ow')
                continue
            if not out:
                out.append('a')
            i += 1
            continue
        if ch == '\u0622': out.append('aa'); i += 1; continue
        if ch == '\u06d2': out.append('ai'); i += 1; continue
        if ch in ('\u0626', '\u0621', '\u0624', '\u0623'):
            out.append({'\u0626': 'i', '\u0624': 'u', '\u0623': 'a'}.get(ch, ''))
            i += 1
            continue
        if ch not in _UR_C:
            i += 1
            continue
        base = _UR_C[ch]
        if ch == '\u06be':                       # do-chashm h: aspirates prior
            i += 1
            continue
        if base == 'a':                           # ain
            out.append('a')
            i += 1
            continue
        nxt = core[i + 1] if i + 1 < n else ''
        nxt2 = core[i + 2] if i + 2 < n else ''
        if ch == '\u06c1' and nxt == '':
            out.append(''); i += 1; continue
        if nxt == '\u0627':
            long_a = nxt2 != '' and nxt2 not in _UR_PUNCT and i + 2 >= n - 1
            out.append(base + ('aa' if long_a else 'a'))
            i += 2
            continue
        if nxt == '\u06be':
            if nxt2 == '\u0627':
                out.append(base + 'ha'); i += 3; continue
            out.append(base + 'h'); i += 2; continue
        if nxt in ('\u06cc', '\u064a'):
            if nxt2 == '\u0627': out.append(base + 'iya'); i += 3; continue
            if nxt2 == '\u06d2': out.append(base + 'iye'); i += 3; continue
            if nxt2 == '':       out.append(base + 'i');  i += 2; continue
            out.append(base + 'i'); i += 2; continue
        if nxt == '\u06d2': out.append(base + 'e'); i += 2; continue
        if nxt == '\u0648':
            if nxt2 == '\u0627': out.append(base + 'oo'); i += 3; continue
            if nxt2 == '':       out.append(base + 'u');  i += 2; continue
            out.append(base + 'o'); i += 2; continue
        if nxt == '':
            if base == 'v': base = 'w'
            out.append(base + ('a' if ch == '\u0645' and i == n - 1 else ''))
            i += 1
            continue
        if base == 'v' and i == 0: base = 'w'
        out.append(base + 'a')
        i += 1
        continue
    return ''.join(out)


POLISH_PAIRS = (
    (" hu gaiy.", " ho gaye."), (" hu gaie.", " ho gaye."),
    (" hu gaiai.", " ho gayi."), (" hu geya.", " ho gaya."),
    ("ata he", "ata hai"), ("ati he", "ati hai"), ("ate he", "ate hain"),
    (" he", " hai"), (" hin", " hain"),
    (" kare gi", " karegi"), (" kare ga", " karega"),
    (" kiya giya", " kiya gaya"), (" kiya giye", " kiye gaye"),
    (" ho giya", " ho gaya"), (" gaiai", " gayi"),
    ("aafas ", "office "),
    ("manazori mal gaiy", "manzuri mil gayi"),
    ("manzuri mal gaiy", "manzuri mil gayi"),
    ("banad kar", "band kar"), ("baraaamad", "baramad"),
    ("kararahe", "kar rahe"), ("kararaha", "kar raha"),
    ("karata ", "karta "), ("karati ", "karti "), ("karate ", "karte "),
    ("karata.", "karta."), ("karati.", "karti."),
    ("asatidim", "stadium"), ("fanad", "funds"),
    ("pahanach", "pohanchn"), ("khaton ", "khatoon "),
    ("afaraad", "afrad"), ("malazamaan", "mulzamaan"),
    ("malak ", "maalik "), ("daraj kiya", "darj kiya"),
    ("bak ", "book "), ("hooiy ade", "hawai adda"),
    ("naiai ", "nayi "), (" khri ", "khadi "), ("hoiy", "hue"),
    ("meink", "mein k"),
    ("darakhat garane", "darakhat girne"))


def ur_to_roman(text):
    res = []
    for w in text.split():
        core = ''.join(c for c in w if c not in _UR_PUNCT)
        suf = '.' if ('.' in w or '\u06d4' in w) else ('?' if '?' in w else '')
        if core and any('\u0600' <= c <= '\u06ff' for c in core):
            res.append(_ur_word(core) + suf)
        elif core:
            res.append(w)
    s = ' '.join(res).replace('\u060c', ',')
    s = s.replace(' ki ', ' ke ').replace(' kah ', ' ke ')
    s = re.sub(r'\s+ga\b', 'ga', s)
    s = s.replace('hoie', 'hue').replace(' hoe', ' hue')
    s = re.sub(r'\bjae ga\b', 'jayega', s)
    s = (s.replace(' jaiaiga', ' jayega').replace(' aainada ', ' aanay walay ')
          .replace(' ku ', ' ko ').replace(' du ko', ' do ko').replace(' du ', ' do ')
          .replace(' min ', ' mein ').replace('Polis ', 'Police ')
          .replace(' polis ', ' police ').replace(' hakama ', ' hukm ')
          .replace(' aautar ranag rod ', ' outer ring road '))
    s = re.sub(r'\baali\b', 'aala', s)
    for _a, _b in POLISH_PAIRS:
        s = s.replace(_a, _b)
    return re.sub(r'\s+', ' ', s).strip()


_MT_CACHE = {}
_MT_BUDGET = [18]


MT_VERB_ENDS = {"diya","di","kiya","kiye","gaya","gayi","gaye","hue","hua","hui",
 "hai","hain","hoga","hogi","honge","liya","liye","jaiaiga","jayega","jaiga","jaie",
 "karega","karegi","bheja","bhej","diya","raha","rahi","rahe","tha","thi","the",
 "lete","maanga","maangi","bataya","batayi","uthaya","uthaye","mil","mili","mila",
 "mile","ja","ho","ki","kar","liye","die","kiya","huaa","jaye","lai","laye","dea"}


def mt_roman(title):
    """EN headline -> natural Roman Urdu via MT, or None (silent fallback).
    Acronyms are placeholder-protected so they ride through in Latin form;
    numbers may only mirror the title; the Urdu sentence must land on a
    real verb. Anything doubtful -> None -> caller tags or drops the bullet."""
    key = title.strip().lower()
    if key in _MT_CACHE:
        return _MT_CACHE[key]
    if _MT_BUDGET[0] <= 0:
        return None
    _MT_BUDGET[0] -= 1
    q = re.sub(r"\bquestions\b", "raises questions about", title.strip())
    ph = {}
    _EXCL = {"man", "woman", "men", "boys", "girls", "child", "children",
             "one", "two", "three", "four", "five", "six", "seven", "eight",
             "nine", "ten", "eleven", "twelve", "thirteen", "fourteen",
             "fifteen", "sixteen", "seventeen", "eighteen", "nineteen",
             "twenty", "dozen", "several", "many", "another", "over",
             "after", "before", "amid", "during", "near", "under",
             "within", "without", "without", "no", "not", "all", "any"}
    for i2, t in enumerate(dict.fromkeys(
            tok for tok in re.findall(r"\b[A-Z][A-Za-z.']{1,11}\b", q)
            if len(tok) >= 2
            and tok.lower().strip(".") not in _EXCL)):  # acronyms AND proper nouns ride through; common EN words get translated
        k2 = f"zq{i2}x"
        ph[k2] = t
        q = re.sub(r"\b" + re.escape(t) + r"\b", k2, q, count=1)
    try:
        import urllib.request
        import urllib.parse as _up
        u = ("https://translate.googleapis.com/translate_a/single?client=gtx"
             "&sl=en&tl=ur&dt=t&q=" + _up.quote(q))
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=8) as r:
            d = json.loads(r.read().decode())
        ur = ''.join(seg[0] for seg in d[0] if seg and seg[0])
    except Exception:
        _MT_CACHE[key] = None
        return None
    out = None
    try:
        if not ur or not any('\u0600' <= c <= '\u06ff' for c in ur):
            return None
        _uw = re.sub(r"[\u06d4.\s]+$", "", ur).split()[-1] if ur.split() else ''
        if _uw not in MT_VERB_UR:
            return None      # not landing on a real Urdu verb = suspect
        rom = ur_to_roman(ur)
        for k2, t in ph.items():
            if k2 not in rom:
                return None  # placeholder lost = structure damaged
            rom = rom.replace(k2, t)
        if re.search(r"zq\d+x", rom):
            return None
        # token repair: drifted spellings of lowercase title words
        # (belt->bilat, red->rid) are restored to the verified form
        _low = {t.lower() for t in re.findall(r"[A-Za-z][A-Za-z'.]+", title)
                if not t[:1].isupper() and len(t) >= 4}
        if _low:
            from difflib import SequenceMatcher as _SM

            def _cmp(x):
                y, prev = [], ""
                for ch in x:
                    if ch in "aeiou":
                        continue
                    if ch == prev:
                        continue
                    y.append(ch)
                    prev = ch
                return "".join(y)
            for rt in set(re.findall(r"[A-Za-z][A-Za-z'.]+", rom)):
                if rt.lower() in _low:
                    continue
                cand = [w for w in _low
                        if (_cmp(w) == _cmp(rt) and abs(len(w) - len(rt)) <= 3)
                        or _SM(w, rt.lower()).ratio() >= 0.82]
                if len(cand) == 1:
                    rom = re.sub(r"\b" + re.escape(rt) + r"\b",
                                 cand[0], rom, count=1)
        if not rom.endswith('.'):
            rom += '.'
        for _a, _b in POLISH_PAIRS:
            rom = rom.replace(_a, _b)
        rom = rom[0].upper() + rom[1:] if rom else rom
        if not (20 <= len(rom) <= 118):
            return None
        if ':' in rom or any('\u0600' <= c <= '\u06ff' for c in rom):
            return None
        if re.search(r'\b(shocker|tragic|horror|gruesome|bloodbath)\b',
                     rom, re.I):
            return None
        a = set(re.findall(r"\d+", rom))
        b = set(re.findall(r"\d+", title))
        _wd = {"one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
               "six": "6", "seven": "7", "eight": "8", "nine": "9",
               "ten": "10", "eleven": "11", "twelve": "12", "thirteen": "13",
               "fourteen": "14", "fifteen": "15", "sixteen": "16",
               "seventeen": "17", "eighteen": "18", "nineteen": "19",
               "twenty": "20", "thirty": "30", "forty": "40", "fifty": "50"}
        _tl = {w.lower() for w in re.findall(r"[A-Za-z]+", title)}
        _ok = b | {_wd[w] for w in _tl if w in _wd}
        if not a <= _ok or not b <= a:
            return None      # digits may only mirror the title
        out = rom
    finally:
        _MT_CACHE[key] = out
    return out



def urdu_headline(title):
    """Rule-based Roman-Urdu rendering of a headline; None when unsure."""
    t = title.strip().rstrip(".")
    # owner 26 Sep: major-accident + celebrity-death frames (neutral tone only)
    m = re.match(r"^(?:(\d{1,4})\s+(?:people\s+|persons?\s+|villagers?\s+|"
                 r"students?\s+|workers?\s+|pilgrims?\s+|devotees?\s+|"
                 r"passengers?\s+|children\s+|troops?\s+|constables?\s+)?)?"
                 r"(\d{1,4})\s*(?:people\s+)?(?:killed|dead|died|clipped)\s+in\s+"
                 r"(?:a\s+|an\s+|the\s+)?([a-z][a-z0-9 \-]{2,44}?)\s+"
                 r"(?:in|at|near|inside)\s+([A-Z][\w'\u2019 \-]{2,30}?)\.?$", t)
    if m:
        n = m.group(1) or m.group(2)
        ev = m.group(3).strip().lower()
        for _a, _b in (("train accident", "rail gaadi ka haadsa"),
                       ("road accident", "sadak haadsa"),
                       ("accident", "haadsa"), ("crash", "takrao"),
                       ("fire", "aag lagne"), ("stampede", "bhed chaal"),
                       ("collapse", "imarat girna"), ("blast", "dhamaka"),
                       ("firing", "firing"), ("drowning", "dubne")):
            if _a in ev:
                ev = ev.replace(_a, _b)
        pl = _ur_clean_o(m.group(4))
        if pl:
            _inj = re.search(r"(\d{1,4})\s*(?:others?\s+)?injured", t, re.I)
            tail = f", {_inj.group(1)} zakhmi" if _inj else ""
            return _fin(f"{pl} mein {ev} mein {n} afrad hlaak hue{tail}.")
    m = re.match(r"^((?:Veteran |National award[- ]winning |Academy Award[- ]winning |"
                 r"Renowned |Famed |Noted |Stalwart )*(?:Actor|Actress|Singer|Musician|"
                 r"Director|Cricketer|Player|Legend|Comedian|Writer|Poet|Justice|"
                 r"Former |Ex-|Chief Minister|CM|Minister|MLA|MP )*"
                 r"[A-Z][\w.\u2019'\- ]{2,34}?)"
                 r"\s+(?:dies at (\d{2,3})(?:\s*(?:years?|yrs?))?|dies|died|"
                 r"passed away|is no more|has died|expired)\.?$", t, re.I)
    if m:
        name = _ur_clean_s(m.group(1))
        age = m.group(2)
        if name and len(name.split()) >= 1 and len(name) <= 36:
            if age:
                return _fin(f"{name} {age} saal ki umr mein inteqal kar gaye.")
            return _fin(f"{name} ka inteqal ho gaya.")
    # 25 Sep morning round: sets-up-body, advisory-on, relief-to + shrink retry
    # 25 Sep: "Ctx: Special Buses From Place" transport frame
    m = re.match(r"^(.{4,55}?)[:,]\s*Special (?:Buses|Bus|Trains|Train|Services?)\s+From\s+([\w'\u2019 ]+)$", t, re.I)
    if m:
        ctx = m.group(1).strip()
        ctx = re.sub(r"\b(\w+\s+)?immersion\b", lambda g: (g.group(1) or "") + "visarjan", ctx, flags=re.I)
        ctx = re.sub(r"\bVisarjan\b", "visarjan", ctx)
        mode = "basen" if re.search(r"bus", m.group(0), re.I) else "gaadiyaan"
        place = _ur_clean_o(m.group(2))
        if place:
            return _fin(f"{ctx} ke liye {place} se khaas {mode} chalayi gayi hain.")
    m = re.match(r"^(.+?)\s+protests?\s+(?:across|in|at)\s+([A-Z][\w'\u2019\- ]{2,28}?)"
                 r"(?:,|\s+and\s+|\s+)seeking\s+(?:the\s+)?(.+?)\.?$", t, re.I)
    if m and len(m.group(1)) <= 34:
        s_ = _ur_clean_s(m.group(1))
        pl = _ur_clean_o(m.group(2))
        dm = m.group(3).split(",")[0].strip()
        dm = re.sub(r"\bCEC\b", "CEC", dm)
        dm = re.sub(r"\b(?:resignation|istifa)\b", "istifa", dm, flags=re.I)
        dm = re.sub(r"\bmurders?\b", "qatal", dm)
        dm = re.sub(r"\bstrike[sd]?\b", "haraotal", dm)
        dm = re.sub(r"\bloan\s+waiver\b", "karz maafi", dm, flags=re.I)
        dm = re.sub(r"\bcancel(l?ation)?\s+of\s", "ragti khatam karne ki ", dm, flags=re.I)
        dm = _ur_clean_o(dm)
        if s_ and pl and dm and len(dm) <= 30:
            return _fin(f"{s_} ne {pl} mein pradarshan kar ke {dm} ki maang ki.")
    # 25 Sep evening round: issue-order-to + rocks-on-road frames
    m = re.match(r"^(.+?)\s+issues?\s+order\s+to\s+register\s+"
                 r"(?:[Ss]ection\s+)?([\w.\-]+)\s+properties?\s+with\s+"
                 r"valid\s+(?:applications?|approvals?)\.?$", t)
    if m and len(m.group(1)) <= 36:
        s_ = _ur_clean_s(m.group(1))
        s_ = re.sub(r"(?i)\s*govt\.?$", " sarkar", s_)
        if s_:
            return _fin(f"{s_} ne dhara {m.group(2)} jaidadon mein sahi "
                        "aavedanon par registration ka aadesh diya.")
    m = re.match(r"^(?:Boulders|Rocks|Debris)\s+(?:crash\w*|fall(?:s)?|"
                 r"slid\w*|slide)\s+onto\s+(.+?)\s+in\s+"
                 r"([A-Z][\w'\u2019\-]*(?:\s+[A-Z][\w'\u2019\-]*)*)", t)
    if m:
        rd = m.group(1).lower()
        rd = re.sub(r"\bghat\b", "ghat", rd)
        rd = re.sub(r"\broads?\b", "sadak", rd)
        rd = re.sub(r"\bhighways?\b", "marg", rd)
        rd = _ur_clean_o(rd)
        pl = _ur_clean_o(m.group(2))
        if rd and pl:
            return _fin(f"{pl} ki {rd} par chattane gir gaye.")
    # 25 Sep: landslide-damage and resignation-demand frames (both seen live)
    m = re.match(r"^(?:major\s+)?landslide\s+(?:strikes|hits|buries|damages)\s+"
                 r"([\w'\u2019 ]+?)(?:,\s*(?:several|many|\d+)?\s*)?(?:houses?\s+"
                 r"(?:damaged|destroyed)[\w .]*)?(?:,\s*no casualties)?\.?$", t, re.I)
    if m:
        place = _ur_clean_o(m.group(1))
        place = re.sub(r"'s\b", " ke", place)
        if place and len(place) <= 30:
            return _fin(f"{place} mein bhousadke ki ghatna; kai ghar kshatigraat hue.")
    m = re.match(r"^(.+?)\s+seeks?\s+(.+?)'?s?\s+resignation\s+over\s+(.+?)\.?$",
                 t, re.I)
    if m and len(m.group(1)) <= 30 and len(m.group(2)) <= 32:
        who = _ur_clean_s(m.group(1))
        tgt = _ur_clean_o(m.group(2))
        why = m.group(3)
        why = re.sub(r"\bviolence\b", "hinsa", why, flags=re.I)
        why = re.sub(r"\bclash(es)?\b", "jharpe", why, flags=re.I)
        why = re.sub(r"\braze?\b", "aag", why, flags=re.I)
        why = why.split(",")[0].strip()
        why = _ur_clean_o(why)
        if who and tgt and len(why) >= 3:
            return _fin(f"{who} ne {tgt} se {why} par istifa ki maang ki.")
    m = re.match(r"^(?:[\w.\u2019'\-]+:\s*)?(.+?)\s+sets?\s+up\s+"
                 r"(?:a\s+|an\s+|the\s+)?(?:special\s+)?"
                 r"(?:([A-Z][\w\-]{2,14})\s+)?"
                 r"(body|bureau|committee|panel|task force|forum|cell|team)s?\s+for\s+(.+?)\.?$",
                 t, re.I)
    if m and len(m.group(1)) <= 38:
        s_ = _ur_clean_s(m.group(1))
        thing = {"body": "khaas samiti", "committee": "samiti", "panel": "samiti",
                 "task force": "khaas dal", "forum": "manch", "cell": "samiti",
                 "team": "khaas dal", "bureau": "karyalay"}[m.group(3).lower()]
        if m.group(2):
            thing = f"{m.group(2)} {thing}"
        pp = m.group(4).lower()
        pp = re.sub(r"\broads?\b", "sadak", pp)
        pp = re.sub(r"\bsafety\b", "suraksha", pp)
        pp = re.sub(r"\bbuses?\b", "bas", pp)
        pp = re.sub(r"\bmanagement\b", "prabandhan", pp)
        pp = re.sub(r"\bwomen\b", "mahilaon", pp)
        pp = re.sub(r"\bfarmers?\b", "kisano", pp)
        pp = re.sub(r"\blandowners?\b", "zameendaron", pp)
        pp = _ur_clean_o(pp)
        if s_ and pp:
            return _fin(f"{s_} ne {pp} ke liye {thing} gathit ki.")
    m = re.match(r"^(.+?)\s+(?:issue|issues|issued|release|releases|released|"
                 r"give|gives|given)\s+advisory\s+(?:on|for|regarding)\s+(.+?)\.?$",
                 t, re.I)
    if m and len(m.group(1)) <= 42:
        s_ = _ur_clean_s(m.group(1))
        o = m.group(2).lower()
        o = re.sub(r"\bidols?\b", "murtiyon", o)
        o = re.sub(r"\bheight\b", "unchai", o)
        o = re.sub(r"\blimits?\b", "seemaon", o)
        o = re.sub(r"\bganesh\b", "Ganesh", o)
        o = re.sub(r"\bimmersion\b", "visarjan", o)
        o = o.replace("murtiyon unchai", "murtiyon ki unchai")
        o = o.replace("unchai seemaon", "unchai ki seemaon")
        o = _ur_clean_o(o)
        if s_ and len(o) >= 5:
            return _fin(f"{s_} ne {o} par salah jari kar di.")
    m = re.match(r"^(.+?)\s+(?:provides?|provided|announces?|announced|"
                 r"offers?|offered)\s+relief\s+to\s+(.+?)\.?$", t, re.I)
    if m and len(m.group(1)) <= 40:
        s_ = _ur_clean_s(m.group(1))
        o = m.group(2).lower()
        mo = re.match(r"^(.+?)\s+(?:troubled|aggrieved|worried|affected)\s+by\s+"
                      r"(?:section\s+)?([\w.\-]+)$", o)
        if mo:
            secm = re.search(r"[Ss]ection\s+([\w.\-]+)", m.group(2))
            if secm:
                mo = (mo.group(1), secm.group(1))
            who = mo[0] if isinstance(mo, tuple) else mo.group(1)
            who = re.sub(r"\blandowners?\b", "zameendaron", who)
            who = re.sub(r"\bfarmers?\b", "kisano", who)
            who = re.sub(r"\bemployees?\b", "karmiyaron", who)
            who = re.sub(r"\bpeople\b", "logon", who)
            who = _ur_clean_o(who)
            if who:
                return _fin(f"{s_} ne dhara {mo[1]} se pareshan {who} ko "
                            "raahat di.")
        o = re.sub(r"\bfarmers?\b", "kisano", o)
        o = re.sub(r"\bstudents?\b", "vidyarthiyon", o)
        o = _ur_clean_o(o)
        if o:
            return _fin(f"{s_} ne {o} ke liye raahat ka elaan kiya.")
    # 24 Sep night round 2: begins-debate and "N things for X in Y" frames.
    m = re.search(r"(.{4,45}?)\s+(?:begins|begin|opens|opened|starts|started)\s+debate on\s+(.+)$", t, re.I)
    if m:
        s = _ur_clean_s(m.group(1))
        o = re.sub(r"\s+on\s+.*$", "", m.group(2))
        o = re.sub(r"\bcontroversial\b", "vivadasparast", o, flags=re.I)
        o = re.sub(r"\bbill\b", "vidheyak", o, flags=re.I)
        o = _ur_clean_o(o)
        if len(s) >= 4 and len(o) >= 5:
            return _fin(f"{s} ne {o} par bahas shuru kar di.")
    m = re.match(r"^(?:[\w.\u2019'\-]+:\s*)?(\d[\d,]*)\s+(.+?)\s+for\s+([\w'\u2019 ]+?)\s+in\s+([\w'\u2019 ]+?)\.?$", t)
    if m and len(m.group(2)) <= 40:
        thing = re.sub(r"\bdrinking water camps\b", "paani ke shivir", m.group(2), flags=re.I)
        thing = re.sub(r"\bcamps\b", "shivir", thing, flags=re.I)
        purpose = re.sub(r"\bimmersion\b", "visarjan", m.group(3), flags=re.I)
        place = _ur_clean_o(m.group(4))
        if place.isalpha() or " " in place:
            return _fin(f"{place} mein {purpose} ke liye {m.group(1)} {thing} lagaye gaye.")
    _Q = "[\'\u2018\u2019\"]"
    m = re.search(r"\bsays?\b(.+?)\bshould be\s*" + _Q + r"([^\'\u2019\"]+)" + _Q, t, re.I)
    if m:  # Xi says China, U.S. should be 'partners rather than rivals'
        s = _ur_clean_s(t[:m.start()])
        inner = m.group(2)
        X, _, Y = inner.partition(" rather than ")
        parts = [p.strip() for p in re.split(r",| and ", m.group(1).strip().strip(","))
                 if p.strip()]
        parts = ["America" if p.upper().strip(".") in ("U.S", "US", "USA", "U.S.A")
                 else p for p in parts]
        if len(s) >= 2 and len(parts) >= 2 and X:
            tail = (f"'{X.strip()}' hona chahiye, '{Y.strip()}' nahi." if Y
                    else f"'{X.strip()}' hona chahiye.")
            return _fin(f"{s} ne kaha ke {parts[0]} aur {parts[1]} ko " + tail)
    if re.search(r"\b(must|should|could|would)\s+be\b", t, re.I):
        return None  # modal-passive headlines: converter cannot render safely
    if re.search(r"\b(complains|complained|writes|wrote|objects|objected|"
                 r"appeals|appealed)\s+(to|against|before)\b", t, re.I):
        return None  # multi-verb complaint chain: unsafe to render
    # drop trailing person attribution (": South Korean President") so the
    # Urdu sentence never misattributes the action
    t = re.sub(r":\s*[A-Z][a-z]+(?: [A-Z][A-Za-z'\-]+){1,4}$", "", t).strip()
    m = re.match(r"^(?P<s>.+?)\s+(?P<v>deployed|commissioned|installed|positioned)"
                 r"\s+(?:on|at|in|near|across)?\s*(?P<loc>.+)$", t, re.I)
    if m and len(m.group("s")) >= 3 and len(m.group("loc")) >= 6:
        loc = _reorder(_ur_postpo(_ur_clean_o(m.group("loc"))))
        return _fin(f"{_ur_clean_s(m.group('s'))} {loc} par tainat kiya gaya.")
    m = UR_SAY.search(t)
    if m:
        s, clause = _ur_clean_s(t[:m.start()]), _ur_clean_o(t[m.end():])
        if len(s) >= 3 and len(clause) >= 12:
            return f"{s} ne kaha ke {clause}."
    m = UR_DEATH.search(t)
    if m:
        s = _ur_clean_s(t[:m.start()])
        PERSON = {"woman": "ek khatoon", "man": "ek shakhs", "person": "ek shakhs",
                  "people": "log", "persons": "log", "child": "ek bachcha",
                  "children": "bacche", "youth": "ek naujawan", "elderly": "ek buzugr"}
        low = s.lower()
        for k, v in PERSON.items():
            if low == k or low.startswith(k + " "):
                s = v + s[len(k):]
                break
        loc = re.search(r"\b(in|at|near)\s+(.{3,40})$", t, re.I)
        if len(s) >= 3:
            return f"{s} ki maut ho gayi" + (f" {loc.group(2).strip()} mein." if loc else ".")
    m = UR_TO.search(t)
    if m:
        s = _ur_clean_s(t[:m.start()])
        s = re.sub(r"\s+(likely|planning|plans|agrees|set|ready)$", "", s, flags=re.I)
        o = _reorder(_ur_postpo(_ur_clean_o(t[m.end():])))
        o = re.sub(r"\s+(today|tomorrow|this week|next week|amid [^,]*)$",
                   "", o, flags=re.I)
        key = m.group(1).lower()
        if len(s) >= 3 and len(o) >= 6:
            if key == "release" and \
               re.search(r"\b(water|funds|payments?|money)\b", t[m.end():], re.I):
                return _fin(f"{s} ne {o} chhodenge.")
            return _fin(f"{s} {o} {TO_FUT[key]}.")
    m = re.search(r"\b(placed|put|puts|issued|issues)\b[^,]*?\b(red|orange|yellow)\s+alert\b",
                  t, re.I)
    if m:
        s = _ur_clean_s(t[:m.start()])
        dat = re.search(r"\b((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2})", t)
        when = f" {dat.group(1)} ko" if dat else ""
        col = m.group(2).lower()
        if len(s) >= 3:
            between = t[m.end(1):m.start(2)].strip()
            if m.group(1).lower() in ("issued", "issues") and \
               re.match(r"^(a|an|the)?\s*$", between, re.I):
                loc = re.search(r"alert\s+(?:in|for|across)\s+([^,]+?)(?:\s+on\s+|\s*$)", t[m.start(2):])
                if loc:
                    return _fin(f"{s} ne {_lex(loc.group(1).strip())} mein{when} "
                                f"{col} alert jaari kiya.")
            return _fin(f"{s} mein{when} {col} alert jaari kiya gaya.")
    m = re.search(r"\b(to be|will be|was|were|is|are)\s+held\b", t, re.I)
    if m:
        s = _ur_clean_s(t[:m.start()])
        rest = t[m.end():]
        loc = re.search(r"\b(in|at|near|across)\s+([^,]+?)(?:\s+on\s+|\s*$)", rest)
        dat = re.search(r"\bon\s+((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2})", rest)
        if len(s) >= 3 and loc:
            when = f" {dat.group(1)} ko" if dat else ""
            return _fin(f"{s} {_lex(loc.group(2).strip())} mein{when} munaqid hoga.")
    m = CAN_RX.search(t)
    if m:
        s = _ur_clean_s(t[:m.start()])
        o = _ur_postpo(_ur_clean_o(t[m.end():]))
        # Urdu order: indirect object (postposition phrase) before direct object
        mm = re.match(r"^(?P<head>[A-Za-z0-9₹][A-Za-z0-9₹.'\-]*(?:\s+[A-Za-z0-9₹.'\-]+)*?)\s+"
                      r"(?P<pp>[A-Za-z0-9][A-Za-z0-9.'\-]*\s+(?:ke liye|ke tehat|ke baad|ke saath|ke zariye))$", o)
        if mm:
            o = f"{mm.group('pp')} {mm.group('head')}"
        if len(s) >= 3 and len(o) >= 6:
            return _fin(f"{s} {o} {CAN_V[m.group(2).lower()]} kar sakte hain.")
    m = BEGIN_RX.search(t)
    if m:
        s = _ur_clean_s(t[:m.start()])
        o = _ur_clean_o(t[m.end():])
        if len(s) >= 3:
            return _fin(f"{s} {o} shuru hui." if o else f"{s} shuru hui.")
    m = re.search(r"\b(sought|seeks)\b", t, re.I)
    if m and re.search(r"\b(dialogue|talks|truce|peace)\b", t[m.end():], re.I):
        s = _ur_clean_s(t[:m.start()])
        o = _reorder(_ur_postpo(_ur_clean_o(t[m.end():])))
        if len(s) >= 3 and len(o) >= 6:
            return _fin(f"{s} ne {o} ki khwahish zahir ki.")  # wanted talks, not demanded
    # ---- owner 24 Sep converter expansion (morning pool was 2/40) ----
    m = re.search(r"\b(arrives?|arrived|reaches?|reached)\s+(in|at)\b", t, re.I)
    if m:  # China's Xi arrives in Washington -> ... Washington pohanch gaye.
        s = _ur_clean_s(t[:m.start()])
        rest = t[m.end():]
        loc = re.split(r",|;|\bkicking\b|\bgets?\b|\bfor\b|\bwhere\b", rest)[0]
        loc = _ur_clean_o(loc.strip()).strip(" ,.")
        if len(s) >= 2 and loc:
            return _fin(f"{s} {loc} pohanch gaye.")
    m = re.search(r"\bcalls?\s+for\b(.+?)\b(removal|resignation|probe|ban|"
                  r"inquiry|enquiry)\b", t, re.I)
    if m:  # Opposition calls for CEC Gyanesh Kumar's removal
        s = _ur_clean_s(t[:m.start()])
        target = re.sub(r"[\'\u2019]s\b", "", m.group(1)).strip(" ,")
        target = _ur_clean_o(target)
        noun = {"removal": "barkhtarfi", "resignation": "istifa", "probe": "janach",
                "ban": "pabandi", "inquiry": "janach", "enquiry": "janach"}[m.group(2).lower()]
        if len(s) >= 3 and target:
            if noun == "istifa":
                return _fin(f"{s} ne {target} ke istife ka mutalba kiya.")
            return _fin(f"{s} ne {target} ki {noun} ka mutalba kiya.")
    m = re.search(r"\b(alert|warning)\s+issued\s+for\b", t, re.I)
    if m:  # Red warning alert issued for 4 Odisha districts
        s = _ur_clean_s(t[:m.start()])
        rest = t[m.end():]
        loc = re.split(r"\bas\b|,|;", rest)[0].strip()
        loc = _ur_clean_o(loc).strip(" ,.")
        if s and loc:
            return _fin(f"{loc} ke liye {s.lower()} jaari kiya gaya.")
    m = re.search(r"\bmarch(?:es|ed|ing)?\s+(?:to|towards)\b", t, re.I)
    if m:  # Odisha youth march to Assembly protesting errors in textbooks
        s = _ur_clean_s(t[:m.start()])
        rest = t[m.end():]
        dest = re.split(r",|\bprotesting\b|\bover\b|\bagainst\b|\bfor\b", rest)[0]
        dest = _ur_clean_o(dest.strip()).strip(" ,.")
        if len(s) >= 3 and dest:
            return _fin(f"{s} ne {dest} tak march nikala.")
    m = re.search(r"\bcloses?\b", t, re.I)
    if m and re.match(r"(?i)^(heavy|torrential|spell)?\s*(rain|rainfall|snow|storm|wind)",
                      t.strip()):
        s = _ur_clean_s(t[:m.start()])       # bhaari barish
        s = re.sub(r"(?i)^heavy\s+", "bhaari ", s)
        s = re.sub(r"(?i)^torrential\s+", "tez ", s)
        o = _reorder(_ur_postpo(_ur_clean_o(t[m.end():])))
        if len(s) >= 3 and o:
            return _fin(f"{o} ko {s} ki wajah se band kar diya gaya.")
    m = re.search(r"\bvisit(?:s|ed)?\b", t, re.I)
    if m and not re.search(r"\bto visit\b|\b(arrives?|arrived|reaches?|reached)\b",
                           t, re.I):
        s = _ur_clean_s(t[:m.start()])
        o = _reorder(_ur_postpo(_ur_clean_o(t[m.end():])))
        if len(s) >= 3 and o:
            if re.search(r"\b(mein|par|se|tak)$", o):
                return _fin(f"{s} ne {o} daura kiya.")
            return _fin(f"{s} ne {o} ka daura kiya.")
# 24 Sep: court-cluster patterns (SC upholds X's disqualification / rejects pleas)
    _QQ = "[\\'\u2019]"
    m = re.search("\\b(?:upholds|upheld)\\s+(.+?)" + _QQ + "s\\s+disqualification", t, re.I)
    if m and re.search("\\b(SC|Supreme Court|High Court|HC)\\b", t[:m.start()], re.I):
        who = _ur_clean_s(m.group(1))
        if len(who) >= 4 and " " in who.strip():
            return _fin(f"Adalat ne {who} ki ahliyat khatm karne ka faisla barkarar rakha.")
    m = re.search("\\brejects?\\s+pleas?\\s+(?:challenging|against)\\s+(.+)$", t, re.I)
    if m and re.search("\\b(SC|Supreme Court|High Court|HC)\\b", t[:m.start()], re.I):
        o = re.sub("([\\w\\-\\.]+)" + _QQ + "s\\s+", "\\1 ke ", m.group(1)).strip(" .,:;")
        o = _ur_clean_o(o)
        if len(o) >= 6:
            return _fin(f"Adalat ne {o} ke khilaf darkhastein mustarid kar dein.")
    # 24 Sep night: evening-pool patterns (targets-by-year, meets+assures,
    # seeks-probe, ready-for-bypoll). Same hard gates downstream; if the render
    # is not clean Urdu, bullet_quality kills the pick.
    m = re.search(r"\btargets?\s+(.+?)\s+by\s+(\d{4})\b", t, re.I)
    if m:  # Telangana targets 5 GW data centre capacity by 2029
        s = _ur_clean_s(t[:m.start()])
        o = _ur_clean_o(m.group(1)).strip(" .,:")
        o = re.sub(r"\bhyperscale\b\s*", "", o, flags=re.I)
        o = re.sub(r"\bcapacity\b", "kshamata", o, flags=re.I)
        if len(s) >= 3 and len(o) >= 5:
            return _fin(f"{s} ne {m.group(2)} tak {o} ka lakshya rakha.")
    m = re.search(r"\bmeets?\s+(.+?)[,;]\s+assures?\s+(.+)$", t, re.I)
    if m:  # Minister X meets Y's parents, assures government support
        s = _ur_clean_s(t[:m.start()])
        who = _ur_clean_o(m.group(1)).strip(" .,:")
        who = re.sub(r"\bparents\b", "waledain", who, flags=re.I)
        who = re.sub(r"[\u2019']s\s+", " ke ", who)
        thing = re.sub(r"\bgovernment support\b", "sarkari madad",
                       m.group(2).strip(" ."), flags=re.I)
        if len(s) >= 3 and "sarkari madad" in thing:
            sent = f"{s} ne {who} se mulaqat ki aur {thing} ka yaqeen dilaya."
            if len(sent) > 95:
                s2 = re.sub(r"^(Minister|MLA|MP|DyCM|CM|Deputy CM)\s+", "", s)
                sent = f"{s2} ne {who} se mulaqat ki aur {thing} ka yaqeen dilaya."
            return _fin(sent)
    m = re.search(r"\bseeks?\s+probe\s+into\s+(.+)$", t, re.I)
    if m:  # RS Praveen Kumar seeks probe into Revanth Reddy family properties ...
        s = _ur_clean_s(t[:m.start()])
        o = re.sub(r"\s+under\s+GO\s*\d+.*$", "", m.group(1), flags=re.I).strip(" .,:")
        o = re.sub(r"\bfamily properties\b", "ke xandaan ki jaidadon", o, flags=re.I)
        o = re.sub(r"\bproperties\b", "jaidadon", o, flags=re.I)
        o = re.sub(r"\bfamily\b", "xandaan", o, flags=re.I)
        o = _ur_clean_o(o)
        if len(s) >= 3 and len(o) >= 8:
            return _fin(f"{s} ne {o} ki jaanch ka mutalba kiya.")
    m = re.search(r"\bready for\s+([\w'\u2019 ]+?)\s+(?:bypoll|bye-?election)\b", t, re.I)
    if m:  # Danam Nagender ready for Khairatabad bypoll
        s = _ur_clean_s(t[:m.start()])
        place = _ur_clean_o(m.group(1)).strip(" .,:")
        if len(s) >= 3 and len(place) >= 4 and " " in s.strip():
            return _fin(f"{s} {place} ke up-chunav ke liye taiyaar hain.")
    m = re.search(r"\b(criticises|criticizes|criticised|criticized)\b", t, re.I)
    if m:
        s = _ur_clean_s(t[:m.start()])
        rest = t[m.end():]
        o = re.sub(r"\bfor\b.*$", "", rest)      # drop "for distributing ..." reason
        o = _ur_clean_o(o).strip(" ,.")
        if len(s) >= 3 and o:
            return _fin(f"{s} ne {o} par tanqeed ki.")
    _FUT = {"procure": "kharidega", "buy": "kharidega", "purchase": "kharidega",
            "build": "tameer karega", "start": "shuru karega", "begin": "shuru karega",
            "resume": "shuru karega", "hold": "muntaqid karega", "sign": "par dastakhat karega",
            "meet": "se mulaqat karega", "launch": "ka aghaaz karega",
            "open": "kholega", "ban": "par pabandi lagayega", "impose": "laagu karega",
            "raise": "barhayega", "give": "dega", "provide": "faraham karega",
            "release": "jaari karega", "appoint": "taqarrur karega",
            "transfer": "tabadil karega", "review": "ka jaiza lega",
            "seek": "talab karega", "allow": "ko ijazat dega", "stop": "rokega",
            "probe": "ki janach karega", "set up": "qaim karega"}
    m = re.search(r"\bto (" + "|".join(re.escape(k) for k in _FUT) + r")\b", t, re.I)
    if m and re.search(r"\b(urges?|says?|asks?|wants?|calls?|plans?|seeks?|aims?|"
                       r"hopes?|warns?|tells?|orders?|advises?|likely|set|ready|"
                       r"agree[sd]?|refuses?|refused)\b", t[:m.start()], re.I):
        m = None  # embedded infinitive ("urge firms TO ALLOW") - main verb rules
    if m:  # Telangana to procure coal from Coal India ...
        key = m.group(1).lower()
        s = _ur_clean_s(t[:m.start()])
        o = _ur_postpo(_ur_clean_o(t[m.end():]))
        fv = _FUT[key]
        if len(s) >= 3:
            if re.search(r"\b(aur|and)\b", s):
                fv = re.sub(r"(karega|kharidega|dega|kholega|rokega|lagayega|"
                            r"barhayega|jaari karega|tameer karega|qaim karega|"
                            r"muntaqid karega|taqarrur karega|tabadil karega|"
                            r"laagu karega|faraham karega|lega|karega)$",
                            lambda x: x.group(0).replace("ega", "enge").replace("arega", "arenge").replace("lega", "lenge"), fv)
            if o:
                if key == "sign":
                    return _fin(f"{s} {o} {fv}.")
                if key in ("allow", "meet", "probe", "review", "ban"):
                    return _fin(f"{s} {o} {fv}.")
                return _fin(f"{s} {o} {fv}.")
            return _fin(f"{s} {fv}.")
    m = re.search(r"\bto be (signed)\b", t, re.I)
    if m:  # passive infinitive - Urdu MUST be passive future, never "X ne ..."
        # other "to be X-ed" verbs fall through: the ur-passive-mismatch gate
        # rejects agentive Urdu for them, so nothing broken can ship.
        _pv = {"signed": "dastakhat kiye jayenge",
               "launched": "shuru kiya jayega",
               "held": "muntaqid hoga",
               "announced": "ka elan kiya jayega",
               "released": "jaari kiya jayega",
               "inaugurated": "ka iftetah kiya jayega",
               "completed": "mukammal hoga",
               "finished": "mukammal hoga"}[m.group(1).lower()]
        s = _ur_clean_s(t[:m.start()])
        o = t[m.end():].strip()
        dm = re.search(r"\bon\s+(\w+)\s+(\d{1,2})\b", o)   # on December 16
        when = f"{dm.group(2)} {dm.group(1)} ko" if dm else ""
        loc = re.sub(r"\bon\s+\w+\s+\d{1,2}\b", "", o).strip(" ,.")
        loc = _reorder(_ur_postpo(_ur_clean_o(loc))) if loc else ""
        if len(s) >= 3:
            out = s
            if when:
                out += f" par {when}" if _pv.startswith("dastakhat") else f" {when}"
            if loc:
                out += f" {loc}"
            return _fin(f"{out} {_pv}.")
    m = re.search(r"\b(offers?|offered)\s+(prayers?|duas?)\b", t, re.I)
    if m:  # "KTR offers prayers at X pandal in Hyderabad" -> proper single clause
        s = _ur_clean_s(t[:m.start()])
        o = _reorder(_ur_postpo(_ur_clean_o(t[m.end():])))
        o = re.sub(r"^(?:duayen|prayers?)\s+", "", o)
        o = re.sub(r"\s+par\b", "", o)
        o = re.sub(r"\s+\S+ mein$", "", o)      # drop trailing "<City> mein"
        o = o.strip(" ,")
        if len(s) >= 3:
            return _fin(f"{s} ne {o} mein duayen ki." if o
                        else f"{s} ne duayen ki.")
    for rx, fn in UR_PAST:
        m = rx.search(t)
        if not m:
            continue
        _rest = t[m.end():]
        if _rest.lstrip().startswith(":"):
            continue  # verb sits in a colon label ("X Probe: ..."), not a sentence verb
        if "," in _rest or len(_rest) > 62:
            continue  # compound multi-clause object: template cannot fold it safely
        s = _ur_clean_s(t[:m.start()])
        o = _reorder(_ur_postpo(_ur_clean_o(t[m.end():])))
        if len(s) < 3:
            continue
        if len(o) < 4 and rx.pattern.find("discussed") == -1:
            continue
        return _fin(fn(s, o))
    return None


PLACEHOLDER_RX = re.compile(
    r"\b(?:at|in|near|for)\s+the\s+area\b|\bthe area mein\b|"
    r"\ban incident\b|\ba incident\b", re.I)


# Neutral reporting vocabulary a template is allowed to use. ANY other
# content word in an English bullet must come from the story itself.
SAFE_WORDS = {
    "about", "according", "action", "added", "after", "against", "ahead",
    "connection", "relate", "relates", "related", "underway",
    "behind", "case", "remarks", "decision",
    "also", "among", "another", "area", "around", "assembly",
    "authorities", "awaited", "been", "before", "began", "begun", "being",
    "between", "both", "came", "come", "could", "data", "department",
    "details", "development", "during", "each", "early", "event", "filed",
    "follow", "following", "found", "from", "further", "government", "have",
    "held", "here", "high", "however", "include", "including", "incident",
    "into", "issue", "issues", "itself", "just", "known", "large", "last",
    "late", "later", "latest", "least", "light", "like", "local", "made",
    "major", "make", "many", "meeting", "more", "most", "move", "much",
    "near", "number", "office", "official", "officials", "once", "only",
    "order", "other", "others", "over", "part", "people", "person",
    "persons", "place", "police", "present", "public", "reported",
    "reportedly", "reports", "residents", "response", "result", "said",
    "same", "says", "second", "several", "since", "some", "soon", "staff",
    "state", "statement", "still", "such", "take", "taken", "than", "that",
    "their", "them", "then", "there", "these", "they", "third", "this",
    "those", "three", "through", "time", "told", "took", "total", "under",
    "until", "updates", "upon", "used", "were", "what", "when", "where",
    "which", "while", "will", "with", "within", "without", "work", "would",
    "year", "years",
}


# A word counts as sourced when the story uses a plain synonym of it.
SYNONYM = {
    "died": ("killed", "dead", "death", "deaths"),
    "killed": ("died", "dead", "death", "deaths"),
    "dead": ("died", "killed", "death"),
    "injured": ("hurt", "wounded", "injuries"),
    "wounded": ("injured", "hurt"),
    "arrested": ("held", "arrest", "nabbed", "detained", "apprehended",
                 "custody", "booked"),
    "detained": ("held", "arrested", "custody"),
    "accused": ("suspect", "suspects", "arrested", "held", "accused"),
    "investigation": ("probe", "investigating", "inquiry", "enquiry",
                      "investigation"),
    "seized": ("seizure", "confiscated", "recovered"),
    "strike": ("protest", "stir", "agitation", "boycott", "bandh"),
    "protest": ("strike", "stir", "agitation", "demonstration"),
    "crash": ("collided", "collision", "accident", "hit", "rammed"),
    "blast": ("explosion", "exploded"),
    "explosion": ("blast", "exploded"),
    "fire": ("blaze", "fires"),
    "raids": ("raid", "inspections", "inspection", "searches"),
    "alert": ("warning", "alerts"),
    "warning": ("alert", "warn", "warned"),
    "demanding": ("demand", "demands", "demanded"),
    "students": ("student",),
    "became": ("becomes", "become"), "helped": ("helps", "help"),
    "scored": ("score", "scores", "scoring", "fifty", "century", "runs"),
    "took": ("takes", "take"), "won": ("win", "wins", "beat"),
    "beat": ("beats", "won", "win", "defeat", "defeated"),
    "lead": ("leads", "led", "captain"),
    "match": ("test", "trophy", "cup", "clash"),
    "officials": ("official", "officer", "officers"),
}


def _unsourced(bullets_en, source):
    """21 Nov owner: "we cannot post wrong news or half news".

    A card said "The union has begun a strike ... The union has asked the
    government for talks and a written resolution" about a story that was
    really MBBS students with no hostel. Nothing in it was sourced, and
    _grounded() missed it because it only checks digits and proper nouns -
    invented lower-case claims sailed through. Every content word must now be
    traceable to the story text.
    """
    low = (source or "").lower()
    for b in bullets_en:
        if b in FILLER_EN:
            continue
        for word in re.findall(r"[A-Za-z]{4,}", b.lower()):
            if word in SAFE_WORDS:
                continue
            if word in low:
                continue
            if len(word) >= 5 and word[:5] in low:
                continue        # plural/tense variation of a sourced word
            if len(word) >= 7 and word[:6] in low:
                continue
            if any(s in low for s in SYNONYM.get(word, ())):
                continue        # the story says the same thing another way
            return word         # this claim is not in the story
    return None


GENERIC_CAP = {
    "After", "Amid", "Before", "During", "Hours", "More", "Over", "Says",
    "Said", "Such", "That", "Their", "There", "These", "This", "Were",
    "What", "When", "While", "With", "Will", "Report", "Reports", "Latest",
    "News", "Update", "Updates", "Breaking", "Live", "Video", "Watch",
}


def build(candidate):
    """Return {'bullets_en':[3], 'bullets_ur':[3], 'frame':cat} or None."""
    cats = set(candidate.get("categories", []))
    for cat_set, fn in BUILDERS:
        if cats & set(cat_set):
            try:
                res = fn(candidate)
            except Exception:
                res = None
            if not res:
                continue
            en_r, ur_r = _extend(candidate, list(res[0]), list(res[1]))
            en_s, ur_s = _sanitize(en_r), _sanitize(ur_r)
            if en_s is None or ur_s is None:
                continue  # a bullet failed safety sanitisation - refuse frame
            en, ur = _drop_bad_pairs(en_s, ur_s)
            # 20 Nov owner: a bullet that says "at the area" / "an incident"
            # carries no information. Refuse the frame outright.
            if any(PLACEHOLDER_RX.search(b or "") for b in list(en) + list(ur)):
                continue
            src_txt = candidate["title"] + " " + _dedateline(candidate["excerpt"])
            if cats & {"fire_explosion", "accident_casualty"} and not _has_loc(src_txt) \
                    and not ("international_conflict" in cats
                             and CONFLICT_PLACE.search(src_txt)):
                continue  # casualty/fire stories must say WHERE (a war story
                # says where with a country - _has_loc only knows Indian towns,
                # so every foreign war report was refused here)
            ex_txt = _dedateline(candidate.get("excerpt", ""))
            if len(ex_txt) < 100:  # thin excerpt: bullets must carry key noun
                key = max((t for t in re.findall(r"[A-Za-z]+",
                           candidate["title"].lower()) if len(t) >= 8),
                          key=len, default="")
                # A bullet is specific enough if it names a proper noun from
                # the headline - _grounded() has already proved that noun is
                # real. That is the owner's test ("say WHERE"), and it lets a
                # correct paraphrase through: "Russia unleashes massive attack
                # on Kyiv" -> "Russia launched an attack on Kyiv". Headlines
                # with no proper noun still fall back to the longest word.
                proper = [t for t in re.findall(r"\b[A-Z][a-z]{3,}\b",
                                                candidate["title"])
                          if t not in GENERIC_CAP]
                named = any(p.lower() in b.lower()
                            or (len(p) >= 5 and p[:5].lower() in b.lower())
                            for p in proper for b in en)
                _stem = key[:6]
                if not named and key and not any(_stem in b.lower()
                                                 for b in en):
                    continue
            subst = len([b for b in en if b not in FILLER_EN])
            # 21 Nov: a war line that names the attacker, the weapon, the
            # toll AND the place is a complete report on its own - it must not
            # be refused for having only one substantive bullet. Likewise,
            # filler lines that asserted unsourced facts have been removed, so
            # many honest frames now carry a single sentence: one sentence
            # that names a place or a number is a real report.
            # "India beat Australia by 5 wickets." is 34 characters and is a
            # complete match report - sport is never padded to reach a floor.
            statement = ((bool(cats & {"political_major"})
                          and len(en[0]) >= 45)
                         or "international_conflict" in cats
                         or "sports" in cats)
            if subst == 1 and not statement:
                _only = [b for b in en if b not in FILLER_EN][0]
                if len(_only) >= 40 and (re.search(r"\d", _only) or
                                         _has_loc(_only)):
                    statement = True
            if subst < (1 if statement else 2):
                continue  # thin filler-only posts are refused
            # 21 Nov owner: "WHEN POSTING THIS TYPE OF NEWS GIVE MORE
            # DETAILS". This loop used to top every short card up to three
            # bullets with "More updates on this development will follow."
            # - a line that informs nobody. A card of two real sentences is
            # worth more than a card of one real sentence and two fillers,
            # and the owner has now objected to that padding twice.
            # Cards are no longer padded; frames supply real extra facts
            # (see _frame_conflict) or the card runs short.
            # 21 Nov owner: drop every contentless line once the card has
            # two real ones. AWAIT_EN is a legitimate last resort on a card
            # that genuinely has one fact; it is never a filler row next to
            # two facts that already stand on their own.
            if subst >= 2 and len(en) == len(ur):
                _keep = [i for i, b in enumerate(en) if b not in FILLER_EN]
                if len(_keep) != len(en):
                    en = [en[i] for i in _keep]
                    ur = [ur[i] for i in _keep]
            _bad = _unsourced(en, candidate["title"] + " " + ex_txt)
            if _bad:
                continue      # the bullet asserts something the story never said
            if en and ur and len(en) == len(ur) and \
               _grounded(en + ur, candidate["title"] + " " +
                         _dedateline(candidate["excerpt"])):
                return {"bullets_en": en, "bullets_ur": ur,
                        "frame": sorted(cats & set(cat_set))[0]}
    return None


# --------------------------------------------------------------------------
# Bullet-pair quality gate (17 Sep, owner-flagged card): never let a vague
# English bullet ("Supreme Court issued stay.") or a Roman-Urdu bullet that
# still carries English fragments ("youth to drive ...", "hands over ...",
# "'monitoring developments' of Russia") reach a card.
UR_EN_FUNC = re.compile(
    r"\b(to|of|and|the|for|from|by|in|at|on|over|with|after|before|is|are|"
    r"was|were|has|have|had|will|their|its|this|that)\b")
UR_EN_VERB = re.compile(
    r"\b(hands over|monitoring|to drive|to launch|to start|to boost|seeks|"
    r"urges|says|meets|held|holds|announces|launches|visits|expresses|"
    r"backs|targets|targeted|seized|arrested|arrests|detained|booked|"
    r"raided|injured|killed|missing|diverted|damaged|waterlogged|"
    r"dismissed|rejects|upholds|reinstated|suspended)\b")
UR_EN_BLACK = re.compile(
    r"\b(into|after|before|during|while|unless|until|although|though|despite|"
    r"allegedly|reportedly|apparently|must|been|being|within|without|against|has|have|had|of|"
    r"across|under|over|according|between|among|amid|flood|suspected"
    r"|adulterated|paste|catchment|waterlogged|adulteration|diverted"
    r"|flags|discusses|consults|resignation|opposition|changes|meets"
    r"|warns|urges|asks|tells|declines|accepts|rejecting)\b", re.I)
UR_ING_RX = re.compile(
    r"\b[a-z]{2,}ing\b(?!\s*(?:kar|ke|ki|ko|se|mein|par|ne)\b)")
UR_ING_OK = {"nothing", "something", "anything", "evening", "morning", "meeting",
             "hearing", "building", "painting", "reading", "writing", "drawing",
             "singing", "spring", "thing", "working"}
VAGUE_EN = re.compile(
    r"(issued (a )?stay|gave (a )?statement|took action|expressed "
    r"(shock|concern|grief)|issued (an )?order|made (an )?announcement)\.?$|"
    r"(issued (a )?stay (against|of)[^.]*\.?|issued orders on .*without.*)")


# Roman-Urdu function words, verb endings and the loans our converters emit.
# A lowercase Latin word NOT in this set (and not a name that also appears in
# the EN bullet) is pasted English. Owner-approved house-style loans are IN
# deliberately (march, alert, data, centre, thermal, power, coal, jail ...).
def _urdi_vocab_auto():
    """Words the GENERATOR itself can emit: every lowercase word inside the
    non-regex string literals of this file (UR f-string templates, lexicon
    values). A UR bullet word that is lowercase, NOT in this set, and not a
    capitalized name shared with the EN bullet = pasted raw-headline English."""
    voc = set()
    try:
        src = open(__file__, encoding="utf-8").read()
    except Exception:
        return voc
    _MARKS = {"ke", "ki", "ka", "ne", "se", "mein", "par", "ko", "tak",
              "hua", "gaya", "kiya", "diya", "liye", "hai", "hain", "baad",
              "wala", "wale", "zariye", "taraf", "jaari", "mutabiq"}
    for lit in re.findall(r'"([^"\n]{4,120})"', src) + re.findall(r"'([^'\n]{4,120})'", src):
        if "\\" in lit or "|" in lit:
            continue  # regex (escaped or alternation) strings: not vocabulary
        if " " not in lit:
            continue  # bare lexicon keys (both EN and UR side) are not evidence
        if not re.search(r"\b(ke|ki|ka|ne|se|mein|par|ko|tak|hua|gaya|kiya|diya|"
                         r"liye|hai|hain|baad|wala|wale|zariye|taraf|jaari|mutabiq)\b", lit):
            continue  # English sentences/docstrings have no Urdu function words
        toks = re.findall(r"[a-z][a-z'\u2019\-]{2,}", lit)
        for t in toks:
            voc.add(t.strip("'\u2019-"))
    return voc

URDI_VOCAB = _urdi_vocab_auto() | frozenset((
    'ke ki ka ne se mein me par ko tak bhi aur ya ki ek do teen char paanch panch\n'
    'sab har kuch kuchh bohat bahut zyada thoda kam abhi ab kal aaj\n'
    'hai hain tha thi the honge hongi hoga hogi ho hona hue hua hui\n'
    'raha rahi rahe rehta rehti rehte\n'
    'karta karti kare karte karne karna kiya kia kiya karwaya karvaaya karaya\n'
    'kardiya karliya karde kar dein diya de de dein denge dega degi di\n'
    'liya lee liye lenge lega legi le lein leti lete leta\n'
    'chahiye chahiyen chahie nahi na haan\n'
    'kaha kehte bolti bola bole bolen kahi kahoon\n'
    'jaata jaati jate jaa jaana jaane jayega jayenge jayegi aaya aayi aaye\n'
    'gaya gayi gaya gaye hua hua\n'
    'paa paata paati paate paya payi milta milti mile mili milenge mila mili\n'
    'liye baad pehle sath saath dwara zariye taraf karke hote karte tak\n'
    'ahem khabar khabrein shehar shahri qasba sooba mulk bhar\n'
    'siyasat siyasi siyast muttaliq eilan sarkari maashiyat maashiyaati\n'
    'faisla faislay faislon ihtijaj karrawai qanoon qanooni adlat\n'
    'judi harkat karobari mahol videshi mamlaat\n'
    'taza nazar\n'
    'elan aghaaz shuru shuruat muntaqid iftitah tabadla yaqeen dilaya\n'
    'sawal sawal uthaye manaya gaya jaari jari rawaigi bharosa\n'
    'khatm ahliyat faisla faisle barkarar mustarid darkhast darkhastein\n'
    'intekhab intekhabat hami samarthan\n'
    'kharidega kharidenge kharida bechta\n'
    'sarkar adalat police muntri mantri neta neta vidyarthi kisan naujawan\n'
    'nojawan khatoon shakhs aadmi bachcha bacche buzurg log mahila\n'
    'jail hirasat thanaa mukadma giraftar jaanch chhaapa chhapa\n'
    'duniya desh rajya sheher ilaqa zila wala wale wali wali\n'
).split())
URDI_VOCAB |= {"wala", "wale", "data", "centre", "kshamata", "thermal",
                 "bijli", "sarkari", "madad", "waledain", "up-chunav",
                 "visarjan", "shivir", "paani", "vivadasparast", "vidheyak",
                 "bahas", "giraftar", "sadak", "suraksha", "dhara",
                 "zameendaron", "pareshan", "raahat", "murtiyon",
                 "murti", "unchai", "seemaon", "khaas", "gathit",
                 "samiti", "manch", "kisano", "karmiyaron",
                 "logon", "vidyarthiyon", "traffic", "advisory", "bhousadke",
                 "ghatna", "kshatigraat", "kai", "hinsa", "istifa",
                 "maang", "basen", "chalayi", "khaas", "chattane", "aadesh",
                 "aavedanon", "sahi", "registration", "ghat", "mein", "pradarshan",
                 "haraotal", "qatal", "karz", "maafi", "rail", "prabandhan",
                 "afrad", "hlaak", "zakhmi", "inteqal", "umr",
                 "haadsa", "takrao", "dhamaka", "bhed",
                 "chaal", "aag", "lagne", "firing", "dubne",
                 "imarat", "girna", "saal", "bus", "bas", "karyalay"}
URDI_VOCAB = frozenset(t for t in URDI_VOCAB if len(t) >= 2)

# 25 Sep: sentence-case EN lead synthesizer for title-case feeds.
# Only used when the RAW title lead was flagged *solely* as titlecase garbage;
# the synthesized lead then runs through the SAME gates (no loosening).
_KEEP_EN = {"India", "Telangana", "Hyderabad", "Andhra", "Pradesh", "Ganesh",
            "Ganesha", "Malkajgiri", "Khairatabad", "Hussain", "Sagar",
            "Vijayawada", "Indrakeeladri", "Sikkim", "Rimbi", "Hubballi",
            "Khammam", "Jagtial", "Delhi", "Mumbai", "Chennai", "Goa",
            "Congress", "BJP", "TDP", "YSRCP", "AIMIM", "SUPREME", "Supreme",
            "High", "Court", "Government", "Section", "CEC", "ECI", "CBI",
            "ED", "IMD", "RBI", "US", "USA", "Pakistan", "China", "NHAI",
            "TG-TMARS", "Kerala", "Western", "Ghats", "Minister", "Panchayat",
             "Panchayati", "Municipal", "Corporation", "Mahesh", "KCR",
             "Chandrababu", "Naidu", "Revanth"}

def _sentcase(text):
    out = []
    for i, w in enumerate(text.split()):
        core = re.sub(r"[^\w'\u2019\-]", "", w)
        keep = (i == 0 or core in _KEEP_EN
                or core.rstrip("'s") in _KEEP_EN
                or (core.isupper() and 2 < len(core) <= 10)
                or any(ch.isdigit() for ch in core)
                or w.endswith(":"))
        out.append(w if keep else w.lower())
    r = " ".join(out)
    return r[:1].upper() + r[1:]

def en_headline(title):
    """Sentence-case EN lead mirroring the new converters; None if no rule."""
    t = title.strip().rstrip(".")
    t = re.sub(r"^([\w.\u2019'\-]+?):\s*", "", t)  # drop TG-TMARS-style prefix
    m = re.match(r"^(.+?)\s+sets?\s+up\s+(?:a\s+|an\s+|the\s+)?(?:special\s+)?"
                 r"(?:([A-Z][\w\-]{2,14})\s+)?(body|bureau|committee|panel|task force|"
                 r"forum|cell|team)s?\s+for\s+(.+?)\.?$", t)
    if m:
        name = f"{m.group(2)} " if m.group(2) else ""
        gov = "" if re.search(r"(?i)\b(govt|government)$", m.group(1)) else " Government"
        return _sentcase(f"{m.group(1)}{gov} set up {name}{m.group(3)} "
                         f"for {m.group(4)}.")
    m = re.match(r"^(.+?)\s+(?:issue|issues|issued|release|releases|released|"
                 r"give|gives|given)\s+advisory\s+(?:on|for|regarding)\s+(.+?)\.?$", t, re.I)
    if m:
        return _sentcase(f"{m.group(1)} issued an advisory on {m.group(2)}.")
    m = re.match(r"^(.+?)\s+issues?\s+order\s+to\s+register\s+(?:[Ss]ection\s+)?"
                 r"([\w.\-]+)\s+properties?\s+with\s+valid\s+"
                 r"(?:applications?|approvals?)\.?$", t)
    if m:
        return _sentcase(f"{m.group(1)} Government issued an order to register "
                         f"Section {m.group(2)} properties with valid approvals.")
    m = re.match(r"^(.+?)\s+(?:provides?|provided|announces?|announced|offers?|"
                 r"offered)\s+relief\s+to\s+(.+?)\.?$", t, re.I)
    if m:
        return _sentcase(f"{m.group(1)} provides relief to {m.group(2)}.")
    m = re.match(r"^(.+?)\s+protests?\s+(?:across|in|at)\s+([A-Z][\w'\u2019\- ]{2,28}?)"
                 r"(?:,|\s+and\s+|\s+)seeking\s+(?:the\s+)?(.+?)\.?$", t, re.I)
    if m:
        return _sentcase(f"{m.group(1)} protested across {m.group(2)} seeking "
                         f"{m.group(3).split(',')[0].strip()}.")
    m = re.match(r"^(?:Major\s+)?landslide\s+(?:strikes|hits|buries|damages)\s+"
                 r"([\w'\u2019 ]+?)(?:,\s*(?:several|many|\d+)?\s*)?"
                 r"(?:houses?\s+(?:damaged|destroyed)[\w .]*)?(?:,\s*no casualties)?\.?$",
                 t, re.I)
    if m:
        return _sentcase(f"Landslide strikes {m.group(1)}; several houses damaged.")
    m = re.match(r"^(?:Boulders|Rocks|Debris)\s+(?:crash\w*|fall(?:s)?|slid\w*|slide)\s+"
                 r"onto\s+(.+?)\s+in\s+([A-Z][\w'\u2019\-]*(?:\s+[A-Z][\w'\u2019\-]*)*)", t)
    if m:
        return _sentcase(f"Boulders crash onto {m.group(1)} in {m.group(2)}.")
    m = re.match(r"^(.+?)[,:]\s*Special (Buses|Bus|Trains|Train|Services?)\s+From\s+"
                 r"([\w'\u2019 ]+)$", t)
    if m:
        ctx = re.sub(r"\b[Ii]mmersion\b", "visarjan", m.group(1))
        return _sentcase(f"Special {m.group(2)} from {m.group(3)} "
                         f"for {ctx}.")
    if len(t) <= 95:
        return _sentcase(t)  # generic: same facts, sentence case; ALL gates re-run
    return None

def bullet_quality(en, ur):
    """Return list of reasons the EN/UR bullet pair is NOT publishable."""
    if not en or not ur:
        return ["empty-pair"]
    bad = []
    if len(en) > 95 or len(ur) > 118:
        bad.append("over-95-chars")
    if VAGUE_EN.search(en.strip()):
        bad.append("vague-english")
    if re.search(r"\b(shocker|shocking|bloodbath|horror|gruesome|gory|"
                 r"nightmare|barbaric|tragic|tragically)\b", en, re.I):
        bad.append("tone-tabloid")  # owner 26 Sep: correct reporting = neutral
    if len(en.strip()) < 50 and not re.search(r"\d", en):
        bad.append("thin-english")
    _tk = [t for t in en.split() if re.fullmatch(r"[A-Za-z][A-Za-z'\-]*", t)]
    _tc = sum(1 for t in _tk[1:] if t[0].isupper())
    if len(_tk) >= 6 and _tc / max(1, len(_tk) - 1) > 0.65:
        bad.append("en-titlecase-garbage")
    # owner 24 Sep 22:00: "backs anti-pollution", "illegal border crossing",
    # "hyperscale data capacity" - runs of raw English glued into Urdu = hard reject.
    _run = 0; _worst = 0; _unk = 0
    for _w0 in re.findall(r"[A-Za-z][A-Za-z'\-]*", ur):
        _l0 = _w0.lower().strip("'")
        if _l0 in URDI_VOCAB or (re.match(r"^[A-Z]", _w0) and _l0 in en.lower()):
            _run = 0; continue
        if any(ch.isdigit() for ch in _w0):
            _run = 0; continue
        _run += 1; _worst = max(_worst, _run); _unk += 1
    if _worst >= 2:
        bad.append("ur-english-run")
    elif _unk >= 2:
        bad.append("ur-english-paste")
    funcs = {m.group(1) for m in UR_EN_FUNC.finditer(ur)}
    if len(funcs) >= 2:
        bad.append("ur-english-fragments")
    if UR_EN_VERB.search(ur):
        bad.append("ur-english-verb-leftover")
    if UR_EN_BLACK.search(ur):
        bad.append("ur-english-blacklist")
    ings = [w for w in UR_ING_RX.findall(ur) if w.lower() not in UR_ING_OK]
    if ings:
        bad.append("ur-ing-leftover:" + ings[0])
    if re.search(r"\b(to|that|which|who|could|would|should|might|will|can|may|"
                 r"using|recalls|monitors|tracks|flips|after|before|with|under|"
                 r"across|during)\s+[a-z]{3,}", ur):
        bad.append("ur-english-clause")
    if re.search(r":\s+\S", ur) or ur.strip().endswith(":"):
        bad.append("ur-attribution-colon")
    if re.search(r"\b(par|ke|ki|ka|ko|se|mein|me)\s+\1\b", ur, re.I):
        bad.append("ur-particle-repeat")   # 26 Sep: "UNGA par par" class of stutters
    for tok in ("mein", "ke liye", "par ", " ko "):
        if ur.count(tok) >= 3:
            bad.append("ur-particle-repeat")
            break
    if not ur.strip().endswith(UR_END_OK):
        bad.append("ur-incomplete-sentence")
    # specifics rule 23 Sep: a bullet MUST name someone/something (capital
    # beyond the first word) or carry a number - kills filler like
    # "Police arrested one accused in connection with a case."
    caps = [t for i, t in enumerate(en.replace("'", "").split())
            if i > 0 and t[:1].isupper() and t[1:2].islower()]
    # owner 24 Sep: "to be signed/launched..." EN with agentive Urdu = reject
    if re.search(r"\bto be (signed|launched|held|announced|released|inaugurated|"
                 r"completed|finished)\b", en, re.I) and \
       re.search(r"\bne\b", ur) and \
       not re.search(r"\b(jayega|jayenge|jayegi|hoga|honge|hogi|wale hain|"
                     r"wala hai|kiya jaye|gaya|gaye)\b", ur):
        bad.append("ur-passive-mismatch")
    # postposition pile-up: "se ka elan", "mein ka", "par ka" - broken grammar
    if re.search(r"\b(se|mein|me|par|ko)\s+ka\s+(elan|elann|matlab|zikr)\b", ur) or \
       re.search(r"\b(se|mein|me|par|ko|tak)\s+(ka|ki|ke)\b", ur) or \
       re.search(r"\b(ko|tak|se|mein|par)\s+(ko|tak)\b", ur):
        bad.append("ur-postposition-stack")
    # date order mangling: "16 ko December par" / "16 December par ko"
    if re.search(r"\b\d{1,2}\s+ko\s+[A-Z][a-z]+\b", ur):
        bad.append("ur-date-order")
    # owner 24 Sep: "ne" and "mein" used in the wrong places - hard gate.
    # 1) "ne" glued after a quoted English word:  "Trump 'clearly' ne ..."
    if re.search(r"['\u2018\u2019\"]\s+ne\b", ur) or \
       re.search(r",[\s]*ne\b", ur):
        bad.append("ur-ne-after-quote-or-comma")
    # 2) inanimate subject + agentive "ne": "Barish ne ..." / "Report ne ..."
    m = re.search(r"^(.+?)\s+ne\b", ur)
    if m:
        # only the words right before "ne" (last comma segment, last 3 tokens):
        # "...gir gaya, ohdedaron ne" must NOT flag on the earlier "barish".
        _subj = " ".join(re.split(r"[,;]", m.group(1))[-1].strip().lower().split()[-3:])
        if re.search(r"\b(barish|toofan|aandhi|report|mamla|waqia|qanoon|bill|"
                     r"faisla|faisle|deal|agreement|video|film|movie|meeting|"
                     r"baithak|conference|scheme|yojana|plan|notice|circular|"
                     r"document|file|website|app|phone|machine|system|train|"
                     r"gaadi|bus|building|bayan|hukm|order|fta|pact|treaty|"
                     r"accord|contract|mou|notification|flyover|bridge|pul|"
                     r"road|sadak|metro|station|airport|hospital|school|"
                     r"college|factory|plant|dam|temple|masjid|church|mandir|"
                     r"stadium|tower|statue|monument)\b", _subj):
            bad.append("ur-ne-inanimate")
    # 3) agentive verb inside a "mein/me" clause with no passive marker:
    #    "Court mein kaha" must be "Court ne kaha" or "mein kaha gaya".
    for _sent in re.split(r"[.!?]", ur):
        if re.search(r"\b(mein|me)\b", _sent) and \
           re.search(r"\b(kaha|bataya|sunaya|elaan kiya?|manzuri di|"
                     r"ijazat di|hidaayat di|dawa kiya|maang ki|waada kiya)\b",
                     _sent) and \
           not re.search(r"\b(gaya|gayi|gaye|giya|kiya gaya|gaye|jaari|hui|hua)\b",
                         _sent):
            bad.append("ur-mein-agentive")
            break
    if not caps and not re.search(r"\d", en) and "'" not in en and \
       not re.search(r"\b(two|three|four|five|six|seven|eight|nine|ten|eleven|"
                     r"twelve|dozen|crore|lakh|percent|Rs|km)\b", en, re.I):
        bad.append("en-no-specifics")   # number-words count as specifics
    # Owner 27 Sep: "person arrested in the case" is not news. An
    # arrest/booking bullet that mentions a case must say WHICH case -
    # offence word, statute/section, or a number (year, section, case no).
    _el = (en or "").lower()
    if re.search(r"\barrest|\bheld\b|\bbooked\b|\bdetained\b|\baccused\b|"
                 r"\bsuspects?\b|\bculprits?\b", _el) and \
       re.search(r"\bcase\b|\bcases\b|\bcomplaint\b|\bf\.?i\.?r\.?\b|"
                 r"\bselsila\b", _el) and \
       not re.search(r"\d|\bmurder|\bdeath|\braide?s?\b|\btrap\b|\brape\b|"
                     r"\bsexual|\bminor\b|\bchild\b|\bcheat|\bfraud|\bcyber|"
                     r"\bextort|\bkidnap|\brob\b|\brobbery|\bdacoit|\btheft|"
                     r"\bstolen|\bsteal|\bdrug|\bnarcotic|\bsmuggl|\bgambl|"
                     r"\bbribe|\bvoting|\belection money|\bmoney\b|\bland\b|"
                     r"\bencroach|\bforged|\bfake\b|\bcounterfeit|\bfirearm|"
                     r"\bguns?\b|\bweapons?\b|\bblast|\bbomb|\baccident|"
                     r"\bhit\b|\bmissing|\bharass|\bcorrupt|\bmolest|"
                     r"\bassault|\bouriya|\battack|\barson|\bfire case|"
                     r"\bcheque|\bdishonou?r|\bpossession\b|\binsult|\bviolation|"
                     r"\bdefam|\bthreat|\bblackmail|\bchant|\bprotest|"
                     r"\brucksha|\bchain ?snatch|\bsnatch|\bpitch\b|"
                     r"\bact\b|\bsection\b|\blaws?\b|\bipc\b|\bcrpc\b|\bbns\b|"
                     r"\bndps\b|\bpocso\b|\bpmla\b|\bpoea\b|\bgovt orders?\b|"
                     r"\bsco\b|\bproclaimed\b|\bhistory ?sheet|\bowt\b|"
                     r"\bmurdered\b|\bkidnapped\b|\bharassment\b", _el):
        bad.append("en-case-unspecified")
    return bad
