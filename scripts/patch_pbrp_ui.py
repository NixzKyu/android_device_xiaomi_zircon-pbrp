
#!/usr/bin/env python3

from pathlib import Path
import argparse
import html
import re
import sys


# ============================================================
# PBRP UI PATCHER
# Device: Xiaomi Zircon
# PBRP by NixzKyu
# OrangeFox device tree credit: PR (@Thetradergod)
# ============================================================

DEFAULT_ROOT = Path.home() / "pbrp"

START_MARKER = "<!-- NIXZKYU_PBRP_CREDITS_START -->"
END_MARKER = "<!-- NIXZKYU_PBRP_CREDITS_END -->"

MAINTAINER = "PBRP Maintainer: NixzKyu"
ORIGINAL_TREE = "OrangeFox Device Tree: PR (@Thetradergod)"


# ============================================================
# ARGUMENTS
# ============================================================

def parse_args():
    parser = argparse.ArgumentParser(
        description="PBRP UI Theme Customizer"
    )

    parser.add_argument(
        "--root",
        type=Path,
        default=DEFAULT_ROOT,
        help="PBRP source directory"
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without modifying files"
    )

    parser.add_argument(
        "--no-backup",
        action="store_true",
        help="Disable automatic backup"
    )

    return parser.parse_args()


# ============================================================
# PATH CONFIGURATION
# ============================================================

def configure_paths(root):
    root = root.expanduser().resolve()

    theme = root / "bootable/recovery/gui/theme"

    return {
        "root": root,
        "theme": theme,
        "extras": theme / "portrait_hdpi/extras.xml",
        "language": theme / "common/languages/en.xml"
    }


# ============================================================
# FILE UTILITIES
# ============================================================

def read_file(path):
    if not path.is_file():
        raise FileNotFoundError(
            f"Required file not found: {path}"
        )

    return path.read_text(encoding="utf-8")


def backup_file(path):
    backup = path.with_suffix(path.suffix + ".bak")

    if not backup.exists():
        backup.write_bytes(path.read_bytes())
        print(f"[BACKUP] {backup}")
    else:
        print(f"[BACKUP] Existing backup preserved: {backup}")


def write_file(path, content, dry_run=False, no_backup=False):
    if dry_run:
        print(f"[DRY-RUN] Would update: {path}")
        return

    if not no_backup and path.exists():
        backup_file(path)

    temp = path.with_suffix(path.suffix + ".tmp")

    try:
        temp.write_text(content, encoding="utf-8")
        temp.replace(path)
    finally:
        if temp.exists():
            temp.unlink()

    print(f"[WRITE] {path}")


# ============================================================
# ABOUT UI LAYOUT
# ============================================================

def build_credits_layout():
    return (
        f"{START_MARKER}\n"
        f"\t\t\t<text>\n"
        f"\t\t\t\t<font resource=\"font_sub_header\" color=\"%sub_header_color%\"/>\n"
        f"\t\t\t\t<placement x=\"180\" y=\"%row13a_y%\"/>\n"
        f"\t\t\t\t<text>{{@device_maintainer1={MAINTAINER}}}</text>\n"
        f"\t\t\t</text>\n"
        f"\t\t\t<text>\n"
        f"\t\t\t\t<font resource=\"font_sub_header\" color=\"%sub_header_color%\"/>\n"
        f"\t\t\t\t<placement x=\"180\" y=\"%row14a_y%\"/>\n"
        f"\t\t\t\t<text>{{@original_device_tree={ORIGINAL_TREE}}}</text>\n"
        f"\t\t\t</text>\n"
        f"\t\t\t{END_MARKER}"
    )


def shift_core_contributors(data):
    """
    Make room for the extra Original Device Tree credit row.

    PBRP places the Core Contributors header at row15_y (1152) and the
    first contributor at row16a_y (1248). Our credits occupy row13a and
    row14a (1056 and 1120), so the contributors block must move down one
    row (64 px) to keep the spacing consistent and avoid overlap.
    """
    header_pattern = re.compile(
        r'(<text>\s*'
        r'<font resource="font_pb_tools" color="%sub_header_color%"/>\s*'
        r'<placement x="350" y=")(%row15_y%|%row16_y%)("/>\s*'
        r'<text>\{@core_contributors=Core Contributors\}</text>\s*'
        r'</text>)',
        re.MULTILINE
    )

    match = header_pattern.search(data)

    if not match:
        print(
            "[WARN] Core Contributors block not found; "
            "could not adjust spacing."
        )
        return data

    if match.group(2) != "%row15_y%":
        return data

    header_pos = match.start(2)
    data = (
        data[:header_pos]
        + "%row16_y%"
        + data[match.end(2):]
    )

    # Re-locate the About page contributors area after the header shift.
    header_end = header_pattern.search(data).end()
    page_end = data.find("</page>", header_end)

    if page_end == -1:
        return data

    section = data[header_end:page_end]

    # First core contributor uses a row variable.
    section = section.replace(
        'y="%row16a_y%"',
        'y="%row17a_y%"'
    )

    # Remaining contributors use hard-coded y positions (1298..1598).
    section = re.sub(
        r'(<placement[^>]*\by=")(\d+)(")',
        lambda m: f"{m.group(1)}{int(m.group(2)) + 64}{m.group(3)}",
        section
    )

    data = data[:header_end] + section + data[page_end:]

    print("[OK] Shifted Core Contributors block to prevent overlap.")
    return data


def patch_extras(path, dry_run=False, no_backup=False):
    print("\n[1/2] Patching About UI layout...")

    data = read_file(path)

    has_start = START_MARKER in data
    has_end = END_MARKER in data

    if has_start != has_end:
        raise RuntimeError(
            "Incomplete UI patch markers detected in extras.xml"
        )

    replacement = build_credits_layout()

    if has_start and has_end:
        pattern = re.compile(
            re.escape(START_MARKER)
            + r".*?"
            + re.escape(END_MARKER),
            re.DOTALL
        )

        updated, count = pattern.subn(
            lambda _: replacement,
            data,
            count=1
        )

        if count != 1:
            raise RuntimeError(
                "Could not update existing credits block."
            )

        if updated == data:
            print("[SKIP] About UI is already up to date.")
            return

        updated = shift_core_contributors(updated)

        write_file(
            path,
            updated,
            dry_run,
            no_backup
        )

        print("[OK] Updated existing credits layout.")
        return

    # Original PBRP maintainer layout.
    original_pattern = re.compile(
        r'<text>\s*'
        r'<font resource="font_sub_header" '
        r'color="%sub_header_color%"\s*/>\s*'
        r'(?:<condition var1="pb_info" '
        r'var2="OFFICIAL"\s*/>\s*)?'
        r'<placement x="180" y="%row13a_y%"\s*/>\s*'
        r'<text>\{@device_maintainer1=Device Maintainer\}</text>\s*'
        r'</text>',
        re.MULTILINE
    )

    updated, count = original_pattern.subn(
        lambda _: replacement,
        data,
        count=1
    )

    if count != 1:
        raise RuntimeError(
            "Original maintainer layout not found. "
            "The PBRP theme structure may have changed."
        )

    updated = shift_core_contributors(updated)

    write_file(
        path,
        updated,
        dry_run,
        no_backup
    )

    print("[OK] About UI credits inserted.")


# ============================================================
# LANGUAGE STRINGS
# ============================================================

def replace_string(data, key, value):
    escaped = html.escape(value, quote=False)

    pattern = re.compile(
        rf'(<string\s+name="{re.escape(key)}"\s*>).*?(</string>)',
        re.DOTALL
    )

    replacement = lambda match: (
        match.group(1) + escaped + match.group(2)
    )

    updated, count = pattern.subn(
        replacement,
        data,
        count=1
    )

    if count:
        return updated, True

    return data, False


def insert_string(data, key, value):
    escaped = html.escape(value, quote=False)

    element = (
        f'    <string name="{key}">'
        f'{escaped}'
        f'</string>\n'
    )

    if "</resources>" not in data:
        raise RuntimeError(
            "Invalid en.xml: missing </resources>."
        )

    return data.replace(
        "</resources>",
        element + "</resources>",
        1
    )


def patch_language(path, dry_run=False, no_backup=False):
    print("\n[2/2] Patching language strings...")

    data = read_file(path)
    original = data

    strings = {
        "device_maintainer1": MAINTAINER,
        "original_device_tree": ORIGINAL_TREE
    }

    for key, value in strings.items():
        data, replaced = replace_string(
            data,
            key,
            value
        )

        if replaced:
            print(f"[OK] Updated string: {key}")
        else:
            data = insert_string(
                data,
                key,
                value
            )
            print(f"[ADD] Added string: {key}")

    if data == original:
        print("[SKIP] Language strings are already up to date.")
        return

    write_file(
        path,
        data,
        dry_run,
        no_backup
    )

    print("[OK] English language strings updated.")


# ============================================================
# MAIN
# ============================================================

def main():
    args = parse_args()
    paths = configure_paths(args.root)

    print("=" * 58)
    print("             PBRP UI PATCHER")
    print("=" * 58)
    print(f"Source : {paths['root']}")
    print(f"Theme  : {paths['theme']}")
    print(f"Device : Xiaomi Zircon")
    print(f"Author : NixzKyu")
    print("=" * 58)

    if not paths["root"].is_dir():
        raise RuntimeError(
            f"PBRP source directory not found: {paths['root']}"
        )

    if not paths["theme"].is_dir():
        raise RuntimeError(
            f"PBRP theme directory not found: {paths['theme']}"
        )

    patch_extras(
        paths["extras"],
        args.dry_run,
        args.no_backup
    )

    patch_language(
        paths["language"],
        args.dry_run,
        args.no_backup
    )

    print("\n" + "=" * 58)
    print("[SUCCESS] PBRP UI customization completed.")
    print("=" * 58)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[INTERRUPTED] Operation cancelled.")
        sys.exit(130)
    except Exception as exc:
        print(f"\n[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)
