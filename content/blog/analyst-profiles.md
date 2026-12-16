---
title: "Analyst Profiles: MISP's opinion is yours to set"
description: Analyst Profiles let you, your team or your instance decide how MISP reads the evidence behind a value - what counts, whom you trust, how long it holds and what you look at first.
date: 2026-12-16
layout: post
author:
  - MISP Project team
tags: ["MISP", "MISP v3", "Analyst Profiles", "Value Intelligence", "Threat Intelligence"]
banner: /img/blog/analyst-profiles/banner.png
banner_alt: An analyst profile in the MISP editor, with two unsaved changes previewed on a value.
---

Take `8.8.8.8`. On a busy instance it turns up in events from several organisations, some flagged
for detection, and it sits on the warninglist of known public DNS resolvers. Is it a threat?

A SOC analyst wants it out of the alert queue. An incident responder may care that the malware in
their case used it to test its connectivity. A fraud team does not care at all. The evidence is the
same for all three; what they need from it is not.

[MISP 3.0]({{< relref "MISP.3.0.0.released.md" >}}) gives every value
[a page](https://www.circl.lu/doc/misp/value-intelligence/) and an assessment of what the evidence
says. [**Analyst Profiles**](https://www.circl.lu/doc/misp/analyst-profiles/) are the rules behind
that assessment, and behind what the interface shows you first.

## Why MISP doesn't pick one reading

MISP serves SOCs and CSIRTs, ISACs and national CERTs, fraud teams, researchers tracking influence
operations, and analysts writing risk reports. One reading of the evidence, built into the code,
would be wrong for most of them. No reading at all would leave every analyst weighing the same
evidence in their head, each a little differently, with no record of how.

Analyst Profiles take a third way. MISP provides the machinery and a few documented starting points;
you state the opinion, in a document you can read, test, share and change. MISP doesn't tell you how
to work, but it lets you give it an opinion.

## What a profile is, and what it isn't

A profile is a named, versioned set of rules (a JSON document underneath, a form on top) that tells
MISP how to read the evidence about a value. It produces three readings:

- **Stance**: what the records assert. *Asserted threat*, *Asserted benign*, or *Contested* when
  the evidence disagrees.
- **Signal strength**: how well that reading is backed: none, low, medium or high.
- **Shelf life**: whether the reading still holds: current, aging or expired.

Each reading explains itself. The value's
[**Assessment** tab](https://www.circl.lu/doc/misp/value-intelligence/#value-intelligence-assessment)
lists who says what, the signals that counted and their points, and what would change the reading.

![The Assessment tab of a value under the default profile: the reading, who says it is a threat, and how its signal strength was built](/img/blog/analyst-profiles/assessment.png)

A profile is not a role or a permission, and it changes nothing in your data: no IDS flag flipped, no
attribute deleted, nothing different for your sharing partners. Nor is it a
[decaying model]({{< relref "Decaying-Of-Indicators.md" >}}): decaying models score attributes to
decide what to export, while a profile interprets the evidence for the person reading it.

## Choose what you see first

MISP ships more than 180 taxonomies and 140 galaxies, and on an event they all carry the same
weight. Which ones matter most depends on your job, not on the data, and the profile is where you
say so.

Its **What you look at first** section ranks taxonomies and galaxies in three tiers:

- **Pinned** labels always come first, and show even when they are missing. If your team must know
  the TLP or PAP of everything it handles, pin them: a record without one says so with a dashed
  placeholder, and on an event, clicking it opens the tag picker on that taxonomy.
- **Preferred** labels come before everything you haven't ranked.
- **Demoted** labels come after it.

The same section picks the **markings** shown next to an event's distribution (TLP and PAP by
default), and whether the assessment is shown at all: a team that wants MISP as a plain evidence
browser can switch it off for the readers of its profile.

In the clip, the same event is read first through the default profile, then through **Incident
Response & Investigation**, which pins TLP, PAP and the Admiralty scale. The missing PAP and
Admiralty grade now show, the RSIT classification moves up, and the tag picker lists the pinned
taxonomies first.

{{<video src="/img/blog/analyst-profiles/what-you-see-first.webm" title="The same event under the default and the Incident Response profiles" >}}

The ranking follows you through MISP: event cards and pages, the tag picker, value pages, feed and
server previews, and the Pivot Explorer.

There is deliberately no **hidden** tier. Demoting a label pushes it down but never removes it, so
a profile can't hide a `tlp:red` tag from someone allowed to see it.

## What counts, whom you trust, how long it holds

The rest of a profile shapes the assessment itself, one question per section:

- **What counts as evidence.** Signals measure who reported the value, who saw it, what it is
  attributed to and what enrichment answered; change their points or switch them off. Thresholds
  turn points into bands, and **conflict rules** mark a reading *Contested* when two kinds of
  evidence disagree, rather than averaging the disagreement away.
- **What to set aside.** Your own immediate sightings, feeds mirroring each other, or your own
  organisation's contributions.
- **Whom you trust.** Grade organisations on the Admiralty scale, from *A: completely reliable* to
  *G: deliberately deceptive*, from their page or wherever their badge appears. Grade enrichment
  modules too: an ungraded module's answer is shown but not counted. A grade records your judgement
  of a source; it doesn't touch what the source shared.
- **How long it holds.** The clock the shelf life starts from, and a lifetime per type: a URL usually
  goes stale long before a file hash.
- **Which enrichment to offer.** Per type of value, modules can be pre-selected, blocked or run
  automatically, within what the instance offers.

## Shipped profiles are starting points

MISP ships six profiles. Each is a documented opinion you can read, try, adopt or copy; none
claims to be the right one.

| Profile | Written for | What it changes |
|---|---|---|
| **default** | Everyone, until someone chooses otherwise | The baseline: weighs independent reporting, sightings, warninglists and recency, with safeguards for thinly reported values. Ranks no labels. |
| **SOC Triage** | An alert queue, where a false positive costs more than a miss | Shorter shelf life (URLs: 21 days instead of 60). TLP and `false-positive` pinned. |
| **Incident Response & Investigation** | A case, where an old indicator is evidence rather than noise | Shelf life up to five years, for file hashes. TLP, PAP and Admiralty scale pinned. |
| **Fraud & Abuse** | Blocking fast, and paying for blocking the wrong thing | The shortest shelf life: 45 days unless a type says otherwise. Fraud galaxies count as attribution. |
| **Risk & Reporting** | Being asked to explain the number | The default's points. Estimative language pinned; sector and country preferred. |
| **Disinformation & Influence** | Narratives and campaigns rather than infrastructure | A year's shelf life unless a type says otherwise. DISARM preferred, and counted as attribution. |

What they share is telling: they all keep the default's scoring. What differs is how long a reading
lasts, what you see first, and which enrichment answers count. Weighing the evidence stays common
ground, unless you decide otherwise.

The roles go beyond threat intelligence on purpose. Profiles also make a good teaching tool, since
trying the same value under two profiles shows a new analyst how much a conclusion depends on the
rules behind it.

## Yours, your team's, your instance's

You can pick a profile for yourself, an organisation administrator can set one for the whole team,
and a site administrator for the whole instance. Your own choice comes first, then your
organisation's, then the instance's, and the Analyst Profiles page always shows which one is in
force.

![The profile in force, and how MISP resolved it](/img/blog/analyst-profiles/resolution.png)

Use a shipped profile as it is and it stays up to date with MISP, or fork it to make your own copy.
Profiles can also be exported and imported as JSON to share with partners.

## Tune it, and watch the reading change

A profile is only useful if you know what a change does. In the editor, **try a value**: every
unsaved change is previewed on it straight away, next to the saved reading, and changes add up in
one draft until you save. **Compare** puts the two readings side by side, and up to eight pinned
values keep a small test set at hand.

{{<video src="/img/blog/analyst-profiles/tune-a-profile.webm" title="Tuning an analyst profile and watching the reading change" >}}

In the clip, an analyst at Example CERT tunes *Phishing triage*, their own copy of the default
profile. Two organisations flag a domain for detection, and a third, which hosts it, warns that it
is likely a false positive. With two voices to one, the profile reads *Asserted threat*. Grading
the threat feed among the reporters *E (unreliable)* cuts its voice to a quarter, so the reading
becomes *Contested* and the signal strength drops from 28 to 23. Cutting the lifetime of the bucket
domains belong to, from 120 to 30 days, shortens the shelf life as well. Compare shows which rule
moved which point, and the value's hover card, read through each profile, sums up the difference.
The evidence did not change, only your reading of it.

Before you rely on a change, try it on a few values you already know well, such as a solid
indicator, a known false positive and an old observation. And tune your profile for the decisions
your team has to make, not for the label you would like to see.

## Get started

Open **Data models → Analyst Profiles**, try a shipped profile with **Use for me**, or fork one to
make it yours. Then read the [Analyst Profiles](https://www.circl.lu/doc/misp/analyst-profiles/)
and [Value Intelligence](https://www.circl.lu/doc/misp/value-intelligence/) chapters of the MISP
book, the [training slides](https://www.circl.lu/doc/misp/training-materials/), or the
[shipped profiles](https://github.com/MISP/MISP/tree/3.0/app/files/analyst-profiles) themselves.

Tell us which profiles you build, and what MISP should ship next, on
[GitHub](https://github.com/MISP/MISP/issues) or [Gitter](https://gitter.im/MISP/MISP).
