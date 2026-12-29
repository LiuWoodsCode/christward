import re
from datetime import date

from flask import abort

METRICS = {"streak", "chapters", "completion", "chapterTime", "dailyTime", "totalTime", "position"}
TIME_METRICS = {"chapterTime", "dailyTime", "totalTime"}


def initialize_stats(profile):
    if "statsEpoch" in profile:
        return profile
    profile["statsEpoch"] = 0
    profile["streakDays"] = list(profile["days"])
    profile["completed"] = list(dict.fromkeys(chapter for chapters in profile["days"].values() for chapter in chapters))
    for day, chapters in profile.pop("readingTime", {}).items():
        for chapter, timers in chapters.items():
            for timer, elapsed in timers.items():
                save_time(profile, TIME_METRICS, day, chapter, f"{day}/{timer}", elapsed)
    return profile


def clear_stats(profile):
    for name in ("chapterTime", "dailyTime", "totalTime", "versionTime", "lastDay"):
        profile.pop(name, None)
    profile.update(days={}, streakDays=[], completed=[], last="", statsEpoch=profile["statsEpoch"] + 1)


def save_time(profile, metrics, day, chapter, timer, elapsed):
    buckets = []
    if "chapterTime" in metrics:
        buckets.append(profile.setdefault("chapterTime", {}).setdefault(chapter, {}))
    if "dailyTime" in metrics:
        buckets.append(profile.setdefault("dailyTime", {}).setdefault(day, {}))
    if "totalTime" in metrics:
        buckets.append(profile.setdefault("totalTime", {}))
    if {"chapterTime", "dailyTime"} <= metrics:
        edition = chapter.split("/")[1]
        buckets.append(profile.setdefault("versionTime", {}).setdefault(day, {}).setdefault(edition, {}))
    for samples in buckets:
        samples[timer] = max(samples.get(timer, 0), elapsed)


def add_once(items, value):
    if value not in items:
        items.append(value)


def apply_stats(profile, change):
    if change.get("statsEpoch", 0) != profile["statsEpoch"]:
        return
    requested = change.get("metrics")
    if requested is None:
        # Clients with an older app shell can still sync their existing activity.
        if "timer" in change:
            metrics = TIME_METRICS
            change = {**change, "timer": f"{change['day']}/{change['timer']}"}
        else:
            metrics = {"position"} if change.get("positionOnly") else {"position", "streak", "chapters", "completion"}
    else:
        if not isinstance(requested, list) or not all(isinstance(name, str) and name in METRICS for name in requested):
            abort(400)
        metrics = set(requested)
    tracking = profile["settings"].get("tracking", {})
    metrics = {name for name in metrics if tracking.get(name, True)}
    if not metrics:
        return
    day, chapter = change.get("day"), change.get("chapter")
    if metrics & {"streak", "chapters", "dailyTime", "position"}:
        try:
            valid_day = date.fromisoformat(day).isoformat() == day
        except (TypeError, ValueError):
            valid_day = False
        if not valid_day:
            abort(400)
    if metrics & {"chapters", "completion", "chapterTime", "position"}:
        if not isinstance(chapter, str) or not re.fullmatch(r"#read/[\w-]{1,48}/\d{1,4}/\d{1,4}", chapter):
            abort(400)
    if metrics & TIME_METRICS:
        timer, elapsed = change.get("timer"), change.get("elapsed")
        if not isinstance(timer, str) or not re.fullmatch(r"(?:\d{4}-\d{2}-\d{2}/)?[a-f0-9]{32}", timer):
            abort(400)
        if type(elapsed) is not int or not 0 <= elapsed <= 86_400_000:
            abort(400)
        save_time(profile, metrics, day, chapter, timer, elapsed)
    if "streak" in metrics:
        add_once(profile["streakDays"], day)
    if "chapters" in metrics:
        add_once(profile["days"].setdefault(day, []), chapter)
    if "completion" in metrics:
        add_once(profile["completed"], chapter)
    if "position" in metrics and day >= profile.get("lastDay", ""):
        profile.update(last=chapter, lastDay=day)
