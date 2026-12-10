---
title: Checking indicators and analysing threat events with zsazsa
date: 2026-12-04
layout: post
authors:
- Koen Van Impe
tags: ["cti", "lookup", "analyse", "indicators", "products", "intelligence"]
categories: []
banner: /img/blog/zsazsa-icon.png
---

# Checking indicators and analysing threat events with zsazsa

## Introduction

[zsazsa](https://zsazsa-project.org/) is a plugin for **MISP** for day-to-day CTI work. In earlier posts such as [Create a daily threat briefing with zsazsa and MISP](https://www.misp-project.org/2026/06/08/zsazsa-create-a-daily-threat-briefing.html/), [Turning a CVE into a vulnerability advisory with zsazsa and Flowintel](https://www.misp-project.org/2026/06/17/zsazsa-turning-cve-into-vulnerability-advisory-with-flowintel.html/) and [From data collection to draft product with the zsazsa analyser](https://zsazsa-project.org/blog/data-collection-to-product-with-analyser.html) we made the briefing and the advisory by hand or had the analyser draft them for you. The indicator feeds then creates the technical indicators to your CSIRT or SOC.

Between collecting an article and writing a product there is a step that so far happened outside zsazsa. You read the article, copy an IP address into MISP to see if anyone else has it, open a browser tab for the CVE and keep notes somewhere. And when an article requires more than a story in the briefing, you build the MISP event for it by hand.

Two new features now make this process much smoother with the help of zsazsa:
- With **indicator lookup** you ask your MISP servers about an indicator, or Vulnerability-Lookup about a CVE, from the page you are reading.
- **Extract to MISP event** then converts an article into a MISP event, structured along the Diamond Model.

## Example: indicator lookup and MISP event creation from zsazsa

A new article is found in Data collection: *Active Exploitation of CVE-2026-110936 in Siemens Software Center*. Attackers place their own DLL next to a genuine, signed copy of Siemens Software Center, and the older version of the program loads it when it starts. Victims get there through ClickFix, where a web page tells them to paste a command into the Run box. Siemens attributes the activity to the Romulus ClickFix campaign, and lists two IP addresses, a domain, two file hashes and the CVE. Yesterday the SOC asked whether ClickFix is something to watch.

As the analyst you want to answer three questions.

- Have we, or our communities, **seen these indicators** before?
- Do the vulnerability management teams have to **act on the CVE**?
- Is the article worth a **MISP event** rather than sharing a link?

[Archived screenshot — The article on Data collection, with its indicators marked](/img/blog/zsazsalookup-1.png)

## Looking up an indicator

### What zsazsa marks

Open the article and the **indicators in it have a dotted underline**. zsazsa marks IPv4 addresses, file hashes, and CVE IDs. Domains and URLs are only marked when the article defangs them (`evil[.]com`, `hxxps://`). Without that rule every report would mark the publisher's own website and every link in its footnotes. The downside is that a plain domain in an IOC table is not marked.

### Asking MISP

Hover the mouse pointer over an indicator, or click it. It shows the type, the value refanged with a copy button, and the server to look in: the scraper MISP, one of the MISP servers of data collection, or **Every server**. zsazsa remembers the server you picked last.

The answer opens under the paragraph, list item or table the indicator is in. Only attributes with `to_ids` set in published events count. If the event you are reading is in the answer it is marked "this event".

![The lookup card on an IP address](/img/blog/zsazsalookup-2.png)

![The answer under the paragraph](/img/blog/zsazsalookup-3.png)

### A CVE goes to Vulnerability-Lookup

A CVE is not looked up in MISP but at **Vulnerability-Lookup** ([vulnerability.circl.lu](https://vulnerability.circl.lu/)). The answer has the CVSS score and severity, whether the CVE is on the CISA KEV list, whether an exploit is known, the affected products and versions, the weakness (CWE), the description and the references. With that you can usually decide whether the CVE needs a vulnerability advisory of its own.

CVE-2026-110936 is a good example. Its CVSS score is 6.7, medium, which on its own could wait for the next patch round. But the answer also says it is on the CISA KEV list and that the exploit is weaponised, and the Siemens post says it is being used right now. That is worth an advisory.

![A CVE answered from Vulnerability-Lookup](/img/blog/zsazsalookup-4.png)

### Keeping the answer

On a Data collection page, **Add to this event as a report** stores the answer on the event as an event report named `[zsazsa-lookup] <value> on <server>`, for your organisation only. The report has the date of the lookup, so the next analyst who opens the article sees what you found and when. You can do this on scraper events and manual entries, and on MISP servers with "Allow adding reports to events" switched on.

## Analysing the article into a MISP event

### Why an event and not a link

A scraped article in MISP is a link and a block of text. MISP cannot correlate on prose, your SIEM cannot use it for analysis, and the next time the same domain turns up nobody connects it to this campaign. Building the event by hand takes time, so analysts often skip it.

One of the new features makes this step, **converting an article into a MISP event much easier, and less time-consuming**.

### Extract

On the article's page, **Extract to MISP event** starts a background job. You do not have to open the article first. You can also tick the checkbox on the Data collection list and choose **Create a MISP event** under **Create product**. If the article was extracted before, you get its review instead.

[Archived screenshot — Convert an article into a MISP event](/img/blog/zsazsaextract-0.png)

zsazsa first finds the indicators with the same patterns the lookup uses, and then asks the AI model what the article says about them and about the activity, along the four vertices of the **Diamond Model**:

- **Adversary**: actors, groups, campaigns and operations.
- **Capability**: malware, tools, exploits, file names and ATT&CK techniques.
- **Infrastructure**: domains, IP addresses, URLs, and services that are abused.
- **Victim**: sectors, countries, regions, organisations and technologies that were targeted.

For every value the model has to name the paragraph of the article that states it, and zsazsa checks that the article really says it. A name that a MISP galaxy knows becomes a galaxy tag. A name that is in no galaxy becomes an object, for example a malware or an intrusion-set object. An indicator only becomes an attribute when zsazsa found it in the article itself. As the patterns are the same as for the lookup, a plain domain in an IOC table is not proposed, and you add it yourself in the editor.

What is not used ends up under "Left out", each with the reason. Typical reasons are that the article only mentions it or says it is not the case, that it is only in the page around the article, that the ATT&CK technique is not in the galaxy, or that the indicator is on a warninglist of zsazsa's MISP.

An article often describes a main campaign and then a few others. Each value belongs to one activity, and the review draws the diamond per activity.

The Siemens post has one activity. Romulus is the adversary. The capability is the side-loaded DLL, the MSI installer and CVE-2026-110936, and the infrastructure is the two IP addresses and the domain. The post names no victim, and the diamond leaves that vertex empty. The version numbers 4.0.9.8 and 3.5.8.7 look like IP addresses, so zsazsa picks them up as indicators, but they should end up under "Left out".

The extraction only records what the article says. Whether that matters to your stakeholders is still for you to judge.

[Archived screenshot — The extraction job running](/img/blog/zsazsaextract-1.png)

### Review what the model proposed

The review page has the article on the left, cut into numbered paragraphs, and the extraction on the right. At the top you pick the activity, and its items are grouped by vertex. The indicators of all activities have a list of their own. Click an item and the article scrolls to the paragraph it came from. Each item shows what it becomes in MISP (a galaxy, an object or an attribute) and how the article states it: observed, reported, suspected or historical. Anything the article calls historical starts unticked, and so does a suspicion that would become a galaxy tag.

Now it is up to you. Untick what you disagree with, put back what was left out when you know better, and decide which indicators go to detection. Every indicator starts with `to_ids` off, so nothing ends up in a detection tool until an analyst switches it on. **Save review** writes your choices to the draft.

The relationships the article states, such as a loader that drops a RAT, are listed as well. A relationship between two objects, or from an object to an attribute, becomes a MISP object reference. The others are written in the Diamond Model report.

[Archived screenshot — The review page, article on the left and the diamond on the right](/img/blog/zsazsaextract-2a.png)

[Archived screenshot — indicators selected for extraction](/img/blog/zsazsaextract-2b.png)

[Archived screenshot — extracted event details](/img/blog/zsazsaextract-2c.png)

### Edit the event as you would in MISP

The draft is an event on zsazsa's own MISP. It is tagged so it is not automatically in the indicator feeds, and nothing leaves that MISP until you push it.

**Edit the MISP event** opens the draft as a whole: the event details, global and local tags, galaxies, attributes, objects with their references, and event reports. Each change is written to the draft straight away, listed on the page and recorded in the audit log. You can read the MISP JSON on the page or download it.

The draft already has two event reports. One is the original article. The other, "Diamond Model", writes out the four vertices per activity and quotes the paragraph each value came from.

The event extends the article's event and keeps the article's date, its TLP and the galaxy tags analysts gave the article in Data collection. The distribution starts at "Your organisation only". You can raise the TLP, but not lower it below the article's.

**Extract again**, for example after you changed the prompt, only replaces what the model made and nobody changed since. Your edits and what you added stay.

[Archived screenshot — The event editor](/img/blog/zsazsaextract-3a.png)

[Archived screenshot — imported attributes](/img/blog/zsazsaextract-3b.png)

### Push it to where it is needed

**Push to MISP** sends the event to zsazsa's own MISP, to the scraper MISP, or to another MISP server of data collection where "Allow pushing extracted events" is on. Usually that is the MISP your SOC and CSIRT use, or a community you share with.

TLP is applied when you push. A TLP:RED or TLP:AMBER+STRICT event only goes to zsazsa's own MISP or the scraper MISP, and the distribution you pick cannot be wider than the TLP allows. For TLP:AMBER that is "This community only", for TLP:GREEN "Connected communities". The dialog also checks the indicators with `to_ids` against the warninglists of the server you push to. A hit does not stop the push, but you see which values to look at again. **Publish after the push** needs the MISP publish permission. Without it the event is pushed unpublished, and someone with the permission publishes it in MISP.

Once the event is published there with `to_ids` set, an indicator feed that queries that server picks up the indicators, so the SOC gets them without a separate hand-over.

![The push dialog](/img/blog/zsazsaextract-4.png)

## Into the product

Back to the question from the SOC. You open a flash intel alert, or a vulnerability advisory for the CVE, and write it in the Markdown field. The preview has the same marks and the same lookup. In your own text, plain domains and URLs are marked as well.

Here the answer has one more button. **Insert into the text** puts the lookup result into the product, right after the paragraph it belongs to. Only rows from events your product's TLP allows go in, and an event without a TLP tag counts as TLP:AMBER. A line under the answer tells you how many rows were left out. For a CVE it inserts the summary from Vulnerability-Lookup.

The alert now says what the article claims and also where your communities have seen the same infrastructure. The event IDs in the table link to the events in MISP, so the SOC can open them straight from the alert.

![Insert into the text from the Markdown preview](/img/blog/zsazsalookup-5.png)

## What is expected from you

Neither feature decides anything for you. The lookup only asks MISP when you click, and only stores the answer when you ask it to. The extraction proposes values together with the paragraph they came from, and every indicator starts with detection switched off. You decide what goes to the SOC.

## Setting it up

To keep answers as event reports on another server, enable "Allow adding reports to events" under **Settings > Collection sources**. The extraction uses the provider and model you set on the **AI** tab of the settings, where "Extract an article to a MISP event" can have a model of its own. Its prompt, `extract_article_event.md`, can be changed on the **Prompts** tab. To push to a server other than zsazsa's own MISP and the scraper, switch on "Allow pushing extracted events" for that server, also under **Settings > Collection sources**. Editing and pushing need no extra permission. Publishing needs the MISP publish permission.

## Where to start

Start with the lookup. Open the last few articles you used for a briefing and look up their indicators on every server. It costs nothing, and you quickly see how much your communities already know.

Then pick one article a week that deserves more than a story, extract it, and read the review closely the first few times. You soon see what the model gets right and what you have to correct, and your MISP gets events it can correlate on instead of links.

Interested in using zsazsa? Check out [https://zsazsa-project.org/](https://zsazsa-project.org/) or [https://github.com/zsazsa-project/zsazsa](https://github.com/zsazsa-project/zsazsa)
