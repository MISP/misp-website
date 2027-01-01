# MISP Website

This is the repository of MISP website. The current online version of this portal can be found at [misp-project.org](https://www.misp-project.org/).

## Compiling a local version of the website

The MISP website is based on Hugo, a static site generator. If you plan on contributing major changes to the website, it is important to have a local version, so as to test your changes. 

To compile a local version of the website, run the following commands in a terminal:

1. Install [Hugo Extended 0.165.0 and its prerequisites](https://gohugo.io/getting-started/installing/), matching the version used in CI.

2. Clone the misp-website repository
    ```
    git clone https://github.com/MISP/misp-website.git
    ````
3. Change into your new directory
    ```
    cd misp-website
    ```
4. Init submodules
   ```
   git submodule init
   git submodule update
   ```
5. Build the site and make it available on a local server.
    ```
    hugo server
    ```

6. To preview your site in your web browser, navigate to [http://localhost:1313](http://localhost:1313).


## Mermaid diagrams

The [community-building and federation guide](content/guidelines-for-building-and-federated-cybersecurity-information-sharing-communities.md)
uses Mermaid sources and committed SVGs in `static/img/community-guidelines/`.
The [governance page](content/governance.md) uses the same theme and stores its
diagram in `static/img/governance/`.
The SVGs render without browser-side JavaScript; each diagram links to its source
and full-size image. Edit the `.mmd` files, then regenerate the SVGs and manifest.
Hugo builds need no additional diagram dependencies.

`assets/diagrams/theme.json` and `misp-logo.svg` are copied unchanged from
[MISP/misp-book at 047e7cba326ad195a486a8fb671fb6654a5832e7](https://github.com/MISP/misp-book/tree/047e7cba326ad195a486a8fb671fb6654a5832e7/assets/diagrams).
The renderer is adapted from that revision's `render.py`. It preserves the book's
palette, font, semantic classes (`accent`, `muted`, `caution`, `success`), rounded
shapes, edge-label backgrounds, and logo frame. Keep presentation in the shared
theme; sources describe meaning and include `accTitle` and `accDescr`.

To regenerate, install Playwright for Python in a local virtual environment and
provide Chromium (or its path with `--chromium`). Download the pinned Mermaid
browser bundle, then run:

```sh
curl -fL https://cdn.jsdelivr.net/npm/mermaid@11.12.0/dist/mermaid.min.js -o /tmp/mermaid-11.12.0.min.js
python3 scripts/render_community_diagrams.py --mermaid-js /tmp/mermaid-11.12.0.min.js
python3 scripts/render_community_diagrams.py --mermaid-js /tmp/mermaid-11.12.0.min.js --diagram-set governance
```

Commit the sources, SVGs, and `manifest.json` together. The manifest records source,
theme, logo, and Mermaid bundle hashes. When updating the theme from the book,
update the pinned revision here and in the renderer, then regenerate all diagrams.

## Section links

Every Markdown heading includes a `#` permalink for navigating to or sharing that
section. These links work without JavaScript and use Hugo's existing heading IDs,
so table-of-contents links and previously shared URLs keep working. Use an explicit
heading ID (`## Section title {#stable-id}`) when a link must survive title changes.

## Blog images

The `banner` front matter supplies the thumbnail and sharing image. On individual
posts it appears in a compact featured-image panel with a full-size link. If the
same image is already embedded in the article, the featured panel is omitted so
the image appears once, in context. Set `show_banner: false` to omit the panel
while retaining the thumbnail and sharing image.

Use `banner_alt` for an accessible image description and `banner_caption` for an
optional visible caption. Images inside the article retain their natural aspect
ratio and receive space above and below. A Markdown image title becomes a visible
caption on blog posts:

```markdown
![The enrichment settings panel](/img/blog/mod2.png "Configure enrichment modules in MISP.")
```

## Embedding videos

Use the shared shortcode so videos have a visible, centered play button:

```text
{{< video src="/img/blog/demo.webm" title="Description of the demo" >}}
```

Videos start on click, tap, or keyboard activation instead of autoplaying. The
button returns when playback is paused or ends; native controls remain available,
including when JavaScript is disabled. Videos play inline on mobile, retain the
existing looping behavior, and preload metadata rather than requesting full
playback on page load. An optional `type` parameter sets the source MIME type.

## Updating the default feed catalogue

The feed catalogue is generated from the MISP **2.5** branch's
[`defaults.json`](https://github.com/MISP/MISP/blob/2.5/app/files/feed-metadata/defaults.json).
Python 3.9 or later is sufficient; no packages or API credentials are required.

```sh
python3 scripts/update_feeds.py --website-root .
hugo server
```

The script replaces the old list in `content/feeds.md` with a shortcode and
regenerates `layouts/shortcodes/feed-catalog.html`. It preserves the introduction,
usage instructions, overlap matrix and contribution instructions. Commit both
generated files alongside the script. Run the command again whenever the upstream
metadata changes; identical display metadata produces identical output.

For a standalone preview, run:

```sh
python3 scripts/update_feeds.py --output /tmp/feeds.html
```

Open that HTML file in a browser. To use a pinned or offline copy, add
`--source /path/to/defaults.json` to either command. HTTPS sources have a
30-second request timeout, adjustable with `--timeout`. Invalid metadata fails
before output is written. Only display fields are published; upstream headers,
rules and settings are excluded.

The responsive cards support search by name, provider, URL or tag, with format
and provider filters. All feeds remain visible when JavaScript is disabled.
Entries disabled in the source are included, and the source's `enabled` flag
appears in feed details; this does not report availability or the configuration
of a visitor's own MISP instance. Generating the page does not publish it;
deployment uses the existing website workflow.

Generator checks can be run with `python3 -m unittest discover -s tests`.

## Updating MISP objects and relationships

The **Data Models** menu links to the template catalogue at `/objects/` and the
relationship catalogue at `/objects/relationships/`. Refresh both together from
[MISP/misp-objects](https://github.com/MISP/misp-objects) with Python 3.9+ and
its standard library.

```sh
python3 scripts/update_objects.py --website-root .
python3 -m unittest discover -s tests
hugo server
```

The updater resolves `main` to a commit and reads every
`objects/*/definition.json` and `relationships/definition.json` from that
revision. Use `--ref <commit-or-tag>` to pin a revision or `--source <path>` for
a local checkout or a repository `.tar.gz` archive. Local imports omit the
revision. HTTPS requests default to a 30-second timeout, adjustable with
`--timeout`. Invalid definitions or broken opposite links stop the update
before it replaces the previous snapshot.

Review and commit **`assets/data/objects.json`** after each refresh. Hugo uses
`content/objects/_content.gotmpl` to generate a page for each template, with
lowercase URLs such as `/objects/domain-ip/`. The catalogue download at
`/data/objects.json` and the individual `definition.json` downloads preserve
the original names, field casing and relationship spellings. The existing
`/objects.html` and `/objects.pdf` references are maintained separately.

Both catalogues are readable without JavaScript. With JavaScript, searches and
filters are saved in the URL. Select a MISP attribute type on a template page
to find other templates using that type. Relationship links follow only
opposites declared upstream.

## Updating the taxonomy catalogue

The datamodels taxonomy section is generated from all `machinetag.json` files in
[`MISP/misp-taxonomies`](https://github.com/MISP/misp-taxonomies). Python 3.9 or
later is sufficient; no packages or API credentials are required.

```sh
python3 scripts/update_taxonomies.py --website-root .
hugo server
```

The collector resolves `main` to a commit and downloads that revision's archive.
It verifies that every taxonomy in `MANIFEST.json` is present, also includes any
unlisted taxonomy definitions, and validates all definitions before writing.
Version zero and predicate-only taxonomies are supported. The downloadable JSON
preserves the full manifest and every metadata field, including UUIDs, references,
colours, numerical values, predicates and value descriptions. It adds counts,
source links, the source revision and a canonical JSON SHA-256 for each definition.

Commit these generated files alongside the script and its CSS/JavaScript assets:

- `content/datamodels.md`: the list becomes `{{< taxonomy-catalog >}}`, preserving
  the introduction and other data-model sections.
- `layouts/shortcodes/taxonomy-catalog.html`: responsive cards with search over
  namespaces, descriptions, predicate/value labels, references and machine tags.
- `static/data/taxonomies.json`: the complete metadata download.

Search ignores case and accents and requires every space-separated term to match.
The tag-structure filter separates taxonomies with enumerated values from those
containing predicates only; sorting supports namespace or defined-tag count.
Cards show the version, description, counts, tag examples and source/JSON links.
All cards and expandable metadata remain available without JavaScript. Counts
describe defined tags, not every possible free-text tag. A deprecated flag, if
present in a source definition, is displayed without excluding the taxonomy.

For a standalone preview and metadata export:

```sh
python3 scripts/update_taxonomies.py --output /tmp/taxonomy-preview
```

Open `taxonomies.html` in that directory; its download links to the adjacent
`taxonomies.json`. To pin the upstream source, add `--ref <commit-or-tag>`. For
offline operation, add `--source /path/to/misp-taxonomies` or a repository
`.tar.gz` archive. Archives may contain the repository files at the root (as
produced by `git archive`) or beneath one common directory (GitHub downloads).
Offline snapshots without a known commit SHA omit the per-taxonomy upstream
Source/JSON links; the complete metadata download remains available. A directory
may provide its upstream commit in a `REVISION` file containing the full
40-character SHA. Clean Git checkouts use `HEAD`; changes to the manifest or
taxonomy files make the checkout a local snapshot. Network requests use a
30-second timeout and retry transient
failures up to twice; override the timeout with `--timeout`. Repeated runs with
identical source content produce identical output and preserve file timestamps.
Generation does not publish the website; deployment uses the existing workflow.

Run generator checks with `python3 -m unittest discover -s tests`.

## How to deploy the MISP website

The Pages workflow builds on pushes to `new` and every six hours. Each build
downloads the MISP CVE Atom feed from Vulnerability-Lookup and publishes a
same-origin plain-text copy for the security page's JavaScript reader. Hugo's
feed cache key changes hourly so subsequent builds can fetch new advisories.

Local builds need HTTPS access to `vulnerability.circl.lu` to populate this list.
A failed feed request times out after ten seconds and produces a warning without
preventing the site from building. The security page keeps a link to the full
Vulnerability-Lookup results even when the feed is unavailable or JavaScript is
disabled.

## Updating the module catalogue

The searchable `/modules/` page is generated from all public module Python files
in [MISP/misp-modules](https://github.com/MISP/misp-modules), covering expansion,
import, export, workflow action and gathering modules. The generator uses Python
3.9+ and its standard library to read module metadata without running module code.

```sh
python3 scripts/update_modules.py --website-root .
hugo server
```

The generator resolves `main` to a commit and reads that exact revision's archive.
Commit `layouts/shortcodes/module-catalog.html` and `static/data/modules.json`
alongside the generator, page, CSS and JavaScript. Re-running with identical
inputs produces identical output and preserves unchanged file timestamps.
Refresh whenever upstream modules change; generation uses the existing website
deployment workflow and does not publish by itself.

For a pinned source, add `--ref <commit-or-tag>`. For offline operation, add
`--source /path/to/misp-modules` or `--source /path/to/snapshot.tar.gz` (repository
files at the root or beneath a common wrapper directory). Clean Git checkouts
use `HEAD`; local snapshots can supply a full upstream commit SHA in a `REVISION`
file. Archives supplied offline and modified checkouts have no verified revision,
so source links use `main` and cards use initials. HTTP requests have a 30-second
timeout, adjustable with `--timeout`. Invalid metadata fails before output writes.
Underscore-prefixed helpers are excluded; every other module must provide static
module metadata (including typed declarations, constant references, simple
formatted strings, constant conditionals, data lookups and string joins).
Constants imported from `misp_modules/lib` or sibling modules, including aliased
imports such as `xdr.AUTH_REFERENCE`, are read from top-level data declarations in
the same snapshot. Static list/tuple unpacking and copies of static lists and
dictionaries are supported. A helper can return a dictionary built from static
positional arguments and constants defined in the helper module.
Helper source is read from the same snapshot; it is never imported or executed.
Gathering modules can declare feed output and parameter schemas in a static
`introspection()` return value.

The generator reads `documentation/topics.json` from the same snapshot and
matches modules by type and slug. It falls back to static `mispattributes.topics`
for modules missing from the index. The download includes these labels in
`attributes.topics`. Modules without topics remain visible under All topics.

Newly introduced dynamic metadata causes an explicit error
instead of silently omitting modules. Dynamic optional input/output declarations
are marked explicitly with a link to their source.

For a standalone preview and JSON export:

```sh
python3 scripts/update_modules.py --output /tmp/module-preview
```

Open `modules.html` in that directory. The responsive cards include names,
descriptions, categories, topics, requirements, inputs/outputs, authors and source links.
Search is case/accent insensitive and matches all space-separated terms; it can
be combined with the type and topic filters. All cards and details are available without
JavaScript. Logos use HTTPS URLs pinned to the same upstream revision, with
initials on missing or failed images. They require access to
`raw.githubusercontent.com`; no visitor search data is sent to any service.
The catalogue describes upstream integrations, not the enabled modules or runtime
availability of a particular MISP instance.

Run checks with `python3 -m unittest discover -s tests`.

## Updating the warning-list catalogue

The searchable `/warninglists/` page, linked under **Documentation**, is generated
from every `lists/*/list.json` in
[MISP/misp-warninglists](https://github.com/MISP/misp-warninglists). Python 3.9+
and its standard library are sufficient; no packages or API credentials are needed.

```sh
python3 scripts/update_warninglists.py --website-root .
hugo server
```

The script resolves `main` to a commit and downloads that revision's archive. It
validates every list before writing, then regenerates these two files:

- `layouts/shortcodes/warninglist-catalog.html`
- `static/data/warninglists.json`

Commit both generated files. Refresh them whenever upstream warning lists change.
Identical source content produces identical output and preserves unchanged file
timestamps. Generation does not publish the website; deployment uses the existing
website workflow.

Cards use the same responsive style as the module catalogue, with case/accent
insensitive search (all space-separated terms must match), match-type and attribute
filters, entry counts, versions, categories when supplied, matching attributes,
and up to five example entries. Lists matching `ALL` are included for every
attribute filter. All cards and details remain available without JavaScript.
Counts describe source entries and may include overlaps between lists; a match
is context for analysis, not proof that an indicator is benign. The catalogue
does not report the lists enabled in a visitor's MISP instance.

The metadata download retains every source field except the full `list` array,
adding counts, examples and revision-pinned source/JSON links. Large entry arrays
stay upstream to keep the website small. Downloads stream to a temporary file;
limits are 256 MiB per download/definition and 512 MiB of definitions per archive.

For a standalone preview and metadata export:

```sh
python3 scripts/update_warninglists.py --output /tmp/warninglist-preview
```

Open `warninglists.html` in that directory. Add `--ref <commit-or-tag>` to pin
the upstream source, or `--source /path/to/misp-warninglists` (or a repository
`.tar.gz` archive) for offline operation. Archives can have files at the root or
under one common wrapper directory. Clean Git checkouts use `HEAD`; plain
directories may supply a full upstream commit SHA in `REVISION`. Modified Git
checkouts and offline archives have no verified revision, so upstream source/JSON
links are omitted. Network requests use a 30-second timeout, adjustable with
`--timeout`.

Run checks with `python3 -m unittest discover -s tests`.
