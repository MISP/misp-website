---
title: "MISP v3.0 released: a new MISP, built with the community"
banner: /img/blog/misp-3.0/event-overview.png
author:
 - MISP Project team
date: 2026-12-10
tags: ["MISP", "Threat Intelligence", "release", "MISP v3"]
layout: post
---

**MISP v3.0 is out.** It is the biggest change to the way you work in MISP in years: a new interface
throughout, a page for every value you hold, analyst profiles that decide what matters to *you*,
graphs you can pivot through and simplify, a workspace that follows your investigation, and MispQL,
a query language for all of it. The data model, the API and sync stay what you know, so your
tools, your scripts and your sharing partners keep working.

{{<video src="/img/video/misp-v3-release-trailer-web.webm" title="MISP v3.0 Release Trailer" >}}

Since the [Early Access]({{< relref "MISP.3.0-early-access.md" >}}) in October, v3.0 has come a
long way. Your feedback shaped much of it: performance and stability on large instances, a smoother
upgrade, and a long list of fixes. New features landed too.

<blockquote style="border-left: 4px solid #e0a800; background: #fff8e1; padding: 0.8em 1.2em;">
<p><strong>⚠ Upgrading from 2.5? Read <a href="#upgrading-from-misp-25">the upgrade section</a> first.</strong></p>
<p>The upgrade is <strong>one-way</strong>: once converted, the database can no longer be used by MISP 2.5,
and the only way back is a backup. It runs offline, and on a large instance it takes hours. MISP 3.0
also needs <strong>PHP 8.3</strong> and a recent database server.</p>
</blockquote>

## New since the Early Access

If you tried the Early Access, these are the main additions:

- **[MispQL and its query console](#mispql-one-query-language-for-misp)**: search MISP with an SQL-like
  language, and nested boolean queries in restSearch.
- **[The workspace](#the-workspace-streamlined-investigations)**: collect what you find from any page,
  draw it, and turn it into an event. It replaces the Analyst Graphs of the Early Access.
- **[Enrichment on value pages](#value-intelligence)**: every module's answer in one table, a Summary
  that says whether the sources agree, and a timeline.
- **[Pull and push rules builders](#sync-rules-you-can-see)** for your sync servers, with a preview.
- **Eleven more interface languages**.
- **[New installers](#installing-misp-30)**.

## A new interface, finished

The Overmind interface started in 2.5 as an opt-in theme. In v3 it is *the* interface: it reaches
every page, the classic one is gone, and all the new features below are built for it. It comes
with a new navigation bar and a dark mode that follows you through every page.

{{<video src="/img/blog/misp-3.0/dark-mode.webm" title="Switching MISP to dark mode" >}}

On top of that, each user can pick the look they prefer from a set of Bootstrap themes: Overmind,
Flatly, Cosmo, Slate, Neon, Hex and Fathom. Tags and galaxy clusters are drawn as chips, each tag
in its own colour, so a busy event reads at a glance.

![The same event under several themes](/img/blog/misp-3.0/themes.png)

MISP also speaks more languages, among them Hebrew and Farsi, for which the whole layout switches
to right-to-left.

## The new event page

The event page was rebuilt from the ground up. It opens on an **overview** that answers the first
questions about an event: who holds it and how far it is shared, what the reports say, how its
objects relate, which ATT&CK techniques it covers and what it contains that is ready for detection.
The event's pictures play as a slideshow. Everything else is one tab away: objects, attributes,
reports, correlations, history.

{{<video src="/img/blog/misp-3.0/event-overview.webm" title="The overview tab of the new event page" >}}

A **Timeline** tab lays out the event's first-seen and last-seen data, now alongside the event's
analyst notes and opinions, and **object views** draw what an object describes, for instance a
geolocation or a GPX track on a map.

![The Timeline tab of an event](/img/blog/misp-3.0/event-timeline.png)

![Object views drawing an event's objects](/img/blog/misp-3.0/object-views.png)

## Value Intelligence

MISP has always stored values as parts of events. **Value Intelligence** turns that around: every
value gets its own page, showing everything your instance knows about it across all events. That
includes where it occurs, who reported it, sightings, warninglist hits, relationships and enrichment
results from [misp-modules](https://www.misp-project.org/modules/).

The page also gives an **assessment**: a stance on the value, a signal strength, and how long the
information is likely to stay relevant.

{{<video src="/img/blog/misp-3.0/value-page.webm" title="A Value Intelligence page" >}}

The **Enrichment** tab is new since the Early Access. It gathers every [module](https://www.misp-project.org/modules/)'s answer about the value into
one findings table and marks what MISP already holds. A **Summary** reads the answers for you: which
modules failed, whether the sources agree, and what the assessment made of their verdicts. Above it,
a **timeline** puts every date the answers contain on one axis. Pick the findings that matter, then
add them to your workspace or create an event from them. You can now enrich an event another
organisation owns, too: the results go into your organisation's extension of it.

The same summary is one hover away on any attribute value, through **hover cards**.

![A value hover card](/img/blog/misp-3.0/value-hover-card.png)

The values index also handles a whole report: paste an advisory, let MISP extract the values, review
them as a worklist, each with its assessment, and take the ones that matter to your workspace.

{{<video src="/img/blog/misp-3.0/values-batch-review.webm" title="Batch review of the values in a pasted report" >}}

## Analyst Profiles

A value that matters to a SOC analyst may be noise to someone working on fraud. **Analyst
Profiles** let you say what matters to you: which signals count and how much, which sources you
trust, which taxonomies and galaxies come first. The assessments across MISP follow the profile in
force.

MISP ships profiles for common roles: **SOC triage**, **incident response and investigation**,
**fraud and abuse**, **risk and reporting** and **disinformation**, next to the default one. Use one
as it is, or fork it and tune it. A profile can also switch the assessment off entirely.

![The analyst profiles MISP ships](/img/blog/misp-3.0/analyst-profiles.png)

Try a profile on a value of your choice to see straight away what it changes.

{{<video src="/img/blog/misp-3.0/analyst-profile-tune.webm" title="Tuning an analyst profile against a value" >}}

## Pivot Explorer

The **Pivot Explorer** turns an event into an interactive graph you can pivot through. From any node
you can pull in correlations, feeds, galaxy clusters and the other events they lead to. You can
enrich nodes with [misp-modules](https://www.misp-project.org/modules/), and keep what you found.

{{<video src="/img/blog/misp-3.0/pivot-explorer.webm" title="Pivoting through correlations in the Pivot Explorer" >}}

A few pivots and the graph fills up. **Simplify** folds it back: one switch groups what each pivot
brought in by type, others fold chains, sparse nodes or whole neighbourhoods. Then enrich a value
straight from the graph.

{{<video src="/img/blog/misp-3.0/pivot-simplify.webm" title="Simplifying a crowded graph, then enriching a value from it" >}}

The explorer isn't limited to events: open it from a galaxy cluster, a tag or a collection, and it
shows where else they appear, ready to pivot further.

![The Pivot Explorer on a galaxy cluster](/img/blog/misp-3.0/object-or-cluster-pivot.png)

## The workspace: streamlined investigations

Investigations rarely stay inside one event. The **workspace** gathers what you find, from any page,
into one place. It sits in a dock beside the page, on the left, on the right or in its own window,
and the chip in the navigation bar always says which one you are working in.

Add events, attributes, objects, galaxy clusters and values to it as you read. It can also hold
values and objects MISP does not know yet, such as a module's answer. The workspace draws its
members as a graph that you can arrange and save. When the picture is clear, turn the workspace, or
just a selection of it, into an event in three guided steps.

A workspace is a **collection**, so it is shared like any other record: keep it within your
organisation, or publish it and let it reach your sharing partners, together with its saved graphs.
The [workspace guide](https://github.com/MISP/MISP/blob/3.0/docs/workspace-and-saved-graphs.md)
walks through it.

## MispQL: one query language for MISP

**MispQL** is an SQL-like language for searching MISP:

```sql
SELECT event_id, Event.info, type, value FROM attributes
WHERE type IN ('domain', 'hostname') AND tags = 'misp-galaxy:threat-actor="APT32"'
FORMAT table
```

MISP checks the statement, compiles it into a restSearch request and runs it with your
permissions. The **MispQL Console**, in the API menu, checks statements as you type, suggests
fields and values, explains what a query compiles to (down to the curl and PyMISP calls) and shows
the results in a grid you can filter, sort, download or add to your workspace.

{{<video src="/img/blog/misp-3.0/mispql-console.webm" title="The MispQL Console" >}}

Behind it, restSearch accepts **complex queries**: nested `AND`, `OR` and `NOT` conditions on
attributes, events, objects, galaxy clusters, reports, analyst data, collections, tags and
organisations. Read [our MispQL post]({{< relref "mispql.md" >}}), the
[MispQL guide](https://github.com/MISP/MISP/blob/3.0/docs/mispql.md) and the
[complex query reference](https://github.com/MISP/MISP/blob/3.0/docs/restsearch-complex-query.md).

## Sync rules you can see

The **Pull** and **Push** tabs of a sync server now have rules builders. Pick organisations and
tags, and galaxy clusters when pulling, from lists that search the remote instance (or yours, for
push), and see each rule as a chip. A pull rule the remote would ignore or reject says why, with a
one-click fix. A preview counts and lists the events the rules would pull or push. Site admins can
also start from the events index: **Copy as…** hands the filters you are looking at straight to a
server's pull rules.

## Finding things faster

The events index was redesigned too. It offers a card view with a summary of each event, filter
pickers for tags and galaxies that you can browse by taxonomy, filters on the event date, proposals
and extensions, and removable filter chips.

You can also **grade organisations**. The grade you give an organisation weights its reports in your
assessments, and it shows wherever its events and values appear.

![The new events index](/img/blog/misp-3.0/events-index.png)

## Under the hood

- **Values stored once.** Every distinct value is now stored a single time, and attributes point
  to it. This makes room for new searches, such as matching values on a word start
  (`value_search`) or within a CIDR range (`value_cidr`), and lets notes, opinions,
  relationships and collections refer to a value directly.
- **Compatible with what you run today.** v3 instances sync with MISP 2.5, and the API stays
  backward compatible, so PyMISP, your integrations and your scripts keep working. Only what is
  new in v3, such as notes attached to a value, stays between v3 instances.
- **A new migration engine.** Schema changes are recorded one by one, a failed one stops the update
  and says so, and the whole upgrade from 2.5 runs in one command.
- **PostgreSQL**, next to MariaDB and MySQL.
- **Modules and security.** [misp-modules](https://www.misp-project.org/modules/) now counts 414 modules, 264 of them added in the last 12
  months, and more than 260 security fixes landed over the same period.

## You may have missed these in 2.5

Many features shipped during the 2.5 series, but mostly behind the Overmind theme, which wasn't the
default, so they may have gone unnoticed. In v3 they are simply part of MISP:

- **AI-assisted analysis**: summarise an event, extract indicators from its reports, get tag
  recommendations ([2.5.47]({{< relref "MISP.2.5.47.released.md" >}})).
- **The new dashboard**, with its widget gallery, maps and the pew-pew globe
  ([2.5.39]({{< relref "MISP.2.5.39.released.md" >}})).
- **Event Templates**, to start an event from a structure your team agreed on
  ([2.5.37]({{< relref "MISP.2.5.37.released.md" >}})).
- **The correlation graph**, a Sankey view of an event's correlations over time
  ([2.5.33]({{< relref "MISP.2.5.33.released.md" >}})).
- **The task scheduler** ([2.5.18]({{< relref "MISP.2.5.18.released.md" >}})).
- **A long series of security hardening rounds**, covered in each release post.

## Installing MISP 3.0

MISP 3.0 lives on the [`3.0` branch](https://github.com/MISP/MISP/tree/3.0) of the MISP repository,
and the installers use it by default. It needs:

- **PHP 8.3** or later;
- **MariaDB 10.11** or later, **MySQL 8.4** or later, or **PostgreSQL 16** or later with the
  `pg_trgm` extension ([PostgreSQL guide](https://github.com/MISP/MISP/blob/3.0/docs/CONFIG.postgresql.md)).

For a new instance, we recommend Ubuntu 24.04 or 26.04 LTS with the provided installer. Review the
settings at the top of the script, such as the domain, base URL and TLS certificate, then run it:

```bash
wget -O /tmp/INSTALL.sh https://raw.githubusercontent.com/MISP/MISP/3.0/INSTALL/INSTALL.ubuntu2404.sh
sudo bash /tmp/INSTALL.sh
```

Use `INSTALL.ubuntu2604.sh` on Ubuntu 26.04. The [INSTALL directory](https://github.com/MISP/MISP/tree/3.0/INSTALL)
also holds installers for Debian 12 and 13, and an experimental one for RHEL 9.

**Prefer Docker?** [misp-docker](https://github.com/MISP/misp-docker) ships MISP 3.0. A new
deployment gets the 3.0 schema on first boot:

```bash
git clone https://github.com/MISP/misp-docker.git
cd misp-docker
cp template.env .env
docker compose pull
docker compose up -d
```

## Upgrading from MISP 2.5

**The upgrade is one-way.** Once upgraded, the database can no longer be used by MISP 2.5 and
cannot be downgraded: the only way back is a backup taken before you start. Try it on a copy of your
instance first if you can.

### Before you start

- **Check the requirements**: PHP 8.3 or later, and MariaDB 10.11 or MySQL 8.4 or later. Ubuntu
  24.04 ships PHP 8.3 and MariaDB 10.11; on Debian 12 or Ubuntu 22.04, bring PHP, and on Ubuntu 22.04
  the database server too, up to date first.
- **Background jobs run on Supervisor only.** If your instance still uses the old CakeResque
  workers, [move to Supervisor](https://github.com/MISP/MISP/blob/3.0/docs/background-jobs-migration-guide.md)
  first.
- **Plan the window and the disk.** Converting the attribute table needs about 3.5 times its size in
  free disk space, indexes included. With 2 million attributes the whole upgrade took under ten
  minutes on a laptop; count on five hours or more at 100 million.

### On a server

After you update the code, MISP shows an upgrade page until the database has been converted, and
the conversion runs from the command line only. As your web server user (here `www-data`):

1. **Back up the database**, and check that the backup restores.

   ```bash
   mysqldump --single-transaction --routines --triggers --databases misp > misp-backup.sql
   ```

2. **Update the code** to the `3.0` branch, with its PHP and Python dependencies.

   ```bash
   cd /var/www/MISP
   sudo -u www-data git fetch origin
   sudo -u www-data git checkout 3.0
   sudo -u www-data git submodule update --init --recursive
   cd app && sudo -u www-data composer install --no-dev --no-interaction && cd ..
   sudo -u www-data venv/bin/pip install -r requirements.txt
   ```

3. **Review what will run.**

   ```bash
   sudo -u www-data app/Console/cake Admin migrationStatus
   ```

4. **Run the upgrade.** It takes MISP offline, stops the background workers, applies every pending
   update, moves the attribute values to their new table, and brings MISP back. Run it in `tmux`
   or `screen`, so that a closed SSH session does not stop it halfway. If it stops, fix the cause it
   reports and run it again: it carries on from where it stopped.

   ```bash
   sudo -u www-data app/Console/cake Admin runUpgrade
   ```

5. **Restart the web server**, or PHP-FPM, to clear the PHP caches that still hold the old database
   layout.

   ```bash
   sudo systemctl restart apache2        # with mod_php
   sudo systemctl restart php8.3-fpm     # with PHP-FPM, named after your PHP version
   ```

6. **Let the correlations and the log history fill in.** The background workers rebuild the
   correlations once MISP is back, which takes a while on a large instance. When that is done,
   regenerate the top correlations and the over-correlation counts. The upgrade also moves the log
   tables to the 3.0 layout, with faster log views. To keep MISP offline as briefly as possible, it
   swaps in new tables that take log entries at once. Small tables are copied back during the run,
   and larger ones by a background job once MISP is back, newest entries first.

The [upgrade guide](https://github.com/MISP/MISP/blob/3.0/docs/UPGRADE.md#attribute-values-move-to-a-value-table-misp-30)
explains each step, the timings and what behaves differently afterwards.

### With Docker

The misp-docker images default to the `latest` tag, so **pulling the new images moves an existing
2.5 deployment to 3.0**. Back up the database first. To stay on 2.5 for now, pin
`CORE_RUNNING_TAG=v2.5.54` in your `.env`.

Once the 3.0 containers are up, MISP shows the upgrade page. Run the upgrade inside the MISP
container, as `www-data`, then restart the containers:

```bash
docker exec -it <container_name> /var/www/MISP/app/Console/cake Admin migrationStatus
docker exec -it <container_name> /var/www/MISP/app/Console/cake Admin runUpgrade
docker compose restart
```

Replace `<container_name>` with the name of your MISP container, as `docker ps` lists it.

### Good to know

- **API keys**: advanced authkeys are now the only kind. If your instance still used the legacy
  single keys, the upgrade converts them, and they keep working.
- **Monitoring**: if you check instances through the schema diagnostic, alert on
  `migrations_pending` and `migrations_failed` instead of comparing `db_version`, which no longer
  changes. The [upgrade guide](https://github.com/MISP/MISP/blob/3.0/docs/UPGRADE.md#schema-monitoring-after-the-migration-ledger)
  has the details.
- **Behaviour changes**: values that differ only in case are no longer duplicates, and CIDR
  correlation is more precise, among others. The full list is in the
  [upgrade guide](https://github.com/MISP/MISP/blob/3.0/docs/UPGRADE.md#what-behaves-differently).
- **Off by default**: a few features read the database more. Value hover cards are behind
  `MISP.value_hover_card`, and enrichment running automatically on value pages is behind
  `Plugin.ValueIntelligence_enrichment_auto_run`.

## Thank you

MISP 3.0 exists thanks to its community: everyone who tried the Early Access and told us what broke,
the contributors who sent code, translations, taxonomies, galaxies and modules, and the organisations
who share their intelligence through MISP every day.

A complete updated MISP book is available in [HTML](https://circl.lu/doc/misp/), [PDF](https://circl.lu/doc/misp/book.pdf) and [ePub](https://circl.lu/doc/misp/book.epub).

Report bugs and remarks as [GitHub issues](https://github.com/MISP/MISP/issues), and come and discuss
the new version with us on [Gitter](https://gitter.im/MISP/MISP).

MISP has changed. Are you ready?
