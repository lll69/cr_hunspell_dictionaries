#!/usr/bin/env python3
# Copyright 2026 The Chromium Authors. All rights reserved.
# Use of this source code is governed by a BSD-style license that can be
# found in the LICENSE file.

"""A simple script for compiling the dictionaries to .bdic format."""

import argparse
import os
from pathlib import Path
import subprocess
import sys


# Any version != (3,0) also appears in the kSpecialVersionString array in
# src/components/spellcheck/common/spellcheck_common.cc . If you update a
# version number below, then please make a corresponding update there.
BDIC_VERSIONS = {
    "af_ZA": ( 3, 0),
    "bg_BG": ( 3, 0),
    "ca_ES": ( 3, 0),
    "cs_CZ": ( 3, 0),
    "cy_GB": ( 1, 0),
    "da_DK": ( 3, 0),
    "de_DE": ( 3, 0),
    "el_GR": ( 3, 0),
    "en_AU": (10, 1),
    "en_CA": (10, 1),
    "en_GB": (10, 1),
    "en_GB_oxendict": (10, 1),
    "en_US": (10, 1),
    "es_ES": ( 3, 0),
    "et_EE": ( 3, 0),
    "fa_IR": ( 9, 0),
    "fo_FO": ( 3, 0),
    "fr_FR": ( 3, 0),
    "gl":    ( 1, 0),
    "he_IL": ( 3, 0),
    "hi_IN": ( 3, 0),
    "hr_HR": ( 3, 0),
    "hu_HU": ( 3, 0),
    "hy":    ( 1, 0),
    "id_ID": ( 3, 0),
    "it_IT": ( 3, 0),
    "ko":    ( 3, 0),
    "lt_LT": ( 3, 0),
    "lv_LV": ( 3, 0),
    "nb_NO": ( 3, 0),
    "nl_NL": ( 3, 0),
    "pl_PL": ( 3, 0),
    "pt_BR": ( 3, 0),
    "pt_PT": ( 3, 0),
    "ro_RO": ( 3, 0),
    "ru_RU": ( 3, 0),
    "sh":    ( 3, 0),
    "sh":    ( 4, 0),
    "sk_SK": ( 3, 0),
    "sl_SI": ( 3, 0),
    "sq":    ( 3, 0),
    "sr":    ( 3, 0),
    "sr":    ( 4, 0),
    "sv_SE": ( 3, 0),
    "ta_IN": ( 3, 0),
    "tg_TG": ( 5, 0),
    "tr_TR": ( 4, 0),
    "uk_UA": ( 4, 0),
    "uk_UA": ( 5, 0),
    "vi_VN": ( 3, 0),
    "xx_XX": ( 3, 0),
} # yapf: disable

DIR = Path(__file__).resolve().parent


def get_cli_parser() -> argparse.ArgumentParser:
    """Get command-line parser."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-c",
                        "--convert-dict",
                        metavar="PROG",
                        help="path to convert_dict executable")
    return parser


def main(argv: list[str]):
    parser = get_cli_parser()
    opts = parser.parse_args(argv)
    convert_dict = opts.convert_dict

    if not convert_dict:
        print("(No convert_dict executable specified; dry run only)")

    os.chdir(DIR)
    status = 0

    for name, version in BDIC_VERSIONS.items():
        for dic_file in Path(f"{name}.dic"), Path(name) / f"{name}.dic":
            if dic_file.is_file():
                break
        if not dic_file.is_file():
            print(f"error: \"{name}\" dictionary not found", file=sys.stderr)
            status = 1
            continue

        print(f"[{name}]")

        aff_file = dic_file.with_suffix(".aff")
        delta_file = dic_file.with_suffix(".dic_delta")

        str_version = [str(x) for x in version]
        bdic_file = Path("-".join(name.split("_") + str_version) + ".bdic")

        # Quick-and-dirty timestamp dependency rule.
        def ts(path: Path) -> float:
            try:
                return path.stat().st_mtime
            except FileNotFoundError:
                return -1

        if ts(bdic_file) >= max(ts(dic_file), ts(aff_file), ts(delta_file)):
            continue

        conv_arg = dic_file.with_suffix("")
        if convert_dict:
            try:
                print(f"{convert_dict} {conv_arg}")
                subprocess.run([convert_dict, conv_arg], check=True)
                print(f"rename {conv_arg}.bdic -> {bdic_file}")
                conv_arg.with_suffix(".bdic").rename(bdic_file)
            except FileNotFoundError:
                print("error: executable not found", file=sys.stderr)
                return 1
            except subprocess.CalledProcessError:
                print(f"error: failed to convert \"{name}\" dictionary",
                      file=sys.stderr)
                status = 1
        else:
            print(f"## convert_dict {conv_arg}")
            print(f"## rename {conv_arg}.bdic -> {bdic_file}")

    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
