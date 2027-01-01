#!/usr/bin/env python3
"""Refresh the MISP object templates and relationships used by Hugo (Python 3.9+)."""

import argparse
import io
import json
import math
from pathlib import Path
import re
import tarfile
import tempfile
from urllib.parse import quote
from urllib.request import Request, urlopen
from uuid import UUID

REPOSITORY = "https://github.com/MISP/misp-objects"
LIMIT = 64 * 1024 * 1024
RELATIONSHIPS = "relationships/definition.json"


def fetch(url, timeout):
    request = Request(url, headers={"User-Agent": "MISP-object-catalog/1.0"})
    with urlopen(request, timeout=timeout) as response:
        if not response.geturl().startswith("https://"):
            raise ValueError("Source redirected away from HTTPS")
        raw = response.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError("Download exceeds 64 MiB")
    return raw


def archive_files(stream):
    """Read definitions without extracting the archive to the filesystem."""
    root = None
    with tarfile.open(fileobj=stream, mode="r:gz") as archive:
        for member in archive:
            path = member.name.removeprefix("./")
            match = re.fullmatch(r"([^/]+/)?((?:objects/[^/]+|relationships)/definition\.json)", path)
            if not match:
                continue
            if not member.isfile() or any(p in (".", "..") for p in path.split("/")):
                raise ValueError(f"Invalid archive entry: {path}")
            prefix = match[1] or ""
            if root is None:
                root = prefix
            if root != prefix:
                raise ValueError("Multiple roots in archive")
            with archive.extractfile(member) as file:
                yield match[2], file


def directory_files(root):
    paths = sorted(root.glob("objects/*/definition.json"))
    for path in [root / RELATIONSHIPS, *paths]:
        if path.is_symlink() or path.parent.is_symlink():
            raise ValueError(f"Unexpected symlink: {path}")
        with path.open("rb") as file:
            yield path.relative_to(root).as_posix(), file


def check_text(record, fields, path):
    if not isinstance(record, dict):
        raise ValueError(f"{path}: expected a JSON object")
    for field in fields:
        if not isinstance(record.get(field), str) or not record[field].strip():
            raise ValueError(f"{path}: invalid {field}")


def string_list(value):
    return isinstance(value, list) and all(isinstance(s, str) and s.strip() for s in value)


def validate_template(obj, path):
    check_text(obj, ["meta-category"], path)
    name = obj["name"]
    if (name != path.split("/")[1] or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", name)
            or name.lower() in ("relationships", "index")):
        raise ValueError(f"{path}: invalid or conflicting template name {name!r}")
    attrs = obj.get("attributes")
    if not isinstance(attrs, dict) or not attrs:
        raise ValueError(f"{path}: missing attributes")
    for key in ("required", "requiredOneOf"):
        fields = obj.get(key, [])
        if not string_list(fields) or not set(fields).issubset(attrs):
            raise ValueError(f"{path}: invalid {key} relations")
    for relation, attr in attrs.items():
        check_text(attr, ["misp-attribute", "description"], f"{path}: {relation}")
        if not relation.strip() or type(attr.get("ui-priority")) not in (int, float):
            raise ValueError(f"{path}: invalid relation or UI priority for {relation!r}")
        for key in ("multiple", "to_ids", "disable_correlation", "recommended"):
            if key in attr and type(attr[key]) is not bool:
                raise ValueError(f"{path}: invalid {key} for {relation}")
        for key in ("categories", "sane_default", "values_list"):
            if key in attr and not string_list(attr[key]):
                raise ValueError(f"{path}: invalid {key} for {relation}")


def validate_relationships(definition):
    values = definition.get("values")
    if not isinstance(values, list) or not values:
        raise ValueError("Expected a non-empty relationship list")
    by_name = {}
    for value in values:
        check_text(value, ["name", "description"], RELATIONSHIPS)
        name = value["name"]  # Exact spelling matters, even a legacy trailing space.
        if name in by_name or not value.get("format") or not string_list(value["format"]):
            raise ValueError(f"Duplicate relationship or invalid format: {name!r}")
        if "opposite" in value:
            check_text(value, ["opposite"], name)
        by_name[name] = value
    for name, value in by_name.items():
        if "opposite" in value and by_name.get(value["opposite"], {}).get("opposite") != name:
            raise ValueError(f"Missing or non-reciprocal opposite for {name!r}")


def catalog(files, revision=None):
    objects = {}
    relationships = None
    uuids = set()
    remaining = LIMIT
    for path, stream in files:
        raw = stream.read(remaining + 1)
        remaining -= len(raw)
        if remaining < 0:
            raise ValueError("Definitions exceed 64 MiB")
        try:
            record = json.loads(raw.decode("utf-8-sig"))
        except ValueError as exc:
            raise ValueError(f"{path}: {exc}") from exc
        check_text(record, ["name", "uuid", "description"], path)
        uid = UUID(record["uuid"])
        if uid in uuids or type(record.get("version")) is not int or record["version"] < 0:
            raise ValueError(f"{path}: duplicate UUID or invalid version")
        uuids.add(uid)
        if path == RELATIONSHIPS:
            if relationships is not None:
                raise ValueError("Duplicate relationship definition")
            validate_relationships(record)
            relationships = record
        else:
            validate_template(record, path)
            slug = record["name"].lower()
            if slug in objects:
                raise ValueError(f"{path}: duplicate template path")
            objects[slug] = record
    if not objects or not relationships:
        raise ValueError("Expected both objects/*/definition.json and relationships/definition.json")
    return {"repository": REPOSITORY, "revision": revision, "objects": objects,
            "relationships": relationships}


def load_source(source=None, ref="main", timeout=30):
    if source:
        path = Path(source)
        if path.is_dir():
            return catalog(directory_files(path))
        with path.open("rb") as stream:
            return catalog(archive_files(stream))

    api = "https://api.github.com/repos/MISP/misp-objects/commits/"
    revision = json.loads(fetch(api + quote(ref, safe=""), timeout)).get("sha")
    if not isinstance(revision, str) or not re.fullmatch("[0-9a-f]{40}", revision):
        raise ValueError("Invalid upstream revision")
    archive = fetch("https://codeload.github.com/MISP/misp-objects/tar.gz/" + revision, timeout)
    return catalog(archive_files(io.BytesIO(archive)), revision)


def update(root, **options):
    data = load_source(**options)
    output = root / "assets/data/objects.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    # Hugo reads and publishes this single snapshot. Never leave a partial update.
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        path = Path(temp) / output.name
        with path.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False)
            file.write("\n")
        path.replace(output)
    print(f"{output}: {len(data['objects'])} templates, "
          f"{len(data['relationships']['values'])} relationships ({data['revision'] or 'local'})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--website-root", type=Path, default=Path(__file__).resolve().parents[1])
    origin = parser.add_mutually_exclusive_group()
    origin.add_argument("--ref", default="main", help="Upstream branch, commit or tag (default: main)")
    origin.add_argument("--source", type=Path, help="Local misp-objects checkout or .tar.gz archive")
    parser.add_argument("--timeout", type=float, default=30, help="HTTPS timeout in seconds")
    args = parser.parse_args()
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("--timeout must be positive and finite")
    try:
        update(args.website_root, source=args.source, ref=args.ref, timeout=args.timeout)
    except (OSError, ValueError, tarfile.TarError, EOFError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
