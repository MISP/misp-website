---
title: "Unwrap the updated MISP Book for MISP 3.0"
description: "Turn a short report into your first MISP event, plan an upgrade from 2.5 or pick up a set of slides for your next workshop."
date: 2026-12-24
layout: post
author:
  - MISP Project team
tags: ["MISP", "MISP v3", "Documentation", "Training", "release"]
banner: /img/blog/misp-book-3-0/banner.jpg
banner_alt: "The MISP Book, MISP 3.0 edition, with a Pivot Explorer graph on the cover and a network of snowflakes behind it."
banner_caption: "The MISP User Guide is available online, as a PDF and as an EPUB."
---

🎁 **The MISP Book is out for MISP 3.0!** We’ve updated the community’s user guide
with step-by-step exercises, screenshots of the 3.0 interface and examples you
can try with fictional data.

**[Read online](https://circl.lu/doc/misp/)** · **[Download PDF](https://circl.lu/doc/misp/book.pdf)** · **[EPUB](https://circl.lu/doc/misp/book.epub)**

## A peek inside

A browser connected to a sign-in page. Did anyone actually sign in?

In [Create an Event Based on a Report](https://circl.lu/doc/misp/create-event-report/),
you have just a few lines from a training gateway to go on. Paste the hostname,
URL and IP address into MISP’s Freetext Import tool and you’ll see how to
preserve the connection between them.

![The import review shows signin.example.org and 192.0.2.80 in the same domain-ip object, with the URL on its own row.](/img/blog/misp-book-3-0/misp3-freetext-review.png "Group the hostname and destination IP in a domain-ip object. Keep the full URL as a separate attribute. [View full size](/img/blog/misp-book-3-0/misp3-freetext-review.png)")

The gateway recorded a connection. It can’t tell you whether anyone signed in.
You write an Event Report that links back to the evidence so the next analyst
can see what you know and what still needs checking.

![The completed MISP Event Report links to the source, the observed hostname and a file object, followed by an assessment and next steps.](/img/blog/misp-book-3-0/misp3-report-view.png "The finished report stays within your organisation, so you can practise without publishing the exercise. [View full size](/img/blog/misp-book-3-0/misp3-report-view.png)")

## Which chapter will you open first?

- **New to MISP?** [Quick Start](https://circl.lu/doc/misp/quick-start/) walks you through creating, finding and exporting a practice event.
- **Exploring 3.0?** Keep leads together in your [workspace](https://circl.lu/doc/misp/collections/) or use [MispQL](https://circl.lu/doc/misp/mispql/) to turn a search into a repeatable report.
- **Working a case?** In the [cloud investigation exercise](https://circl.lu/doc/misp/cloud-incident/), use two sample logs to reconstruct who granted access to an Azure storage account.
- **Running an instance?** The [2.5 to 3.0 upgrade guide](https://circl.lu/doc/misp/upgrade-2-5-to-3-0/) covers rehearsing the migration, preparing backups and checking the result.
- **Teaching a workshop?** The [training materials](https://circl.lu/doc/misp/training-materials/) include slides, presenter notes and printable cheat sheets in English and French.

And for a little holiday reading, [the community history](https://circl.lu/doc/misp/history/)
takes you back to 2011, when MISP was a prototype called CyDefSIG.

Thank you to everyone who wrote a chapter, tested an exercise or spotted a
missing step. [Corrections and contributions](https://circl.lu/doc/misp/contributing/)
are always welcome. **Happy holidays and happy sharing!**

*The banner pairs the [MISP User Guide](https://circl.lu/doc/misp/#license)
cover with a screenshot from our [Pivot Explorer walkthrough]({{< relref "pivot-explorer.md" >}}).
The banner and the two screenshots from the guide are by the MISP Project
and contributors, licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
