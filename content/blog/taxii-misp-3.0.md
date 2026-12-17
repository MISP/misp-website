---
title: "Testing TAXII 2.1 sharing end to end with MISP 3.0"
description: "If your tool can only poll a TAXII collection, use OpenTAXII and cabby to check which indicators it can read from MISP 3.0."
date: 2026-12-17
layout: post
author:
  - MISP Project team
tags: ["MISP", "MISP v3", "TAXII", "TAXII 2.1", "STIX", "OpenTAXII", "release"]
banner: /img/blog/taxii/push.png
banner_alt: "The Actions menu for a test server in MISP 3.0 shows the option to push all filtered data to the TAXII server."
---

**[Native MISP synchronisation](https://circl.lu/doc/misp/sharing/) is the foundation of
intelligence sharing between MISP instances.** It lets partners exchange events and updates
with their context, while respecting distribution settings and sharing groups.
When integrating a tool that supports the [MISP REST API](https://circl.lu/doc/misp/automation/),
use the API to work directly with MISP data.

Where does **TAXII 2.1** fit? Some tools cannot use the MISP REST API and offer only a
limited TAXII connector. A detection tool, for example, might poll a collection and accept
only a few types of STIX indicator patterns. MISP 3.0 can push selected data to a private
OpenTAXII collection that the tool can read without direct access to MISP.

Suppose your event contains two domains. You marked one for detection and kept the other
for context. Which ones can the tool see? We’ll use cabby to check what the collection
contains, then verify which patterns the tool accepts.

## What’s new for TAXII 2.1

On 16 December we released new versions of the **MISP-maintained forks** of
[OpenTAXII](https://github.com/MISP/OpenTAXII), [cabby](https://github.com/MISP/cabby)
and [libtaxii](https://github.com/MISP/libtaxii). Look for the `misp-` prefix on PyPI
to install the MISP versions.

- **[misp-opentaxii 1.1.0](https://pypi.org/project/misp-opentaxii/)** lets you limit how
  many versions of each object a collection keeps. When a remote TAXII 2.1 server times out
  during synchronisation, the transfer tool retries with a smaller page and keeps its place.
  You can also resume an interrupted transfer using the server’s pagination token.
- **[misp-cabby 1.1.0](https://pypi.org/project/misp-cabby/)** includes the
  [`taxii-21` command and `cabby.Client` Python API](https://misp.github.io/cabby/taxii21.html).
  Use either to discover API roots, list collections and retrieve STIX objects.

## Test a TAXII 2.1 feed with two domains

The [TAXII chapter in misp-book](https://circl.lu/doc/misp/taxii/) walks you through the
complete MISP 3.0 integration, from installing OpenTAXII and configuring HTTPS to checking
the first poll in Taegis XDR. You can use the same setup with another TAXII 2.1 client.

1. **Start with an empty, private collection.** Give MISP a write-only account and the
   client a separate read-only account. [Check both accounts](https://circl.lu/doc/misp/taxii/#check-access-before-pushing)
   before you share anything.
2. **Publish a test event.** On an isolated MISP instance, add `taxii-check.example` with
   **For IDS** enabled and `context-only.example` with **For IDS** disabled. Review the event,
   apply the `export:taegis` tag and publish it.
3. **Push just that event.** Under **Sync → Integrations → TAXII Servers**, discover the
   collection and copy the [filter rules from the guide](https://circl.lu/doc/misp/taxii/#configure-the-built-in-taxii-connector).
   Substitute your event ID and keep `"to_ids": 1`. Save the connector, then select
   **Push all filtered data to TAXII server** from its Actions menu.

![The Actions menu for the Taegis test server in MISP 3.0.](/img/blog/taxii/push.png "Publishing the event and pushing it to OpenTAXII are separate steps. Screenshot from the [MISP User Guide](https://circl.lu/doc/misp/taxii/) ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)).")

### Read the collection with the MISP version of cabby

The guide shows how to [read the collection with curl](https://circl.lu/doc/misp/taxii/#read-the-collection-as-the-consumer).
To do the same check with cabby, install `misp-cabby` in a Python 3.11 or newer virtual
environment. In the shell where you ran the guide’s access checks, `$root` is the API root
URL and `$cid` is the collection UUID. Each command prompts for the read-only account’s password.

```bash
taxii-21 "$root" --user taegis-read objects "$cid" --match type=indicator |
    jq -r '.objects[]?.pattern'
taxii-21 "$root" --user taegis-read objects "$cid" | jq .
```

The first command should print one STIX indicator pattern.

```text
[domain-name:value = 'taxii-check.example']
```

The second command shows **all the returned objects**. Check that `context-only.example`
is absent from every one of them.
This second check matters because MISP can also export reports, identities and relationships.
A type filter can select an event without excluding everything else in it.

Once the contents match what you intended to share, connect your tool. Add another approved
test domain, republish the event and push again. Check that the new pattern appears in
OpenTAXII. After the tool’s next poll, check its ingestion logs or indicator list to confirm
that it accepted the pattern. Repeat this check for each indicator type you plan to share.

## Support for legacy TAXII 1.x deployments

If you still exchange TAXII 1.0 or 1.1 messages, we continue to maintain that support in
OpenTAXII and cabby. Our fork of libtaxii, [misp-libtaxii 1.3.0](https://pypi.org/project/misp-libtaxii/),
handles the XML messages used by these older protocols. For new integrations that require
TAXII, we recommend version 2.1.

## Tell us how it went

Which TAXII 2.1 client did you try? Did it accept the patterns you expected? We welcome bug reports
and ideas for improving the tools and the guide. Open an issue for
[OpenTAXII](https://github.com/MISP/OpenTAXII/issues), [cabby](https://github.com/MISP/cabby/issues),
[the MISP connector](https://github.com/MISP/MISP/issues) or
[misp-book](https://github.com/MISP/misp-book/issues). For libtaxii, please mention the
library version in the report for the client or server that uses it.

Include the software and TAXII versions, the step you tried and the result you expected.
A small example with synthetic data helps us reproduce the issue without exposing your
indicators or credentials.

## Release notes

Expand each release below to read the notes from 16 December 2026. All three projects
now support Python 3.11 through 3.15. The cabby announcement focuses on legacy TAXII 1.x
support. The same release also includes the TAXII 2.1 client used above.

<details>
<summary><strong>OpenTAXII v1.1.0 released with major improvements</strong></summary>

[Original release notes on GitHub](https://github.com/MISP/OpenTAXII/releases/tag/1.1.0)

We are pleased to announce the release of **OpenTAXII v1.1.0**, the open-source TAXII server maintained by the MISP Project for the exchange of cyber threat intelligence.

This release brings significant improvements to TAXII 2.1 operations, deployment automation, synchronisation reliability and database maintenance. It also modernises the Python ecosystem underpinning OpenTAXII, with support for Python 3.11 to 3.15, SQLAlchemy 2.1, reproducible dependency management with `uv`, and automated publishing to PyPI.

Together with the releases of **misp-libtaxii v1.3.0** and **misp-cabby v1.1.0**, this release represents another important step towards a more sustainable and interoperable open-source TAXII ecosystem.

### Highlights

#### Improved TAXII 2.1 collection management

- Introduced collection cleanup based on the date objects were added and the number of object versions to retain, helping operators manage growing threat intelligence collections.
- Preserved existing TAXII 2 collection permissions when updating accounts, including password changes.
- Improved validation of collection grants against collection UUIDs across TAXII 2 API roots, while retaining collection name lookups for TAXII 1.
- Allowed STIX objects with missing references by default, with an optional strict validation mode. This improves interoperability when exchanging partial STIX datasets across platforms.
- Added documentation covering TAXII 2.1 configuration, collection permissions, reader provisioning and STIX exchange.

#### New deployment and management tooling

OpenTAXII now includes deployment and management scripts designed to simplify installation and operation on Debian and Ubuntu hosts.

- Introduced `opentaxii-ctl.py` and `opentaxii-ctl.sh` for deploying, managing and synchronising OpenTAXII instances.
- Added support for incremental exchange with remote TAXII 2.1 servers through the `sync`, `copy` and `pull` operations.
- Consolidated the Python deployment tool around a shared transfer engine for `misp-cabby` and `curl`, providing consistent paging, pushing and retry behaviour.
- Introduced `setup-env.sh` to provide a single, reproducible Python environment for the server and deployment scripts, including Gunicorn, the TAXII client and the selected database driver.
- Simplified deployment updates: a Git pull followed by the deployment tool's `install` operation updates the server using the locked dependencies from the checkout.
- Created a collection named `Feed` by default when no local collection title is configured.
- Improved command help, configuration handling and diagnostic reporting, including redaction of credentials and token-signing secrets.

#### More resilient synchronisation with remote TAXII servers

Long-running TAXII transfers can be affected by slow remote servers, transient gateway failures and network timeouts. This release introduces substantial improvements to make synchronisation more resilient in these conditions.

- Automatically retries pages affected by read timeouts and HTTP 502, 503 or 504 responses.
- Progressively reduces the requested page size on each retry while preserving the pagination token. For a page size of 100, successive retries request 80, 60, 40, 20 and 10 objects before subsequent pages return to the configured size.
- Retries HTTP 504 responses and read timeouts more quickly, using an immediate retry followed by delays of 2, 4, 8 and 16 seconds.
- Retains longer backoff intervals for HTTP 502 and 503 responses to allow time for remote services to recover.
- Avoids unnecessary replay of failed requests through `curl` after a server response or read timeout.
- Supports URL-encoded and repeatedly encoded pagination tokens supplied through `--next`, facilitating the resumption of interrupted transfers.
- Ensures consistent ordering of `--match` filters between the Python and shell tools, preserving synchronisation watermarks when switching between them.
- Provides more actionable guidance when a timeout or gateway error indicates that a smaller page size (`--limit`) may be required.

#### Improved handling of malformed STIX objects

- Invalid STIX objects that cannot be validated or stored now receive an HTTP 400 response instead of triggering an internal server error (HTTP 500).
- Improved handling of malformed or missing identifiers, unsupported identifier lengths or encodings, and timestamps that cannot be stored by the database.
- Synchronisation can continue after an object is rejected, including when its identifier cannot be encoded as valid UTF-8 for diagnostic logs.

These improvements help prevent individual malformed objects from interrupting the exchange of larger threat intelligence datasets.

#### SQLAlchemy 2.1 and database schema compatibility

OpenTAXII has migrated from SQLAlchemy 1.4 to SQLAlchemy 2.1, modernising its persistence layer without changing the existing database schema.

- Migrated database models to `DeclarativeBase` and typed `Mapped[]` declarations.
- Replaced deprecated SQLAlchemy APIs and adopted SQLAlchemy's native typing support.
- Added a database schema snapshot test covering tables, columns, data types, nullability, defaults, keys and indexes.
- Added checks against both the declared models and databases created by the test suite to detect unintended schema changes across tested database engines.

**Existing databases are expected to remain compatible without a schema migration for the SQLAlchemy upgrade.** As with any production upgrade, operators should back up their database and verify the upgraded deployment before returning it to service.

#### Modern Python packaging and automated releases

- Support for Python 3.11, 3.12, 3.13, 3.14 and 3.15.
- Migrated package metadata, dependencies, optional database drivers and development dependency groups to `pyproject.toml`.
- Adopted `uv` and `uv.lock` for reproducible development, testing, Docker builds and deployments.
- Integrated `misp-libtaxii` 1.3.0 and `misp-cabby` 1.1.0 directly from PyPI, replacing dependencies on their Git development branches.
- Updated dependencies and development tools, with a specific `lxml` constraint in PyPy test environments to work around an XML-processing compatibility issue.
- Introduced automated PyPI publishing when a GitHub release is published, using a trusted publisher and SHA-pinned GitHub Actions.
- Added release checks that verify the Git tag against the built package version, install the wheel with its PyPI dependencies, import `opentaxii` and test the `opentaxii-sync-data` command before publishing.
- Improved the release documentation and fixed the Quarto documentation build for changelog entries containing Git comments.

### Installation and upgrade

OpenTAXII is available on PyPI as `misp-opentaxii`:

```bash
pip install --upgrade misp-opentaxii
```

Alternatively, in a Python environment managed with `uv`:

```bash
uv pip install --upgrade misp-opentaxii
```

For developers contributing to the project:

```bash
git clone https://github.com/MISP/OpenTAXII.git
cd OpenTAXII
uv sync
```

For production deployments, consult the deployment documentation for the Debian/Ubuntu management scripts, supported database drivers and configuration options. Note the updated Python requirements and the new default `Feed` collection behaviour when upgrading an existing deployment.

### A commitment to open threat intelligence exchange

OpenTAXII v1.1.0 reinforces the MISP Project's commitment to maintaining open-source implementations of threat intelligence exchange standards. By supporting existing TAXII 1 deployments alongside TAXII 2.1, improving interoperability with remote platforms and strengthening the reliability of large-scale synchronisation, the project helps organisations exchange threat intelligence without depending on proprietary infrastructure.

### Resources

- Source code and documentation: [MISP/OpenTAXII](https://github.com/MISP/OpenTAXII)
- PyPI package: [misp-opentaxii](https://pypi.org/project/misp-opentaxii/)
- Companion TAXII client: [MISP/cabby](https://github.com/MISP/cabby)
- Companion TAXII library: [MISP/libtaxii](https://github.com/MISP/libtaxii)
- MISP Project: [www.misp-project.org](https://www.misp-project.org/)

### Acknowledgements

Many thanks to **Christian Studer** and **Alexandre Dulaunoy** for their contributions to the deployment tooling, synchronisation improvements, database modernisation, TAXII 2.1 functionality, documentation and release infrastructure.

As always, contributions, feedback and bug reports from the open-source threat intelligence community are welcome.

</details>

<details>
<summary><strong>misp-cabby v1.1.0 released</strong></summary>

[Original release notes on GitHub](https://github.com/MISP/cabby/releases/tag/1.1.0)

We are pleased to announce the release of **misp-cabby v1.1.0**, an open-source Python client for TAXII 1.x, maintained by the MISP Project.

This release focuses on modernising the Python packaging and development workflow, extending Python version compatibility, and improving the reliability of the continuous integration and release processes. It also integrates the newly released **misp-libtaxii v1.3.0**.

### Highlights

#### Extended Python compatibility

- Support for Python 3.11, 3.12, 3.13, 3.14 and 3.15.
- Updated dependencies to their latest releases.
- Integration of `misp-libtaxii` 1.3.0 directly from PyPI.
- Retained a minimum `lxml` version of 6.1.3 on PyPy to accommodate a compatibility issue observed with `lxml` 6.2.1 during TAXII 1.x XML testing.

#### Modernised packaging and development workflow

- Migrated package metadata and configuration to `pyproject.toml`.
- Introduced dependency groups for improved dependency management.
- Adopted `uv` and its lockfile for reproducible development environments.
- Migrated documentation dependencies from an optional extra to a dedicated dependency group.
- Updated the development documentation to reflect the new tooling and dependency requirements.

#### Improved continuous integration and release quality

- Automated tests and Flake8 checks now run on every push, rather than only on pull requests.
- Added a pre-publication check to ensure that the `cabby` module can be successfully imported from the generated Python wheel.
- Restored the continuous integration workflow and Flake8 configuration affected by the packaging migration.

These improvements contribute to a more reliable and maintainable TAXII client, while reducing the risk of packaging and dependency regressions.

### Installation and upgrade

Install or upgrade misp-cabby directly from PyPI:

```bash
pip install --upgrade misp-cabby
```

Alternatively, using `uv`:

```bash
uv pip install --upgrade misp-cabby
```

For developers contributing to the project:

```bash
git clone https://github.com/MISP/cabby.git
cd cabby
uv sync
```

### A note on TAXII 1.x sustainability

This release continues the MISP Project's commitment to maintaining open-source threat intelligence exchange protocols and their associated software libraries. Although TAXII 1.x is an older protocol, maintaining its ecosystem remains important for interoperability with existing threat intelligence platforms and operational deployments.

### Resources

- Source code: [github.com/MISP/cabby](https://github.com/MISP/cabby)
- PyPI package: [misp-cabby](https://pypi.org/project/misp-cabby/)
- Companion library: [MISP/libtaxii](https://github.com/MISP/libtaxii)
- MISP Project: [www.misp-project.org](https://www.misp-project.org/)

### Acknowledgements

Many thanks to **Christian Studer** for his work on modernising the packaging, extending Python compatibility and strengthening the testing and release infrastructure.

As always, contributions, feedback and bug reports from the open-source community are welcome.

</details>

<details>
<summary><strong>misp-libtaxii 1.3.0 released – Modern Python support and packaging</strong></summary>

[Original release notes on GitHub](https://github.com/MISP/libtaxii/releases/tag/1.3.0)

We are pleased to announce the release of **misp-libtaxii 1.3.0**, an update focused on modernising the Python ecosystem integration, improving dependency management, and strengthening the reliability of the release process.

This release ensures that misp-libtaxii remains a maintained and dependable library for TAXII 1.x interoperability within the MISP ecosystem and beyond.

### What's new?

#### Extended Python compatibility

- Support for Python 3.11 through Python 3.15.
- Updated minimum dependency versions to benefit from upstream improvements and fixes.
- Specific handling of `lxml` dependencies on PyPy to address compatibility issues encountered during TAXII 1 XML testing.

#### Modern Python packaging

- Migration of package metadata and build configuration to `pyproject.toml`.
- Adoption of an SPDX licence identifier.
- Introduction of dependency groups and a `uv.lock` file for reproducible development environments.
- Integration of `uv` for streamlined dependency management and development workflows.

#### Improved release reliability

- Verification that the generated Python wheel can be successfully installed and executed before publication.
- Improved consistency between development and distribution environments.
- Updated documentation covering installation and local development.

### Installation and upgrade

misp-libtaxii is available on PyPI:

```sh
pip install --upgrade misp-libtaxii
```

For developers working directly with the source code, dependencies can now be installed using:

```sh
uv sync
```

### Compatibility notice

Starting with version 1.3.0, **Python 3.11 is the minimum supported Python version**. Users running older Python versions should upgrade their environments before installing this release.

### Acknowledgements

Many thanks to **Christian Studer** for modernising the packaging infrastructure, extending Python compatibility, updating dependencies, and improving the release process.

Maintaining open-source interoperability libraries is essential to ensuring the long-term sustainability of cyber threat intelligence exchange, including established protocols such as TAXII 1.x.

### Resources

- Source code: https://github.com/MISP/libtaxii
- PyPI: https://pypi.org/project/misp-libtaxii/
- MISP Project: https://www.misp-project.org/

</details>

## Funding

ENSOC – European Network of SOCs – is an initiative co-financed by the European Cybersecurity Competence Centre (ECCC) under the call DIGITAL-ECCC-2022-CYBER-03 (Grant Agreement No. 101127660). The initiative aims to establish a cross-border platform that strengthens the analysis, detection and prevention of cyber threats through data sharing and the collaborative development of cybersecurity tools.

![Co-funded by the European Union and the European Cybersecurity Competence Centre](/img/blog/taxii/eu-eccc.png)
