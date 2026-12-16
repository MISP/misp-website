---
title: "Follow the lead: investigating across all your sources with the Pivot Explorer"
description: Following up on one indicator usually means checking your events, your partners' events, feeds, galaxies and outside services one by one. The Pivot Explorer in MISP 3.0 brings the answers together on one graph.
date: 2026-12-15
draft: true
layout: post
author:
  - MISP Project team
tags: ["MISP", "MISP v3", "Pivot Explorer", "Threat Intelligence", "pivoting"]
banner: /img/blog/pivot-explorer/banner.png
banner_alt: A Pivot Explorer graph linking a ThreatFox domain to a CIRCL report, the Callisto threat-actor cluster, two other reports on that actor and a passive DNS answer.
---

Say the ThreatFox indicators from abuse.ch for 24 October 2025 have just landed on your MISP
instance. There are 363 of them. One is `zoomconference.click`, listed as a payload delivery domain
with 50% confidence. Is it worth your time?

The dump alone won't tell you. The answer might be in a report another organisation shared, in one
of your feeds, in a galaxy cluster, or with a passive DNS service. Checking each of them usually
means a lot of open tabs and a lot of copying and pasting.

The **Pivot Explorer**, which arrived with [MISP 3.0]({{< relref "MISP.3.0.0.released.md#pivot-explorer" >}}),
lets you do all of this on one graph. You pick a node, ask it a question, and the answers appear
right next to it, so you can see how everything connects. In this post we follow that one domain
through the explorer, using only public data, and look at what it turns up.

## How the explorer works

In [*The Art of Pivoting*](https://github.com/adulau/the-art-of-pivoting), Alexandre Dulaunoy
describes pivoting as using a value you already have to find other observations. The explorer is
built around that idea, and three design choices follow from it.

First, each node only offers the questions that make sense for it. Right-click a node and open
**Pivot** to see them, or use the **Pivot** panel. You can ask an attribute for its correlations, an
event for its tags and clusters, or a galaxy cluster for the other events tagged with it.

Second, you decide what lands on the graph. A right-click pivot adds a short list of results
straight away, and a longer one waits for you in a **Review** table. There you can search and filter
the rows, then **ingest** only the ones you want. Pivots run from the panel go through Review too,
unless you choose **Fetch & ingest**. On a busy indicator, this is what keeps the graph readable.

Third, the graph always shows where a link comes from. A correlation MISP found, an answer from an
enrichment module and a relationship recorded by an analyst are different kinds of evidence, so the
explorer keeps them apart. The legend separates what belongs to your event, what comes from
elsewhere in MISP and what a module returned, so you can tell what was observed from what was
inferred.

![The Pivot panel with Correlations ticked for the selected domain, and the Review table holding what it fetched](/img/blog/pivot-explorer/pivot-menu-review.png)

## Following one domain

Before you ask anything, the explorer has already compared the dump with the feeds your instance
caches. That's why it opens on only 23 of the 363 values, the ones the CIRCL
OSINT feed also carries. Someone has already written about these indicators, and
`zoomconference.click` is one of them. On very large events this check doesn't run up front, and
you start it yourself with **Seen in feeds and servers**. **Feed events** then shows which of a
feed's events contain those values, without importing anything.

Next, ask your sharing community. Right-click the domain and pick **Pivot ▸ Correlations**. It
brings in the other attributes in MISP that hold the same value, along with their events. There is
one match. It's an event CIRCL
published on 10 November 2025 about SentinelOne's *PhantomCaptcha* report, which describes a
spearphishing operation against Ukraine. Now you know much more than the dump told you. The domain
imitates Zoom, it was used in a known campaign, and the event names the target and the attack
technique.

{{<video src="/img/blog/pivot-explorer/ioc-to-report.webm" title="From one ThreatFox domain to the report behind it" >}}

Then look at what the community already knows. The report carries ten labels and we only want
one, so this time we open the Pivot panel. **Tags & clusters** fetches the labels into Review, and
we keep only the threat-actor cluster. CIRCL tagged the event *Callisto*, with a certainty of 50%.
Back in the right-click menu, **Events with this tag** on that cluster brings in the other events
tagged with it: Microsoft's 2022 report on *SEABORGIUM* and Google's 2024 report on *COLDRIVER*,
both shared by CUDESO.

The three vendors each call the actor something different, yet the reports end up on the same
node, because all three events carry the same cluster tag. The galaxy lists SEABORGIUM, COLDRIVER
and Star Blizzard among Callisto's synonyms, so analysts can find the right cluster whatever name a
vendor used.

{{<video src="/img/blog/pivot-explorer/report-to-actor.webm" title="From the report to its threat actor, and to the other reports on that actor" >}}

Some answers aren't in MISP at all. **Enrich** runs
[misp-modules](https://www.misp-project.org/modules/) on the selected value, and in the Pivot panel
you choose which modules to ask. A passive DNS answer,
for example, appears as a node linked to the value it describes, and it's marked as a module's
answer rather than MISP data. You can enrich that answer in turn and keep following the lead outside
MISP, while the graph keeps track of which module said what.

## When the sources agree

One pivot on its own rarely tells you much. You learn something when sources that don't depend on
each other say the same thing.

So we asked CIRCL's passive DNS about `zoomconference.click`. It saw the domain resolve on a single
day, 9 October 2025, to `193.233.23.81`. That's the same address listed in the PhantomCaptcha event.
The ThreatFox entry, the vendor report and the DNS record all point to the same infrastructure, and
the date fits the "single-day" operation in the event's title. No single source tells you all of
that.

Next, check how far the three reports agree. Select them, and the sidebar answers two questions
about your selection. **What do they share?** lists the labels they all have, and the ones only some
of them have. Here, all three carry *Callisto* and two name Ukraine as a target. **Who made them?**
lists the organisations behind them, which are CIRCL and CUDESO. This matters because two
organisations reaching the same conclusion counts for more than one report copied three times.

{{<video src="/img/blog/pivot-explorer/enrich-and-converge.webm" title="Passive DNS on the domain, then what the three reports share" >}}

![What do they share? and Who made them? for the three reports on Callisto](/img/blog/pivot-explorer/shared-panel.png)

As the graph grows, two tools help keep it readable. **Filter Graph** limits what's shown by
element, attribute type, provenance, IDS flag or warninglist hits. Hiding the values that are on a
warninglist removes shared hosting and public DNS resolvers, which would otherwise
link everything to everything. **Simplify** folds the graph into groups, such as everything one
pivot brought in, or nodes that have the same neighbours. You open a group when you need to see
what's inside it.

<div style="display: flex; flex-wrap: wrap; gap: 16px; margin-bottom: 20px;">
  <figure style="flex: 1 1 280px; margin: 0;">
    <a href="/img/blog/pivot-explorer/filter-graph.gif"><img src="/img/blog/pivot-explorer/filter-graph.gif" alt="Filtering the graph on events and clusters leaves only Callisto and its three reports" style="width: 100%;"></a>
    <figcaption><strong>Filter Graph:</strong> keep only the events and clusters</figcaption>
  </figure>
  <figure style="flex: 1 1 280px; margin: 0;">
    <a href="/img/blog/pivot-explorer/simplify.gif"><img src="/img/blog/pivot-explorer/simplify.gif" alt="Simplify folds 22 feed hits into two groups, and one of the groups is opened again" style="width: 100%;"></a>
    <figcaption><strong>Simplify:</strong> fold 22 feed hits into two groups, then open one</figcaption>
  </figure>
</div>

## Starting from something other than an event

An investigation doesn't always start from an event. You can also open the explorer on a **galaxy
cluster**, a **tag**, a **collection** or a **value**. If you open the Callisto cluster's own graph,
it starts with what the galaxy knows. Microsoft's *Star Blizzard* is similar, *TAG-53* overlaps with
it, and it uses the *DarkSword* exploit kit. **Events with this tag** then lists the reports your
community tagged with Callisto, from 2022 to 2025 and from two organisations. On these graphs, you
can also use **Where else this appears** on any value to find the other events that hold it.

![The Callisto cluster's Pivot Explorer: its galaxy relationships, and the events that carry it waiting in Review](/img/blog/pivot-explorer/callisto-cluster.png)

## Keep what you found

**Save as graph** keeps the graph and its layout, so your work doesn't disappear when you close the
tab. A saved graph has its own distribution setting, separate from the event's, so you
choose who gets to see your reasoning. The save dialog also lists the module answers on the graph
and asks what to do with them. The choices are **Keep in the graph**, **Leave out**, or, if you can
edit the event, **Add to this event first**. To add a single answer to the event, use
**Save this element**, after checking its type, distribution and IDS flag.

If the investigation goes beyond one event, **Add to workspace** puts nodes into your active
[workspace]({{< relref "MISP.3.0.0.released.md#the-workspace-streamlined-investigations" >}}),
alongside what you collected on other pages. And when the evidence supports a conclusion, record it
as an Analyst Data **relationship**. The next analyst will then see a statement with an author
attached, rather than just a line on a graph.

![Saving the graph: its own distribution, and what to do with the module answers](/img/blog/pivot-explorer/save-graph.png)

## Check your leads

The same data also shows how pivoting can mislead you. One of the PhantomCaptcha addresses,
`45.15.156.24`, correlates with a ThreatFox entry from December 2022, when it was a
command-and-control server for Aurora Stealer. It's the same address, but three years apart and used
for something unrelated. Hosting gets reused, and a correlation only tells you that two records hold
the same value. Passive DNS also shows that some of the event's other domains are now parked, so
what they point to today tells you nothing about the operation. And the Callisto tag came with a
certainty of only 50%.

So before you build on a claim, open the records behind it, compare the dates, and ask whether your
sources are really independent. Then, as *The Art of Pivoting* suggests, decide for each lead
whether to accept it, refine it or drop it. Stop when you've answered your question, or when you've
used up the time you set aside for it.

## Try it

The Pivot Explorer is part of MISP 3.0. To try it, open any event and go to its **Pivot Explorer**
tab. If you want to go further:

- The [Pivot Explorer section](https://www.circl.lu/doc/misp/using-the-system/#pivot-explorer) of
  the MISP book has a step-by-step exercise.
- [Pivoting from one observation to related infrastructure](https://www.circl.lu/doc/misp/pivoting/)
  applies the method to a worked example and points out the common pitfalls.
- For trainers, there are [Pivot Explorer workshop](https://www.circl.lu/doc/misp/training-materials/#training-pivot-explorer)
  slides and a trainer edition.
- [*The Art of Pivoting*](https://github.com/adulau/the-art-of-pivoting), by Alexandre Dulaunoy,
  covers the techniques in depth.

Please report bugs and send ideas as [GitHub issues](https://github.com/MISP/MISP/issues), and let
us know on [Gitter](https://gitter.im/MISP/MISP) where your leads took you.
