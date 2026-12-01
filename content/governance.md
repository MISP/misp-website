---
layout: page
title: MISP Model of Governance
permalink: /governance/
toc: true
---

MISP develops open source tools and standards for sharing threat intelligence. Users and contributors help shape what the project builds.

## Who makes decisions? {#misp-model-of-governance}

For significant changes to MISP core, maintainers seek consensus and record their decision in the issue or pull request. The lead developer decides when consensus cannot be reached. The [MISP core governance policy](https://github.com/MISP/MISP/blob/HEAD/GOVERNANCE.md) describes the decision process and how contributors can take on more responsibility. Other MISP repositories may have their own maintainers and contribution requirements.

## Features and Roadmap

Feature requests, bug reports and feedback come from people working in information security, intelligence, incident response and fraud analysis. They share feedback through GitHub issues, [community chat](/support/), MISP user groups, training sessions and the [annual MISP Summit](/misp-summit/).

Cyber exercises let participants test MISP in realistic scenarios and contribute ideas, requests for improvements and patches. For example, the project added a script to connect player-team MISP instances for [Locked Shields 2019](/2019/04/25/misp.2.4.106.released.html/).

The MISP core team uses this input to maintain the [roadmap](https://github.com/MISP/MISP/blob/HEAD/ROADMAP.md) and prioritise work by its impact across communities. The team also reviews experimental features as it considers future work.

## Standards and interoperability

The [MISP Standard Committee](https://www.misp-standard.org/committee/) maintains open specifications at [misp-standard.org](https://www.misp-standard.org/standards/). The specifications grew out of the formats used by the MISP software and let other tools exchange and model threat intelligence using the same formats.

- **IETF.** MISP contributors submit specifications such as [MispQL](https://datatracker.ietf.org/doc/draft-dulaunoy-mispql/) as individual Internet-Drafts through the Internet Engineering Task Force Datatracker for public review.
- **OASIS.** The [Cyber Threat Intelligence Technical Committee](https://oasis-open.github.io/cti-documentation/) maintains STIX. MISP [imports and exports STIX](https://github.com/MISP/misp-stix), and the OASIS Common Object Repository publishes the [MISP Extensions for STIX 2.1](https://github.com/oasis-open/cti-stix-common-objects/tree/main/extension-definition-specifications/misp-5ec).
- **Other standards and practices.** Defence and sector-specific requirements also shape how organisations classify and share information in MISP. Examples include taxonomies for [NATO classification markings](/datamodels/#taxonomy-nato) and [FIRST’s Traffic Light Protocol](/datamodels/#taxonomy-tlp).

[![MISP governance flowchart showing community and cyber exercise input to the roadmap, the core team's review of experimental features, and how MISP relates to MISP Standard, the IETF, OASIS CTI and other standards.](/img/governance/feedback-and-roadmap.svg "{.img-responsive}")](/img/governance/feedback-and-roadmap.svg)

[Mermaid source for the governance diagram](/img/governance/feedback-and-roadmap.mmd)

## Contributing

To propose a feature or report a bug, [open an issue in the MISP core repository](https://github.com/MISP/MISP/issues/new/choose) or in the [MISP repository](https://github.com/MISP) where the change belongs. See the [contribution guide](/contributing/) for ways to participate and the [Code of Conduct](https://github.com/MISP/MISP/blob/HEAD/code_of_conduct.md) for community expectations.

## How can you support MISP?

- Submit pull requests to [MISP repositories](https://github.com/MISP), contribute to tools such as [PyMISP](https://github.com/MISP/PyMISP) and [MISP Modules](https://github.com/MISP/misp-modules), or [audit the software](/security/).
- Improve the [documentation](/documentation/) or the [MISP book](https://github.com/MISP/misp-book).
- Extend shared classifications in [MISP Galaxy](https://github.com/MISP/misp-galaxy) and [MISP Taxonomies](https://github.com/MISP/misp-taxonomies), or contribute to [MISP Objects](https://github.com/MISP/misp-objects) and the [MISP standards](https://github.com/MISP/misp-rfc).
- [Help other users](/support/) with questions and troubleshooting.
- Support the project through [MISP Professional Services](/professional-services/) or help secure grants.

## Funding

The [Computer Incident Response Center Luxembourg (CIRCL)](https://www.circl.lu/) provides funding and resources to the MISP project. The [funding and sustainability statement](https://github.com/MISP/MISP/blob/HEAD/FUNDING.md) explains how the project is funded and how it retains its independence.

![CIRCL logo](/img/circl.png "{.img-responsive}")

From 1 September 2017 to 31 August 2019, the Connecting Europe Facility (CEF-TC-2016-3, Cyber Security) funded *Improving MISP as building blocks for next-generation information sharing*.

![Connecting Europe Facility funding logo](/img/cef.png "{.img-responsive}")

If you’re interested in co-funding a MISP project, [email the MISP team](mailto:info@misp-project.org).
