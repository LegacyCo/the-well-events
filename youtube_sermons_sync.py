#!/usr/bin/env python3
"""Write sermons.json from the church's public YouTube feed. No key or login.

The feed only lists the newest 15 videos, so older ones are carried over from the
last published sermons.json. If YouTube can't be reached, the last list is kept.
"""
import argparse, json, re, sys, time, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
BOOKS = ("Genesis Exodus Leviticus Numbers Deuteronomy Joshua Judges Ruth Samuel Kings Chronicles Ezra "
         "Nehemiah Esther Job Psalms? Proverbs Ecclesiastes Song Isaiah Jeremiah Lamentations Ezekiel Daniel "
         "Hosea Joel Amos Obadiah Jonah Micah Nahum Habakkuk Zephaniah Haggai Zechariah Malachi Matthew Mark "
         "Luke John Acts Romans Corinthians Galatians Ephesians Philippians Colossians Thessalonians Timothy "
         "Titus Philemon Hebrews James Peter Jude Revelation").split()
SCRIPTURE = re.compile(r"^(?:[1-3]\s*)?(?:%s)(?:\s+of\s+Solomon)?\s+\d" % "|".join(BOOKS), re.I)
CHURCH = re.compile(r"^the well\b.*(los osos|church)?$", re.I)
DATE = re.compile(r"^(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+\d{1,2},?\s+\d{4}$", re.I)
NAME = re.compile(r"^[A-Z][a-z]+(?:\s+(?:&|and)\s+[A-Z][a-z]+)?\s+[A-Z][A-Za-z'-]+$")


def parse_title(raw):
    """'Shine Part 1 / Acts 16 / Josh Nash / The Well' -> title, scripture, speaker."""
    parts = [p.strip() for p in re.split(r"\s*\|\s*|\s+/\s+", raw) if p.strip()]
    parts = [p for p in parts if not CHURCH.match(p) and not DATE.match(p)]
    speaker = parts.pop() if len(parts) > 1 and NAME.match(parts[-1]) else ""
    scripture = [p for p in parts if SCRIPTURE.match(p)]
    title = [p for p in parts if not SCRIPTURE.match(p)]
    if not title:
        title, scripture = scripture, []
    return {"title": " \u00b7 ".join(title) or raw.strip(),
            "scripture": ", ".join(scripture), "speaker": speaker}


def parse_feed(xml):
    out = []
    for e in ET.fromstring(xml).findall("a:entry", NS):
        link = e.find("a:link[@rel='alternate']", NS)
        if link is not None and "/shorts/" in link.get("href", ""):
            continue
        vid = e.findtext("yt:videoId", "", NS)
        if not re.fullmatch(r"[\w-]{11}", vid):
            continue
        out.append({"id": vid, "published": e.findtext("a:published", "", NS),
                    **parse_title(e.findtext("a:title", "", NS))})
    return out


def merge(new, old, limit=200):
    """Fresh entries win. Videos newer than the feed's oldest but gone from it were taken down."""
    if not new:
        return old
    ids, oldest = {s["id"] for s in new}, min(s["published"] for s in new)
    kept = [s for s in old if s["id"] not in ids and s["published"] < oldest]
    return sorted(new + kept, key=lambda s: s["published"], reverse=True)[:limit]


def fetch(url, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "sermon-list-sync"}), timeout=30) as r:
                return r.read()
        except Exception as e:
            print(f"try {i + 1}: {e}", file=sys.stderr)
            if i < tries - 1:
                time.sleep(5 * (i + 1))
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--channel", required=True)
    ap.add_argument("--output-dir", default="public")
    ap.add_argument("--previous", default="")
    a = ap.parse_args()
    prev_raw = fetch(a.previous, 2) if a.previous else None
    prev = json.loads(prev_raw) if prev_raw else {}
    xml = fetch("https://www.youtube.com/feeds/videos.xml?channel_id=" + a.channel)
    try:
        new = parse_feed(xml) if xml else []
    except ET.ParseError as e:
        print(f"bad feed: {e}", file=sys.stderr)
        new = []
    sermons = merge(new, prev.get("sermons", []))
    if not sermons:
        sys.exit("no sermons found and no earlier list to keep")
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds") if new else prev.get("generated_at")
    out = Path(a.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "sermons.json").write_text(json.dumps({"generated_at": stamp, "sermons": sermons}, ensure_ascii=False, indent=1))
    print(f"{len(sermons)} sermons ({len(new)} from YouTube). Newest: {sermons[0]['title']}")


if __name__ == "__main__":
    main()
