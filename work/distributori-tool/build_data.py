#!/usr/bin/env python3
"""Build the static lookup dataset from ARERA exports and a Comune-CAP CSV."""

from __future__ import annotations

import argparse
import csv
import json
import re
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from pathlib import Path


NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def normalize(value: str) -> str:
    value = unicodedata.normalize("NFD", value.casefold())
    value = "".join(char for char in value if unicodedata.category(char) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", value).strip()


def normalize_phones(value: str) -> list[str]:
    phones = []
    for part in re.split(r"\s*-\s*|\s*[;,]\s*", value or ""):
        digits = re.sub(r"\D", "", part)
        if digits and digits not in phones:
            phones.append(digits)
    return phones


def normalize_url(value: str) -> str:
    value = (value or "").strip()
    if not value:
        return ""
    if not re.match(r"^https?://", value, flags=re.IGNORECASE):
        value = f"https://{value}"
    return value


def column_index(reference: str) -> int:
    letters = re.match(r"[A-Z]+", reference)
    if not letters:
        raise ValueError(f"Invalid cell reference: {reference}")
    result = 0
    for char in letters.group():
        result = result * 26 + ord(char) - 64
    return result - 1


def read_xlsx(path: Path) -> list[dict[str, str]]:
    with zipfile.ZipFile(path) as archive:
        shared: list[str] = []
        if "xl/sharedStrings.xml" in archive.namelist():
            root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
            shared = [
                "".join(node.text or "" for node in item.findall(".//m:t", NS))
                for item in root.findall("m:si", NS)
            ]

        sheet = ET.fromstring(archive.read("xl/worksheets/sheet1.xml"))
        rows: list[list[str]] = []
        for row in sheet.findall(".//m:sheetData/m:row", NS):
            values: dict[int, str] = {}
            for cell in row.findall("m:c", NS):
                index = column_index(cell.attrib["r"])
                raw = cell.find("m:v", NS)
                inline = cell.find("m:is", NS)
                value = ""
                if raw is not None:
                    value = shared[int(raw.text)] if cell.get("t") == "s" else (raw.text or "")
                elif inline is not None:
                    value = "".join(node.text or "" for node in inline.findall(".//m:t", NS))
                values[index] = value.strip()
            rows.append([values.get(i, "") for i in range(max(values, default=-1) + 1)])

    headers = rows[0]
    return [dict(zip(headers, row)) for row in rows[1:]]


def read_cap_csv(path: Path) -> tuple[dict[tuple[str, str], set[str]], dict[str, set[str]]]:
    caps: dict[tuple[str, str], set[str]] = defaultdict(set)
    caps_by_name: dict[str, set[str]] = defaultdict(set)
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle, delimiter=";"):
            province = row["sigla_provincia"].strip().upper()
            cap = row["cap"].strip().zfill(5)
            names = {
                normalize(row["denominazione_ita"]),
                normalize(row["denominazione_ita_altra"]),
            }
            for name in names:
                if name:
                    caps[(name, province)].add(cap)
                    caps_by_name[name].add(cap)
    return caps, caps_by_name


def distributor_from_row(row: dict[str, str], service: str) -> dict[str, str]:
    result = {
        "name": row.get("RAGIONE SOCIALE", "").strip(),
        "phones": normalize_phones(row.get("NUMERO DI PRONTO INTERVENTO", "")),
        "website": normalize_url(row.get("SITO WEB", "")),
    }
    if service == "gas" and row.get("TIPO GAS"):
        result["gasType"] = row["TIPO GAS"].strip()
    return result


def unique_distributors(items: list[dict[str, str]]) -> list[dict[str, str]]:
    seen: set[tuple[str, str, str, str]] = set()
    result = []
    for item in items:
        key = (item["name"], tuple(item["phones"]), item["website"], item.get("gasType", ""))
        if key not in seen:
            seen.add(key)
            result.append(item)
    return sorted(result, key=lambda item: (item["name"], item.get("gasType", "")))


def build_dataset(electricity_path: Path, gas_path: Path, cap_path: Path) -> dict:
    caps, caps_by_name = read_cap_csv(cap_path)
    places: dict[tuple[str, str], dict] = {}

    for service, source in (("electricity", electricity_path), ("gas", gas_path)):
        for row in read_xlsx(source):
            if service == "gas" and row.get("STATO", "").strip() != "Attivo":
                continue
            municipality = row.get("COMUNE", "").strip()
            province = row.get("PROVINCIA", "").strip().upper()
            key = (normalize(municipality), province)
            place_caps = caps.get(key, set())
            if not place_caps:
                place_caps = caps_by_name.get(normalize(municipality), set())
            if not place_caps and "/" in municipality:
                place_caps = caps_by_name.get(normalize(municipality.split("/", 1)[0]), set())
            place = places.setdefault(
                key,
                {
                    "municipality": municipality,
                    "province": province,
                    "region": row.get("REGIONE", "").strip(),
                    "caps": sorted(place_caps),
                    "electricity": [],
                    "gas": [],
                },
            )
            place[service].append(distributor_from_row(row, service))

    for place in places.values():
        place["electricity"] = unique_distributors(place["electricity"])
        place["gas"] = unique_distributors(place["gas"])

    sorted_places = sorted(
        places.values(),
        key=lambda place: (normalize(place["municipality"]), place["province"]),
    )
    return {
        "meta": {
            "generated": "2026-06-08",
            "territorialSource": "ARERA exports supplied on 2026-06-08",
            "capSource": "Garda Informatica Comune-CAP database, 2026-06-05, MIT",
            "placeCount": len(sorted_places),
        },
        "places": sorted_places,
    }


def compact_dataset(dataset: dict) -> dict:
    operators: list[list] = []
    operator_ids: dict[tuple, int] = {}

    def operator_id(operator: dict) -> int:
        key = (
            operator["name"],
            tuple(operator["phones"]),
            operator["website"],
            operator.get("gasType", ""),
        )
        if key not in operator_ids:
            operator_ids[key] = len(operators)
            operators.append([key[0], list(key[1]), key[2], key[3]])
        return operator_ids[key]

    places = [
        [
            place["municipality"],
            place["province"],
            place["region"],
            place["caps"],
            [operator_id(operator) for operator in place["electricity"]],
            [operator_id(operator) for operator in place["gas"]],
        ]
        for place in dataset["places"]
    ]
    return {"schema": 2, "meta": dataset["meta"], "operators": operators, "places": places}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--electricity", type=Path, default=Path("distributori_energia.xlsx"))
    parser.add_argument("--gas", type=Path, default=Path("distributori_gas.xlsx"))
    parser.add_argument("--caps", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("data/distributors.json"))
    parser.add_argument("--compact", action="store_true")
    args = parser.parse_args()

    dataset = build_dataset(args.electricity, args.gas, args.caps)
    if args.compact:
        dataset = compact_dataset(dataset)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(dataset, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    print(f"Wrote {dataset['meta']['placeCount']} places to {args.output}")


if __name__ == "__main__":
    main()
