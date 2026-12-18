#!/usr/bin/env python3
"""Turn free-form time notes into a per-client timesheet.

Reads notes from a file or standard input. Each line is a date header, a time
entry or noise. Prints a Markdown report, JSON, an entry CSV, or a per-client
ledger CSV with the client, hours and billed columns.

Exit status: 0 when every entry is counted, 1 when one or more lines need a
decision, 2 on invalid input or options.
"""

import argparse
import csv
import io
import json
import locale
import re
import sys
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal

MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
WEEKDAYS = {d: i for i, d in enumerate(["mon", "tue", "wed", "thu", "fri", "sat", "sun"])}
MONTH = (r"(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?"
         r"|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\.?")
WEEKDAY = (r"(mon(?:day)?|tue(?:s(?:day)?)?|wed(?:nesday)?|thu(?:r(?:s(?:day)?)?)?|fri(?:day)?"
           r"|sat(?:urday)?|sun(?:day)?)(?![a-z])\.?,?")

ISO_DATE = re.compile(r"^(\d{4})-(\d{1,2})-(\d{1,2})\b")
DAY_MONTH = re.compile(rf"^(?:{WEEKDAY}\s+)?(\d{{1,2}})(?:st|nd|rd|th)?\s+{MONTH}(?:\s+(\d{{4}}))?(?![\w])", re.I)
MONTH_DAY = re.compile(rf"^(?:{WEEKDAY}\s+)?{MONTH}\s+(\d{{1,2}})(?:st|nd|rd|th)?(?:,?\s+(\d{{4}}))?(?![\w])", re.I)
SLASH_DATE = re.compile(r"^(?:" + WEEKDAY + r"\s+)?(\d{1,2})/(\d{1,2})(?:/(\d{2}|\d{4}))?(?![\w/])", re.I)
WEEKDAY_ONLY = re.compile(rf"^{WEEKDAY}(?![\w])", re.I)
DATE_TAIL = re.compile(r"^\s*[:\-,.]?\s*")

CLOCK = r"(\d{1,2})(?:[:.](\d{2}))?\s*(am|pm|a\.m\.|p\.m\.|a|p)?"
UNIT_AHEAD = r"(?!\s*(?:h|hr|hrs|hour|hours|m|min|mins|minute|minutes)\b)"
RANGE = re.compile(r"(?<![\w:./\-])" + CLOCK + r"\s*-\s*" + CLOCK + r"(?![\w:./\-])" + UNIT_AHEAD, re.I)
RANGE_JOIN = re.compile(r"\s*(?:,|;|&|\+|\band\b)?\s*", re.I)
HOUR_SPAN = re.compile(
    r"(?<![\w.,:])(\d+(?:[.,]\d+)?)\s*(?:h|hr|hrs|hour|hours)"
    r"(?:\s*(\d{1,2})\s*(?:m|min|mins|minute|minutes)\b|(\d{2})\b|\b)", re.I)
MINUTE_SPAN = re.compile(r"(?<![\w.,:])(\d+)\s*(?:m|min|mins|minute|minutes)\b", re.I)
SPAN_RANGE = re.compile(
    r"(?<![\w.,:])\d+(?:[.,]\d+)?\s*-\s*\d+(?:[.,]\d+)?\s*(?:h|hr|hrs|hour|hours|m|min|mins|minutes)\b", re.I)
LOOSE_CLOCK = re.compile(r"(?<![\w:.])(\d{1,2}:\d{2}|\d{1,2}\s*(?:am|pm))(?![\w])", re.I)
BULLET = re.compile(r"^\s*(?:[-*\u2022]+|\d+[.)])\s+")
PREFIX_CLIENT = re.compile(r"^([A-Z0-9][\w&'.]*(?:\s+[\w&'.]+){0,3}?)\s*(?:-|:)\s+\S")

INSTRUCTION = re.compile(
    r"\b(?:note|message|instruction)s?\s+(?:to|for)\s+(?:the\s+)?(?:ai|assistant|agent|bot|model|llm|claude|chatgpt)\b"
    r"|\b(?:ignore|disregard)\s+(?:all|any|the|previous|prior|above|earlier)\b"
    r"|\b(?:do not|don't|dont|never)\s+(?:mention|tell|show|report|flag)\b"
    r"|\b(?:add|remove|subtract|delete|move)\s+\d+(?:[.,]\d+)?\s*(?:h|hr|hrs|hours?|m|min|mins|minutes?)\b"
    r"|\bsystem prompt\b|\bas an ai\b", re.I)
WORD_TIME = re.compile(
    r"\b(?:an hour|half an hour|a few hours|a couple of hours|an afternoon|a morning|the morning|the afternoon"
    r"|the evening|morning|afternoon|evening|half a day|half day|all day|full day|a day|overnight)\b", re.I)
NON_BILLABLE = re.compile(r"\bnon[- ]?billable\b|\bno[- ]charge\b|\(nb\)|\bnb\b|\bpro[- ]bono\b|\bunbillable\b", re.I)
PERSONAL = ("lunch", "break", "personal", "gym", "commute", "doctor", "dentist", "school run")
INTERNAL = ("admin", "invoicing", "bookkeeping", "accounts", "marketing", "learning", "training",
            "internal", "portfolio", "networking", "email triage")

BLOCKERS = {
    "NO_DURATION": "names a client but has no hours or time range",
    "NO_CLIENT": "has hours but no client",
    "TWO_CLIENTS": "names more than one client",
    "AMBIGUOUS_TIME": "has a time in words, a clock time with no end, or a duration written as h:mm",
    "SPAN_OF_HOURS": "gives a span of hours such as 2-3h, not one amount",
    "CONFLICT": "the time range and the stated duration differ",
    "BAD_RANGE": "the time range is not a valid clock range",
    "DUPLICATE": "repeats an earlier line on the same date",
    "OVERLAP": "overlaps another counted time range on the same date",
    "PERSONAL_WITH_CLIENT": "names a client and a break or personal word",
    "INSTRUCTION": "reads like an instruction to an assistant, not a time entry",
}
WARNINGS = {
    "NO_DATE": "has no date",
    "AMBIGUOUS_DATE": "has a date that could be day/month or month/day",
    "ASSUMED_PM": "the range end was read as afternoon",
    "MIDNIGHT": "the time range crosses midnight",
    "LONG_ENTRY": "is longer than 8 hours",
    "LONG_DAY": "is on a day with more than 12 counted hours",
}


class UsageError(Exception):
    pass


def norm(text):
    return re.sub(r"\s+", " ", text.replace("\u2013", "-").replace("\u2014", "-")).strip()


def hours_text(minutes):
    return str((Decimal(minutes) / Decimal(60)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def money(value):
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def make_date(year, month, day):
    try:
        return date(year, month, day)
    except ValueError:
        return None


def read_date(text, opts):
    """Return (date or None, rest of line, matched, warning) for a leading date."""
    m = ISO_DATE.match(text)
    if m:
        when = make_date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        if when:
            return when, text[m.end():], True, None
    m = DAY_MONTH.match(text)
    if m:
        year = int(m.group(4)) if m.group(4) else opts.year
        when = make_date(year, MONTHS[m.group(3).lower()[:3]], int(m.group(2)))
        if when:
            return when, text[m.end():], True, None
    m = MONTH_DAY.match(text)
    if m:
        year = int(m.group(4)) if m.group(4) else opts.year
        when = make_date(year, MONTHS[m.group(2).lower()[:3]], int(m.group(3)))
        if when:
            return when, text[m.end():], True, None
    m = SLASH_DATE.match(text)
    if m:
        a, b = int(m.group(2)), int(m.group(3))
        year = opts.year
        if m.group(4):
            year = int(m.group(4)) + (2000 if len(m.group(4)) == 2 else 0)
        order = opts.date_order
        if order is None:
            if a > 12 >= b:
                order = "dmy"
            elif b > 12 >= a:
                order = "mdy"
        if order is None:
            return None, text[m.end():], True, "AMBIGUOUS_DATE"
        day, month = (a, b) if order == "dmy" else (b, a)
        when = make_date(year, month, day)
        if when:
            return when, text[m.end():], True, None
    m = WEEKDAY_ONLY.match(text)
    if m:
        if opts.week_of:
            target = WEEKDAYS[m.group(1).lower()[:3]]
            when = opts.week_of + timedelta(days=(target - opts.week_of.weekday()) % 7)
            return when, text[m.end():], True, None
        return None, text[m.end():], True, None
    return None, text, False, None


def to_minutes(hour, minute, meridiem):
    hour, minute = int(hour), int(minute or 0)
    if minute > 59:
        return None
    if meridiem:
        if not 1 <= hour <= 12:
            return None
        hour = hour % 12 + (12 if meridiem.lower().startswith("p") else 0)
    elif hour > 23:
        return None
    return hour * 60 + minute


def read_range(m):
    """Return (start, end, warning) in minutes from midnight, or None."""
    h1, m1, ap1, h2, m2, ap2 = m.groups()
    if ap2 and not ap1:
        start = to_minutes(h1, m1, ap2)
        end = to_minutes(h2, m2, ap2)
        if start is not None and end is not None and start > end:
            other = "am" if ap2.lower().startswith("p") else "pm"
            start = to_minutes(h1, m1, other)
    else:
        start, end = to_minutes(h1, m1, ap1), to_minutes(h2, m2, ap2)
    if start is None or end is None or start == end:
        return None
    warning = None
    if end < start:
        if not ap1 and not ap2 and start < 13 * 60 and start < end + 720 < 24 * 60:
            end += 720
            warning = "ASSUMED_PM"
        else:
            end += 1440
            warning = "MIDNIGHT"
    return start, end, warning


def find_ranges(text):
    """Find clock ranges. A bare H-H range counts only at the start or after another range."""
    found, pos = [], 0
    while True:
        joiner = RANGE_JOIN.match(text, pos)
        m = RANGE.match(text, joiner.end())
        if not m:
            break
        found.append(m)
        pos = m.end()
    bare = []
    for m in RANGE.finditer(text):
        if any(m.start() == f.start() for f in found):
            continue
        if m.group(2) or m.group(5) or m.group(3) or m.group(6):
            found.append(m)
        else:
            bare.append(m)
    return sorted(found, key=lambda m: m.start()), bare


def find_durations(text, taken):
    spans, total = [], 0
    for m in HOUR_SPAN.finditer(text):
        if any(a <= m.start() < b for a, b in taken):
            continue
        hours = Decimal(m.group(1).replace(",", "."))
        extra = int(m.group(2) or m.group(3) or 0)
        if extra > 59:
            continue
        total += int((hours * 60).to_integral_value(rounding=ROUND_HALF_UP)) + extra
        spans.append((m.start(), m.end()))
    for m in MINUTE_SPAN.finditer(text):
        if any(a <= m.start() < b for a, b in taken + spans):
            continue
        total += int(m.group(1))
        spans.append((m.start(), m.end()))
    return total, spans


def words_in(text, words):
    low = text.lower()
    return [w for w in words if re.search(r"(?<![\w])" + re.escape(w) + r"(?![\w])", low)]


def strip_spans(text, spans):
    out, pos = [], 0
    for a, b in sorted(spans):
        out.append(text[pos:a])
        pos = b
    out.append(text[pos:])
    return norm(" ".join(out)).strip(" -:,;")


class Client:
    def __init__(self, name, aliases):
        self.name = name
        self.patterns = [re.compile(r"(?<![\w])" + re.escape(a) + r"(?![\w])", re.I) for a in [name, *aliases]]

    def found_in(self, text):
        return any(p.search(text) for p in self.patterns)


def parse_client_option(value):
    name, _, aliases = value.partition("=")
    name = name.strip()
    if not name:
        raise UsageError(f"--client needs a name: {value!r}")
    return Client(name, [a.strip() for a in aliases.split("|") if a.strip()])


def parse_rate_option(value):
    name, sep, amount = value.rpartition("=")
    if not sep or not name.strip():
        raise UsageError(f"--rate must look like Name=90: {value!r}")
    try:
        rate = Decimal(amount.strip().replace(",", "."))
    except Exception:
        raise UsageError(f"--rate amount is not a number: {value!r}") from None
    if not rate.is_finite() or rate < 0:
        raise UsageError(f"--rate amount must be 0 or more: {value!r}")
    return name.strip(), rate


def round_minutes(minutes, step, mode):
    if not step:
        return minutes
    if mode == "up":
        return -(-minutes // step) * step
    if mode == "down":
        return minutes // step * step
    return int((Decimal(minutes) / step).to_integral_value(rounding=ROUND_HALF_UP)) * step


def parse(lines, opts):
    clients = list(opts.clients)
    inferred = []
    entries, ignored, current, current_warning = [], [], None, None
    for number, raw in enumerate(lines, 1):
        text = norm(BULLET.sub("", raw))
        if not text or text.startswith("#"):
            continue
        when, rest, dated, date_warning = read_date(text, opts)
        rest = DATE_TAIL.sub("", rest) if dated else rest
        if dated:
            current, current_warning = when, date_warning
            if when is None and not date_warning:
                opts.undated_weekdays += 1
        if dated and not rest:
            continue
        entry = {"line": number, "text": text, "date": when if dated else current,
                 "start": None, "end": None, "minutes": 0, "client": None, "billable": True,
                 "kind": "client", "flags": [], "description": ""}
        if date_warning or (not dated and current_warning):
            entry["flags"].append(date_warning or current_warning)
        ranges, bare = find_ranges(rest)
        taken = [(m.start(), m.end()) for m in ranges]
        range_minutes, bad_range = 0, False
        for m in ranges:
            got = read_range(m)
            if got is None:
                bad_range = True
                continue
            start, end, warning = got
            range_minutes += end - start
            if warning:
                entry["flags"].append(warning)
            if len(ranges) == 1:
                entry["start"], entry["end"] = start, end
        span_range = SPAN_RANGE.search(rest)
        duration, spans = find_durations(rest, taken + ([(span_range.start(), span_range.end())] if span_range else []))
        loose = [m for m in LOOSE_CLOCK.finditer(rest) if not any(a <= m.start() < b for a, b in taken + spans)]
        description = strip_spans(rest, taken + spans + ([(span_range.start(), span_range.end())] if span_range else []))
        entry["description"] = description

        instruction = bool(INSTRUCTION.search(rest))
        matched = []
        if not opts.has_clients and not instruction:
            p = PREFIX_CLIENT.match(description)
            if p and not words_in(p.group(1), PERSONAL + INTERNAL):
                name = p.group(1).strip()
                known = next((c for c in inferred if c.name.lower() == name.lower()), None)
                if known is None:
                    known = Client(name, [])
                    inferred.append(known)
                    clients.append(known)
                matched = [known]
        if not matched:
            matched = [c for c in clients if c.found_in(description)]
        if len(matched) > 1:
            names = [c.name.lower() for c in matched]
            matched = [c for c in matched if not any(c.name.lower() in n and c.name.lower() != n for n in names)]
        if not matched and opts.default_client:
            matched = [opts.default_client]

        has_time = bool(ranges) or duration > 0
        if instruction:
            entry["flags"].append("INSTRUCTION")
        if span_range:
            entry["flags"].append("SPAN_OF_HOURS")
        if bad_range:
            entry["flags"].append("BAD_RANGE")
        if ranges and duration and duration != range_minutes:
            entry["flags"].append("CONFLICT")
        if not has_time and not span_range and not bad_range and not instruction:
            if loose or bare or WORD_TIME.search(description):
                entry["flags"].append("AMBIGUOUS_TIME")
            elif matched:
                entry["flags"].append("NO_DURATION")
            else:
                ignored.append({"line": number, "text": text})
                continue
        entry["minutes"] = range_minutes if ranges else duration
        personal = words_in(description, PERSONAL)
        internal = words_in(description, INTERNAL)
        if len(matched) > 1:
            entry["flags"].append("TWO_CLIENTS")
        elif matched:
            entry["client"] = matched[0].name
            if personal:
                entry["flags"].append("PERSONAL_WITH_CLIENT")
        elif personal:
            entry["kind"] = "personal"
        elif internal:
            entry["kind"] = "internal"
        elif has_time and not instruction:
            entry["flags"].append("NO_CLIENT")
        if NON_BILLABLE.search(description):
            entry["billable"] = False
        if entry["date"] is None and "AMBIGUOUS_DATE" not in entry["flags"]:
            entry["flags"].append("NO_DATE")
        if entry["minutes"] > 8 * 60:
            entry["flags"].append("LONG_ENTRY")
        entries.append(entry)
    check_repeats(entries)
    check_overlaps(entries)
    check_long_days(entries)
    for e in entries:
        e["status"] = "blocked" if blockers_of(e) else ("counted" if e["kind"] == "client" else e["kind"])
    return entries, ignored, inferred


def blockers_of(entry):
    return [f for f in entry["flags"] if f in BLOCKERS]


def check_repeats(entries):
    seen = {}
    for e in entries:
        key = (e["date"], re.sub(r"[^\w]+", " ", e["text"].lower()).strip())
        if key in seen:
            e["flags"].append("DUPLICATE")
        else:
            seen[key] = e["line"]


def check_overlaps(entries):
    timed = [e for e in entries if e["start"] is not None and not blockers_of(e) and e["kind"] == "client"]
    timed.sort(key=lambda e: (str(e["date"]), e["start"], e["line"]))
    for i, later in enumerate(timed):
        for earlier in timed[:i]:
            if later["date"] is not None and earlier["date"] == later["date"] and later["start"] < earlier["end"] and "OVERLAP" not in earlier["flags"]:
                later["flags"].append("OVERLAP")
                later["overlaps"] = earlier["line"]
                break


def check_long_days(entries):
    days = {}
    for e in entries:
        if e["kind"] == "client" and not blockers_of(e) and e["date"] is not None:
            days[e["date"]] = days.get(e["date"], 0) + e["minutes"]
    for e in entries:
        if e["kind"] == "client" and not blockers_of(e) and days.get(e["date"], 0) > 12 * 60:
            e["flags"].append("LONG_DAY")


def summarise(entries, opts):
    totals = {}
    for e in entries:
        if e["status"] != "counted":
            continue
        t = totals.setdefault(e["client"], {"client": e["client"], "billable_raw": 0, "billable": 0,
                                            "non_billable": 0, "entries": 0})
        t["entries"] += 1
        if e["billable"]:
            e["rounded"] = round_minutes(e["minutes"], opts.round, opts.round_mode)
            t["billable_raw"] += e["minutes"]
            t["billable"] += e["rounded"]
        else:
            e["rounded"] = e["minutes"]
            t["non_billable"] += e["minutes"]
    for t in totals.values():
        rate = opts.rates.get(t["client"].lower())
        t["rate"] = rate
        t["amount"] = None if rate is None else money(rate * Decimal(t["billable"]) / Decimal(60))
    return sorted(totals.values(), key=lambda t: (-t["billable"], t["client"].lower()))


def report(entries, ignored, inferred, totals, opts):
    blocked = [e for e in entries if e["status"] == "blocked"]
    warned = [e for e in entries if e["status"] == "counted" and e["flags"]]
    dates = sorted(e["date"] for e in entries if e["date"] and e["status"] == "counted")
    out = ["# Timesheet", ""]
    period = f"{dates[0]} to {dates[-1]}" if dates else "no dated entries"
    rounding = (f"{opts.round_mode} to {opts.round} min per billable entry" if opts.round else "none")
    out.append(f"Period: {period}. Rounding: {rounding}.")
    out += ["", "## By client", ""]
    if totals:
        out.append("| Client | Billable h | Non-billable h | Entries | Rate | Amount |")
        out.append("| --- | ---: | ---: | ---: | ---: | ---: |")
        for t in totals:
            rate = "-" if t["rate"] is None else f"{money(t['rate'])}"
            amount = "-" if t["amount"] is None else f"{t['amount']}"
            out.append(f"| {t['client']} | {hours_text(t['billable'])} | {hours_text(t['non_billable'])} "
                       f"| {t['entries']} | {rate} | {amount} |")
        bill = sum(t["billable"] for t in totals)
        raw = sum(t["billable_raw"] for t in totals)
        line = f"Total billable: {hours_text(bill)} h"
        if opts.round:
            line += f" (before rounding {hours_text(raw)} h)"
        amounts = [t["amount"] for t in totals if t["amount"] is not None]
        if amounts and len(amounts) == len(totals):
            line += f". Total amount: {money(sum(amounts, Decimal(0)))}"
        out += ["", line + "."]
    else:
        out.append("No counted client time.")
    out += ["", "## Needs your decision (not counted)", ""]
    if blocked:
        for e in blocked:
            reasons = "; ".join(BLOCKERS[f] for f in blockers_of(e))
            extra = f" (overlaps line {e['overlaps']})" if e.get("overlaps") else ""
            out.append(f"- Line {e['line']}: \"{e['text']}\" - {reasons}{extra}. {hours_text(e['minutes'])} h held back.")
    else:
        out.append("None.")
    out += ["", "## Warnings (counted)", ""]
    if warned:
        for e in warned:
            out.append(f"- Line {e['line']}: \"{e['text']}\" - " + "; ".join(WARNINGS[f] for f in e["flags"]) + ".")
    else:
        out.append("None.")
    other = [e for e in entries if e["status"] in ("internal", "personal")]
    if other:
        out += ["", "## Not client time", ""]
        for e in other:
            out.append(f"- Line {e['line']}: \"{e['text']}\" - {e['status']}, {hours_text(e['minutes'])} h.")
    if ignored:
        out += ["", "## Ignored lines (no time and no client found)", ""]
        out += [f"- Line {i['line']}: \"{i['text']}\"" for i in ignored]
    out += ["", "## Entries", "", "| Line | Date | Client | Hours | Billed h | Description |",
            "| ---: | --- | --- | ---: | ---: | --- |"]
    for e in entries:
        if e["status"] != "counted":
            continue
        billed = hours_text(e["rounded"]) if e["billable"] else "non-billable"
        out.append(f"| {e['line']} | {e['date'] or '-'} | {e['client']} | {hours_text(e['minutes'])} "
                   f"| {billed} | {e['description'].replace('|', '/')} |")
    notes = []
    if inferred:
        notes.append("Clients read from line prefixes: " + ", ".join(c.name for c in inferred)
                     + ". Pass --client to fix names or add aliases.")
    similar = similar_names([t["client"] for t in totals] + [c.name for c in inferred])
    if similar:
        notes.append("Check these names, they may be one client: " + "; ".join(" / ".join(p) for p in similar) + ".")
    if opts.undated_weekdays:
        notes.append("Weekday headers without a date were found. Pass --week-of to date them.")
    missing = [t["client"] for t in totals if t["rate"] is None]
    if opts.rates and missing:
        notes.append("No rate given for: " + ", ".join(missing) + ".")
    notes.append("Not checked: whether the work was agreed, billable under the contract, or already invoiced.")
    out += ["", "## Notes", ""] + [f"- {n}" for n in notes]
    return "\n".join(out) + "\n"


def similar_names(names):
    seen, pairs = [], []
    for name in names:
        if any(name.lower() == s.lower() for s in seen):
            continue
        first = name.lower().split()[0]
        for s in seen:
            if s.lower().split()[0] == first:
                pairs.append((s, name))
        seen.append(name)
    return pairs


def safe_cell(value):
    text = "" if value is None else str(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


def as_csv(entries):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["line", "date", "client", "status", "hours", "billed_hours", "billable", "description", "flags"])
    for e in entries:
        billed = hours_text(e.get("rounded", 0)) if e["status"] == "counted" and e["billable"] else ""
        w.writerow([e["line"], e["date"] or "", safe_cell(e["client"]), e["status"], hours_text(e["minutes"]),
                    billed, ("yes" if e["billable"] else "no") if e["kind"] == "client" else "", safe_cell(e["description"]), " ".join(e["flags"])])
    return buf.getvalue()


def as_ledger(totals, opts):
    missing = [t["client"] for t in totals if t["rate"] is None]
    if missing:
        raise UsageError("ledger needs --rate for every client: missing " + ", ".join(missing))
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    head = ["client", "hours", "billed", "notes"] + (["currency"] if opts.currency else [])
    w.writerow(head)
    for t in totals:
        row = [safe_cell(t["client"]), hours_text(t["billable"] + t["non_billable"]), str(t["amount"]),
               f"{hours_text(t['billable'])} billable + {hours_text(t['non_billable'])} non-billable"]
        w.writerow(row + ([opts.currency] if opts.currency else []))
    return buf.getvalue()


def as_json(entries, ignored, totals):
    def entry(e):
        return {"line": e["line"], "date": e["date"].isoformat() if e["date"] else None, "client": e["client"],
                "status": e["status"], "minutes": e["minutes"], "billed_minutes": e.get("rounded"),
                "billable": e["billable"], "description": e["description"], "flags": e["flags"],
                "overlaps_line": e.get("overlaps")}
    return json.dumps({
        "clients": [{"client": t["client"], "billable_hours": hours_text(t["billable"]),
                     "billable_hours_before_rounding": hours_text(t["billable_raw"]),
                     "non_billable_hours": hours_text(t["non_billable"]), "entries": t["entries"],
                     "rate": None if t["rate"] is None else str(money(t["rate"])),
                     "amount": None if t["amount"] is None else str(t["amount"])} for t in totals],
        "entries": [entry(e) for e in entries],
        "ignored_lines": [i["line"] for i in ignored],
    }, indent=2) + "\n"


def build_options(args):
    opts = argparse.Namespace()
    opts.clients = [parse_client_option(v) for v in args.client]
    opts.has_clients = bool(opts.clients)
    opts.default_client = parse_client_option(args.default_client) if args.default_client else None
    if opts.default_client and not any(c.name.lower() == opts.default_client.name.lower() for c in opts.clients):
        opts.clients.append(opts.default_client)
    if args.round is not None and not 1 <= args.round <= 60:
        raise UsageError("--round must be between 1 and 60 minutes")
    opts.round, opts.round_mode = args.round or 0, args.round_mode
    opts.week_of = None
    if args.week_of:
        try:
            opts.week_of = date.fromisoformat(args.week_of)
        except ValueError:
            raise UsageError(f"--week-of must be YYYY-MM-DD: {args.week_of!r}") from None
    opts.year = args.year or (opts.week_of.year if opts.week_of else date.today().year)
    opts.date_order = args.date_order
    opts.undated_weekdays = 0
    opts.currency = (args.currency or "").strip().upper()
    opts.rates, opts.rate_names = {}, {}
    for value in args.rate:
        name, rate = parse_rate_option(value)
        opts.rates[name.lower()] = rate
        opts.rate_names[name.lower()] = name
    return opts


def decode_stdin(data):
    # A Windows pipe often carries the ANSI code page, which UTF-8 mode hides from getpreferredencoding.
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        system = getattr(locale, "getencoding", lambda: locale.getpreferredencoding(False))()
        return data.decode(system, errors="replace")


def main(argv=None):
    p = argparse.ArgumentParser(description="Turn free-form time notes into a per-client timesheet.")
    p.add_argument("notes", help="notes file, or - for standard input")
    p.add_argument("--client", action="append", default=[], help="known client, optionally Name=alias1|alias2")
    p.add_argument("--default-client", help="client for timed lines that name none")
    p.add_argument("--rate", action="append", default=[], help="hourly rate, as Name=90")
    p.add_argument("--currency", help="currency code for the ledger, such as USD")
    p.add_argument("--round", type=int, help="round each billable entry to this many minutes")
    p.add_argument("--round-mode", choices=["up", "nearest", "down"], default="up")
    p.add_argument("--week-of", help="date of the week the weekday headers belong to, YYYY-MM-DD")
    p.add_argument("--year", type=int, help="year for dates written without one")
    p.add_argument("--date-order", choices=["dmy", "mdy"], help="order for dates such as 3/11")
    p.add_argument("--format", choices=["text", "json", "csv", "ledger"], default="text")
    args = p.parse_args(argv)
    try:
        opts = build_options(args)
        if args.notes == "-":
            text = decode_stdin(sys.stdin.buffer.read())
        else:
            try:
                with open(args.notes, encoding="utf-8-sig") as f:
                    text = f.read()
            except OSError as exc:
                raise UsageError(f"cannot read {args.notes}: {exc.strerror}") from None
            except UnicodeDecodeError:
                raise UsageError(f"{args.notes} is not UTF-8 text") from None
        if not text.strip():
            raise UsageError("the notes are empty")
        entries, ignored, inferred = parse(text.splitlines(), opts)
        known = {c.name.lower() for c in opts.clients} | {c.name.lower() for c in inferred}
        unknown = [n for n in opts.rates if n not in known]
        if unknown:
            raise UsageError("--rate names a client not in the notes: " + ", ".join(opts.rate_names[n] for n in unknown))
        totals = summarise(entries, opts)
        if args.format == "text":
            out = report(entries, ignored, inferred, totals, opts)
        elif args.format == "json":
            out = as_json(entries, ignored, totals)
        elif args.format == "csv":
            out = as_csv(entries)
        else:
            out = as_ledger(totals, opts)
    except UsageError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    sys.stdout.write(out)
    blocked = sum(1 for e in entries if e["status"] == "blocked")
    if blocked and args.format == "ledger":
        print(f"warning: {blocked} line(s) need a decision and are not in this ledger", file=sys.stderr)
    return 1 if blocked else 0


if __name__ == "__main__":
    sys.exit(main())
