#!/bin/bash
# Fetch the DUTh op-amp netlist and make duth_opamp.spice from it.
#
# The netlist is not part of this repository: its circuit is DUTh IC Design Course material,
# published in JasonDim/duth-sky130-opamp-tinytapeout with the course author's permission but
# not relicensed (see that repository's NOTICE.md, part 2).  So it is downloaded here, from a
# pinned commit, and checked against a known SHA-256.
#
# The only change: the .subckt/.ends lines are uncommented and .end removed, so the netlist
# can be included as a subcircuit.
set -euo pipefail
cd "$(dirname "$0")"
COMMIT=50cf3739f52e8f1b3b31ea1af638111747500ac6
URL=https://raw.githubusercontent.com/JasonDim/duth-sky130-opamp-tinytapeout/$COMMIT/design/xschem/netlists/opamp_for_symbol.spice
SHA=55a4e983453b9f37e7ce145aed3017acdd9e1ad49d35e1964d9102b0dad620a7
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
curl -fsSL "$URL" -o "$tmp"
echo "$SHA  $tmp" | sha256sum -c --quiet - || { echo "get_opamp.sh: checksum mismatch for $URL" >&2; exit 1; }
{
  echo "* DUTh sky130 op-amp (opamp_for_symbol), fetched by get_opamp.sh from"
  echo "* $URL"
  echo "* (not redistributed here; see get_opamp.sh).  Changed: .subckt/.ends uncommented, .end removed."
  sed -e 's/^\*\*\.subckt /.subckt /' -e 's/^\*\*\.ends$/.ends/' -e '/^\.end$/d' "$tmp"
} > duth_opamp.spice
echo "wrote duth_opamp.spice"
