---
title: "MISP v3.0.1 released: security fixes and new features"
banner: /img/blog/pivot-explorer/banner.png
author:
 - MISP Project team
date: 2026-12-18
tags: ["MISP", "Threat Intelligence", "release"]
layout: post
---

MISP 3.0.1 is the first update to MISP 3.0. It contains several security fixes, mostly in
authentication (one-time passwords, the login lockout and CustomAuth) and in permission checks,
and a round of fixes for instances running on PostgreSQL. It also lets you export Pivot Explorer
graphs as images, brings a new step-by-step object editor and extends the analyst profiles of
Value Intelligence. **We recommend that all 3.0 users upgrade.**

## Security fixes

*   **E-mail OTP:** guesses at an e-mailed one-time code were limited per source address only,
    so someone who had the password could keep guessing from many addresses. Guesses now count
    against the account, in the same budget as the other OTP methods, and the code is discarded
    once that budget is spent.
*   **Login lockout:** failed logins through an authentication plugin (LDAP, LinOTP) were not
    counted, and a locked-out username could still log in through the plugin. The lockout is
    now checked before the plugin runs, and its failures are recorded.
*   **CustomAuth:** a CustomAuth login made through an API-style request skipped MISP's OTP but
    still opened a session, which a browser could then reuse without the OTP. Such a session
    now has to pass the OTP first.
*   **Index row actions:** ids that come from remote sources (feed manifest keys and the ids of
    linked servers, Cerebrate instances and TAXII servers) were placed into the row actions'
    inline JavaScript without being encoded for it, so a malicious feed could run script in the
    browser of a site admin who previewed it.
*   **NIDS exports:** the values of network-connection and ddos objects were written raw into
    the Snort and Suricata rule headers, so a value with line breaks could add rules of its own
    to the export.
*   **Imported tags:** imports attached the tags in their payload for any user, including roles
    without the tagger permission.
*   **Same-organisation edits:** uploading an analysis file, adding or deleting cryptographic
    keys, and attaching or removing global tags only checked that the event belonged to the
    user's organisation, so a role without the right to modify its organisation's events could
    change them.
*   **Sharing groups:** a sharing group id sent as JSON `true` matched any user's authorised
    sharing groups and was stored as sharing group 1. This affected collections, galaxy clusters
    and analyst graphs.
*   **Auth keys:** a client-supplied creation time could push a new key's expiry past the
    `Security.advanced_authkeys_validity` cap.
*   **Search rate limit:** a role's search rate limit could be bypassed by changing the case of
    the URL or by sending the request as a non-API one.
*   **User settings:** the confirmation page for deleting user settings labelled each requested
    setting with its owner's e-mail, including settings the user could not manage, so any user
    could collect e-mail addresses.
*   **Hardening:** publishing an event to Kafka now requires the user to be able to see the
    event: a user with the Kafka role could republish any event to the topic. A local-only tag
    is now always attached as a local tag, whichever way it is attached.

## New Features

*   **Pivot Explorer:** export a graph as PNG, JPEG or SVG, or copy it as an image. Exported
    files are named after the record the graph shows (`event-4819.png`, `value-8.8.8.8.png`)
    or after the saved graph. Saved graphs open in the event's Pivot Explorer tab, and several
    relationships between the same two nodes are drawn as separate edges, each with its label.
*   **Objects:** a new step-by-step add and edit dialog, with clear buttons on its fields and an
    improved relationship target input. Hovering an object pill shows a peek card.
*   **Event reports:** "Save & Edit" saves a new report and opens its editor straight away.
*   **Enrichment:** once more than eight modules are listed, the module lists can be narrowed by
    subject, using the topics misp-modules declares (MISP/misp-modules#1399). Modules that
    submit what they are given (malwagon_submit, pandora_submit,
    reversinglabs_spectra_intel_submission and webarchive_save) are no longer offered as
    lookups.
*   **Value Intelligence:** an empty widget on the Overview's enrichment panel can ask, in one
    press, the modules of the analyst profile that answer in its shape and have not been asked
    yet. A per-module breakdown shows how each enrichment answer counted towards the verdict,
    and answers now age out per kind (known-good, antivirus verdict, reputation) and per module.
*   **Analyst profiles:** an edit is previewed against the saved profile, several changes wait
    in one draft and are saved as one revision, and a profile can be compared with any other.
    Enrichment tuning is shown as a table by kind of answer, and only the modules a grade can
    affect are offered for grading.
*   **STIX galaxies:** legacy `stix-2.0-<type>` and `stix-2.1-<type>` galaxies, clusters and tags
    that arrive by sync, import or from older STIX documents are captured into the default
    `stix-<type>` galaxies instead of being recreated.
*   **AI modules:** the AI module status dialog in the server settings now includes an
    installation guide.
*   **For developers:** in debug mode, both database drivers refuse SQL that would fail on
    PostgreSQL: unquoted model aliases, ungrouped columns in aggregate queries, booleans used as
    integers and MySQL-only functions.

## Changes

*   **Faster API key checks:** a successful API key check is remembered in Redis for 180 seconds
    (`Security.api_key_quick_lookup_expiration`). Consecutive requests with the same key skip
    the bcrypt verification, which has cost more since PHP 8.4 raised the default cost to 12.
    MISP still reads the key from the database on every request, so revoked, expired and deleted
    keys stop working at once. Redis holds only a keyed HMAC, neither the key nor user data.
    This replaces the old cache, which stored the whole user and kept a revoked key working
    until its entry expired.
*   **Interface:** more index and view pages (users, roles, auth keys, organisations,
    warninglists, noticelists, object templates and others) move to the 3.0 card layout, the
    title field of the add forms reads as a field to fill in, and the icon uses the new logo.
*   Galaxies, objects, taxonomies and warninglists updated to their latest versions; misp-stix
    and PyMISP updated.
*   The README and its screenshots are refreshed for MISP 3.0.
*   CI runs on `develop` again, now the 3.0 development branch, and crawls the interface for
    server errors.

## Fixes

*   **PostgreSQL:** the event view, the events index (#11232), the proposal index, Value
    Intelligence (#11423), the tag index and pickers, the galaxy and cluster matrices, the
    workflow index, the statistics pages, the trending dashboard widgets and session
    destruction by user id now work on PostgreSQL.
*   **Settings:** saving a setting no longer writes a `config.backup.php` next to `config.php`.
    The backup failed on containerised installs where only `config.php` itself is writable. The
    new configuration is now checked before it replaces the old one.
*   **API keys:** the `Security.advanced_authkeys_validity` cap no longer blocks revoking a key,
    so resetting a user's keys also expires keys older than the cap.
*   **Freetext import:** hashes and other values are no longer detected as bitcoin addresses,
    and IPv6 addresses that contain or end with something like a port are kept.
*   **Attributes:** CIDR matching handles IPv4 ranges with host bits and nested IPv6 networks,
    and integer attributes accept 0.
*   **STIX import:** the `upload_stix` API answers with the event's usual JSON, which clients
    such as PyMISP read.
*   **Dashboard:** the year option of six widgets covers the whole year instead of the current
    month. The user contribution toplist's time options no longer fail, and an organisation
    filter matching no organisation returns no rows instead of every user's events.
*   **Interface:** site admins get the administration menus without the org admin flag,
    breadcrumbs link only to pages the user can open, and a non-numeric id answers 404 instead
    of 500. Event references in value panels and event reports render again, and the enrichment
    module menu no longer opens behind the page's tabs.
*   **Cryptographic keys:** a sync user adding a key to a protected event is told why it is
    refused.
*   **Proposal event index:** API requests get a 404. That branch never had a JSON response.
*   **NIDS:** Suricata rules for objects no longer raise an undefined key warning.
*   **Installers:** the Debian and Ubuntu installers enable the brotli, zstd and ssdeep PHP
    extensions they build, and the RHEL installer enables ssdeep. The hints for a missing event
    template or Package URL dependency now name `composer update`.

## Thank you

Thanks to **@TristanInSec** for the reports behind this release's security fixes, and to
**CERT.pl**, who also reported the Kafka issue. Thanks to **oivindoh** (#11232) and **Zalmez**
(#11423) for reporting the PostgreSQL failures, to **Rangertaha** for the pull request fixing the
events index on PostgreSQL, and to **skybleak** for the freetext, CIDR and integer fixes. Thanks
also to everyone who contributed code to this release: **Sami Mokaddem**, **Thomas Lacroix**,
**Christian Studer** and **Alexandre Dulaunoy**.

As always, thank you to everyone who reported issues. Happy sharing!

For more details and upgrade [https://github.com/MISP/MISP/releases/tag/v3.0.1](https://github.com/MISP/MISP/releases/tag/v3.0.1).
