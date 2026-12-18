---
title: "Explore relationships across MISP galaxies at misp-galaxy.org"
description: "The updated MISP Galaxy website is online. Follow I-Soon’s link to Earth Lusca, then use Pivotick to explore the tools linked to the threat actor."
date: 2026-12-18
layout: post
author:
  - MISP Project team
tags: ["MISP", "MISP Galaxy", "Pivotick", "Threat Intelligence"]
banner: /img/blog/misp-galaxy/surveillance-vendor.png
banner_alt: "The Surveillance Vendor graph shows eight blue vendor nodes and one orange threat actor, Earth Lusca, connected to I-Soon by two related-to arrows."
---

The new version of the **[MISP Galaxy website](https://misp-galaxy.org/)** is online.
You can now search across galaxies and explore more than 66,000 relationships
on an interactive graph powered by [Pivotick](https://github.com/Pivotick/Pivotick).

A [galaxy]({{< relref "MISP-galaxy-101.md#concepts" >}}) groups entries of the
same kind, such as surveillance vendors or threat actors. Each entry is called a
**cluster**. Alongside its name, aliases and references, a cluster can include
links to clusters in other galaxies.

**You can use all of this data directly in MISP.** For example, you can attach
a threat actor cluster to an event or a malware cluster to a file hash attribute.
The [MISP Book’s guide to galaxies and clusters](https://circl.lu/doc/misp/galaxy/#galaxy-attachments)
shows how to find a cluster, attach it and choose whether to keep that context
local or make it available for sharing with the event.

The public website complements MISP. If a colleague doesn’t use MISP, you can
send them a link to a cluster or graph. They can explore the same public data
in their browser without an account or an installation of their own.

## Why is there a threat actor in a graph of vendors?

Open the [Surveillance Vendor graph](https://misp-galaxy.org/graph/?galaxy=surveillance-vendor).
The eight blue nodes are vendors. The orange node, **Earth Lusca**, belongs to
the **Threat Actor** galaxy. It appears because the graph includes both incoming
and outgoing relationships for the selected galaxy.

![Eight blue surveillance vendors and one orange threat actor. Two arrows labelled related-to connect I-Soon and Earth Lusca.](/img/blog/misp-galaxy/surveillance-vendor.png "The Surveillance Vendor selection shows nine clusters and 22 relationships. Click **Threat Actor** in the legend to hide or restore Earth Lusca. [View full size](/img/blog/misp-galaxy/surveillance-vendor.png)")

Open **Data table** and look for **I-Soon**. You’ll find two rows labelled
`related-to`, one in each direction. The [I-Soon relationships page](https://misp-galaxy.org/surveillance-vendor/relations/3b5a049a-aa88-4550-89b6-aae31e312a8c/)
lists both links. They record an association between the vendor and the threat actor.

## Pivot from Earth Lusca to its tools

Which tools does MISP Galaxy list for Earth Lusca? Select **Earth Lusca** on the
graph, open **Pivot** and click **Run** under **MISP relationships**. Open the
triage list, select **ShadowPad** and choose **Ingest selected** to add it to the graph.

The new arrow from [Earth Lusca](https://misp-galaxy.org/threat-actor/relations/39150b30-61af-4d9c-9682-1595e145f3c1/)
to ShadowPad is labelled `uses`. If you’re writing a report, keep the two
relationships separate. The data says that Earth Lusca uses ShadowPad. The
`related-to` link with I-Soon doesn’t establish that I-Soon uses it too.

## Try it with your own example

[Search the catalogue](https://misp-galaxy.org/) by name, alias, external ID or UUID,
or start with the [full relationship graph](https://misp-galaxy.org/graph/).
Large graphs open grouped by galaxy. Use **Simplify** to change the grouping,
or open **Data table** to inspect and export individual relationships as CSV or JSON.

Copy the URL to share your galaxy and cluster selection. To share the graph as you
arranged it, including nodes you added through a pivot, use **Export** to save an
SVG, PNG or JPEG.

If you spot a missing relationship, please [contribute it to MISP Galaxy](https://github.com/MISP/misp-galaxy)
and include a reference so others can check the source.
