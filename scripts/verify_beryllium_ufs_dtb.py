#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0
"""Static checks for the Beryllium UFS boot-storage DT wiring."""
import argparse
from pathlib import Path
from verify_beryllium_nvt_dtb import parse_dtb, phandle_index, cells, strings, require, require_enabled

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("dtb", type=Path)
args = p.parse_args()
nodes = parse_dtb(args.dtb.read_bytes())
handles = phandle_index(nodes)

def find(compatible):
    matches = [path for path, props in nodes.items()
               if compatible in strings(props.get("compatible", b""))]
    require(len(matches) == 1, f"expected one {compatible}, found {len(matches)}")
    require_enabled(nodes, matches[0])
    return matches[0]

def ref(path, prop):
    values = cells(nodes[path].get(prop, b""), f"{path}:{prop}")
    require(values and values[0] in handles, f"{path}: unresolved {prop}")
    return values, handles[values[0]]

def supply(path, prop):
    values, provider = ref(path, prop)
    require(len(values) == 1, f"{path}: malformed {prop}")
    parent = provider.rsplit("/", 1)[0] or "/"
    name = provider.rsplit("/", 1)[-1]
    import re
    rpmh = ("qcom,pm8998-rpmh-regulators" in strings(nodes[parent].get("compatible", b""))
            and re.fullmatch(r"(?:ldo|smps|smp|lvs)\d+", name))
    require("regulator-name" in nodes[provider] or rpmh, f"{prop}: invalid regulator")
    require_enabled(nodes, provider)
    print(f"{prop}: {provider}")

host = find("qcom,sdm845-ufshc")
phy = find("qcom,sdm845-qmp-ufs-phy")
values, lanes = ref(host, "phys")
require(len(values) == 1, "expected zero-cell UFS PHY specifier")
require(lanes.startswith(phy + "/"), "UFS host PHY is not under the UFS PHY controller")
require(cells(nodes[lanes].get("#phy-cells", b""), lanes) == [0], "unexpected PHY cells")
require_enabled(nodes, lanes)
require(strings(nodes[host].get("phy-names", b"")) == ["ufsphy"], "unexpected PHY name")
require(strings(nodes[host].get("reg-names", b"")) == ["std", "ice"], "missing UFS ICE register region")
for path, props in ((host, ("vcc-supply",)), (phy, ("vdda-phy-supply", "vdda-pll-supply"))):
    for prop in props:
        supply(path, prop)
def specifiers(path, prop, cell_property):
    """Walk every phandle plus provider-defined argument cells."""
    values = cells(nodes[path].get(prop, b""), f"{path}:{prop}")
    require(values, f"{path}: missing {prop}")
    result = []
    offset = 0
    while offset < len(values):
        handle = values[offset]
        require(handle in handles, f"{path}:{prop}: unresolved provider at cell {offset}")
        provider = handles[handle]
        require_enabled(nodes, provider)
        count = cells(nodes[provider].get(cell_property, b""), f"{provider}:{cell_property}")
        require(len(count) == 1, f"{provider}: missing or invalid {cell_property}")
        end = offset + 1 + count[0]
        require(end <= len(values), f"{path}:{prop}: truncated specifier")
        result.append(provider)
        offset = end
    return result

for path in (host, phy):
    for prop, count_prop, names_prop in (
            ("clocks", "#clock-cells", "clock-names"),
            ("resets", "#reset-cells", "reset-names")):
        providers = specifiers(path, prop, count_prop)
        names = strings(nodes[path].get(names_prop, b""))
        require(len(names) == len(providers), f"{path}: {names_prop} count mismatch")
        require(len(set(names)) == len(names), f"{path}: duplicate {names_prop}")
        for name, provider in zip(names, providers):
            print(f"{path}:{name}: {provider}")
iommu_providers = specifiers(host, "iommus", "#iommu-cells")
for provider in iommu_providers:
    print(f"UFS IOMMU: {provider}")
print(f"UFS host: {host}; PHY: {phy}")
print("Static UFS DT checks PASS; storage, ICE and mounts require hardware testing.")
