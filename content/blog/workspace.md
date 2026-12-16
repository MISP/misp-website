---
title: "Before there is an event: keeping an investigation in the MISP workspace"
description: Early leads often end up in a text file, because it's too soon to create an event. The workspace in MISP 3.0 gives them a place, together with the reasons you kept them, until you know what you have.
date: 2026-12-16
draft: true # TODO before publishing: update the Pivot Explorer post link (search for TODO below)
layout: post
author:
  - MISP Project team
tags: ["MISP", "MISP v3", "Workspace", "Collections", "Threat Intelligence", "investigation"]
banner: /img/blog/workspace/banner.png
banner_alt: A saved workspace graph linking the domain excelupdates.org to an address named in a Microsoft report, with a note that reads "A lead, not a verdict".
---

Say a colleague finds `excelupdates.org` in your proxy logs and asks you about it. The name looks
like a fake update site, so you look it up in MISP. Nobody has ever recorded it.

Now what? You want to dig further, but you need somewhere to put what you find. An event feels too
early, because you have one domain and a hunch. So the lead goes into a text file, the next
lookups go into browser tabs, and a week later you can't remember why you kept half of it.

The **workspace**, which arrived with
[MISP 3.0]({{< relref "MISP.3.0.0.released.md#the-workspace-streamlined-investigations" >}}), is
for that stage. It holds an investigation from the first lead, with the reasons behind it, and
becomes an event only when you have something to say. In this post we follow that one domain from no
hit to event. The proxy log is made up, but the domain, the lookups and the match are real.

## A place for what isn't an event yet

A workspace is simply the [**collection**](https://www.circl.lu/doc/misp/collections/) you are working in
right now. The navigation bar always shows which one it is, and a click opens it in a dock beside the
page you're reading. New collections are visible to your organisation only, so you can be wrong in
peace.

It holds two kinds of things. The first is what MISP already has: events, attributes, objects and
galaxy clusters. These stay where they are, and the workspace points to them. The second is what
MISP doesn't have yet, such as a domain from a ticket or an answer from an enrichment module. Those
are marked **not in MISP yet**.

Filling it takes one click, because **Add to workspace** is almost always at hand. You'll find it on
the page of an event, a galaxy cluster or a value, and in the row menu of attributes and objects.
When you select several rows in a list, it's in the selection bar. It's also there on
[MispQL]({{< relref "MISP.3.0.0.released.md#mispql-one-query-language-for-misp" >}}) results, on the
values of a report you pasted, and on the findings of a module. Wherever you are when you notice
something, you can keep it without leaving the page.

![The same button on a value, an event, an attribute, an object, a galaxy cluster and several MispQL results at once](/img/blog/workspace/add-to-workspace.png)

## Start with a value MISP has never seen

Look up `excelupdates.org` in **Value Intelligence**, and MISP answers that nothing you can see
records this value. You can still choose **Open the Value Intelligence anyway**. The page is empty,
but it has the same buttons as any other.

Open the small arrow next to **Add to workspace** and pick **New collection with this…**. Give it a
name, and it becomes your workspace, with the domain as its first member.

Open the dock, and next to the new arrival it asks: **Why?** Answer it in one line, such as "Found in our proxy
logs. Looks like a fake Excel update site." It takes five seconds, and it's the line you'll be glad
to find next week.

{{<video src="/img/blog/workspace/no-hit-to-workspace.webm" title="From a lookup with no hit to a workspace that holds the domain and the reason" >}}

## From one value to a lead

MISP knows nothing about the domain, but others might. The **Enrichment** tab lists the
[modules](https://www.misp-project.org/modules/) that can answer for it, and here we ask CIRCL's
passive DNS.

It returns six records. Five are the registrar's mail servers, which tell us little. The sixth says
that the domain pointed to `45.61.149.109` on 3 June 2025, and MISP marks that one as **known**: the
address is already in one event.

That event is CIRCL's record of a
[Microsoft report](https://www.microsoft.com/en-us/security/blog/2025/07/31/frozen-in-transit-secret-blizzards-aitm-campaign-against-diplomats/)
on Secret Blizzard, the group also known as Turla, and its campaign against embassies in Moscow.
Microsoft lists the address as actor-controlled. The same event says it hosted
`kav-certificates.info`, a domain that delivered the group's malware.

So we keep three more things, each from the page where we found it: the passive DNS answer, the
event, and the address itself. The counter in the navigation bar goes up each time, and the dock
shows what just arrived.

{{<video src="/img/blog/workspace/enrich-and-collect.webm" title="Passive DNS leads to an address MISP already knows, and to the report behind it" >}}

We took the short road here. If you want to go further from any of these, the workspace opens in the
Pivot Explorer, and [our post about it]({{< relref "pivot-explorer.md" >}}) shows what it can do.
<!-- TODO before publishing: update the "our post about it" link to the published Pivot Explorer post. -->

## Keep the reasoning, not just the indicators

A list of four indicators doesn't say what you were thinking. A colleague who opens it would have to
redo the work, and so would you after a holiday. The workspace gives you three ways to write the
thinking down.

- **The reason on each member.** It sits next to the record it explains. On the address, ours says
  that Microsoft lists it as actor-controlled, and that another domain used it in 2024.
- **The graph.** MISP draws the links it knows, such as an address and the event that holds it. It
  doesn't link our domain to that address, because only a module said so. **Save as graph** keeps
  the layout, and on the saved graph you can draw that link yourself. It's recorded as a
  relationship with your name on it, and it looks different from what MISP found.
- **Notes.** Pin one on the graph for what doesn't belong to a single record, such as your doubts
  and your next step.

![The workspace as a graph with a note, beside the list of members and the reason for each](/img/blog/workspace/reasoning.png)

The doubts matter here. What supports the lead is that the two domains shared an address that
Microsoft attributes to the actor. The timing fits too. The DNS zone of `kav-certificates.info`
carries a serial number that, read as a timestamp, gives 3 June 2025 at 13:20 UTC. That's 77
minutes before passive DNS saw `excelupdates.org` on that address. It's our reading of a number,
though, not something anyone has published.

What weakens it is just as clear. The domain was seen there once. An unrelated-looking domain used
the same address in June 2024, so it has changed hands or been shared before. And no public report
we know of mentions `excelupdates.org`. That makes it a lead worth checking, not a new Turla domain.

In a text file, that second paragraph is the one that gets lost. Here it stays next to the evidence.

## When it's worth an event

At some point you can say something useful, even if it's only "we saw this, and here's why it
deserves a look". Select the members that support it, then choose **Create an event from the
selection…** in the **Actions** menu. MISP takes you through three steps.

1. **What goes in.** The domain becomes an attribute, the passive DNS answer becomes an object, and
   Microsoft's report becomes a link to the original event. We turn **For IDS** off, because one
   sighting is no reason to block or alert.
2. **Which event.** Name it, date it, and choose who can see it.
3. **Review.** Read what is about to happen, then confirm.

The new event is unpublished, so nothing leaves your instance until you decide it should. MISP also
correlates it with CIRCL's event straight away, since they now share the address.

What you leave out counts as well. If the Turla cluster had been in our selection, the new event
would have been tagged with it, and a hypothesis would have become an attribution.

{{<video src="/img/blog/workspace/workspace-to-event.webm" title="Turning the selection into an unpublished event in three steps" >}}

The workspace doesn't end there. The domain and the DNS answer now point to their new records in the
event, and their reasons stay with them. If someone asks in six months how you got there, the trail
is still in place.

## Hand it over

Because a workspace is a collection, your colleagues can already open it. They see the same members,
the same reasons and the same graphs, and with **Make it my workspace** they can carry on where you
stopped. That's handy at the end of a shift, or when a case moves to another team.

To involve partners, share the collection more widely and publish it, as you would an event. Before
it goes out, **Review and publish** shows what they will receive. It also warns you about values
that so far appear only in events with a narrower audience. Read your reasons again at that point,
because they travel too.

## Try it

The workspace is part of MISP 3.0. Next time a lookup comes back empty, add the value to a new
collection instead of a text file. If you want to go further:

- The [Collections chapter](https://www.circl.lu/doc/misp/collections/) of the MISP book explains
  members, graphs, sharing and synchronisation.
- Its [workspace exercise](https://www.circl.lu/doc/misp/collections/#workspace-investigation) goes
  through a full investigation step by step, with practice data.
- The [workspace guide](https://github.com/MISP/MISP/blob/3.0/docs/workspace-and-saved-graphs.md)
  also covers the API.

Please report bugs and send ideas as [GitHub issues](https://github.com/MISP/MISP/issues), and let
us know on [Gitter](https://gitter.im/MISP/MISP) what your workspace looks like.
