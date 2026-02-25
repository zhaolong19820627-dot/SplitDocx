#!/usr/bin/env python3
"""
Word Document Splitter - Split DOCX by first-level headings, convert to MD, and zip
Usage: python3 split_word.py <input.docx> [--output-dir DIR] [--zip]
"""

import sys
import os
import re
import subprocess
import shutil
import json
from pathlib import Path


def split_and_convert_docx(docx_path, output_dir=None):
    """Split DOCX by first-level headings, keep both DOCX and MD, then zip"""

    if not os.path.exists(docx_path):
        print(f"Error: File not found: {docx_path}")
        return None, []

    # Get main title from filename
    main_title = os.path.splitext(os.path.basename(docx_path))[0]
    main_title = re.sub(r'[<>:"/\\|?*]', "_", main_title)

    if output_dir is None:
        output_dir = os.path.splitext(os.path.basename(docx_path))[0] + "_split"

    os.makedirs(output_dir, exist_ok=True)

    # Convert DOCX to Markdown using pandoc
    result = subprocess.run(
        ["pandoc", docx_path, "-t", "gfm", "--wrap=none"],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        print(f"Error converting DOCX: {result.stderr}")
        return None, []

    markdown_content = result.stdout

    # Split by first-level headings
    lines = markdown_content.split("\n")
    sections = []
    current_section = None
    current_content = []

    for line in lines:
        if re.match(r"^# [^#]", line):
            if current_section:
                sections.append((current_section, "\n".join(current_content)))
            current_section = line[2:].strip()
            current_content = []
        else:
            current_content.append(line)

    if current_section and current_content:
        sections.append((current_section, "\n".join(current_content)))

    if not sections:
        print("No sections found in document")
        return None, []

    # Create output files
    files_created = []

    for i, (title, content) in enumerate(sections):
        filename = sanitize_filename(title)
        if not filename:
            filename = f"section_{i + 1}"

        # Full name: 主标题-一级标题
        full_name = f"{main_title}-{filename}"

        # Write markdown (with full name as title)
        md_path = os.path.join(output_dir, f"{full_name}.md")
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(f"# {main_title} - {title}\n\n")
            f.write(content)
        files_created.append(md_path)

        # Convert to DOCX
        docx_path_out = os.path.join(output_dir, f"{full_name}.docx")
        subprocess.run(["pandoc", md_path, "-o", docx_path_out], capture_output=True)
        files_created.append(docx_path_out)

        print(f"Created: {full_name}.docx, {full_name}.md")

    # Create ZIP file
    zip_path = output_dir + ".zip"
    shutil.make_archive(
        output_dir, "zip", os.path.dirname(output_dir), os.path.basename(output_dir)
    )

    print(f"\nCreated ZIP: {zip_path}")
    print(f"Total files: {len(files_created)}")

    return zip_path, files_created


def sanitize_filename(name):
    """Sanitize filename"""
    name = re.sub(r'[<>:"/\\|?*]', "_", name)
    name = re.sub(r"\s+", "_", name)
    name = name[:50]
    return name


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 split_word.py <input.docx> [output_dir]")
        sys.exit(1)

    docx_path = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else None

    print(f"Processing: {docx_path}")
    zip_file, files = split_and_convert_docx(docx_path, output_dir)

    if zip_file:
        print(f"\nDone! ZIP: {zip_file}")
        print(f"Files: {len(files)}")
