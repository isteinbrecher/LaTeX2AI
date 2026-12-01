# MIT License
#
# Copyright (c) 2020-2026 Ivo Steinbrecher
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
"""Create the header containing constants for c++ and JS."""

from pathlib import Path

from utils import get_git_sha, get_repository_dir


def write_if_changed(file_path: Path, content: str) -> None:
    """Write content to file_path, but only if the content differs.

    This keeps the file timestamp unchanged, so the build system does
    not recompile everything on each build.
    """
    if file_path.is_dir():
        raise ValueError(f"The path {file_path} is a directory, this is not supported.")
    if file_path.is_file():
        with open(file_path) as existing_file:
            if existing_file.read() == content:
                return
    with open(file_path, "w") as new_file:
        new_file.write(content)


def get_license_text() -> str:
    """Return the license text as a string."""

    license_path = get_repository_dir() / "LICENSE"
    with open(license_path) as license_file:
        return license_file.read().strip()


def license_to_source(license_text: str, source_type: str) -> str:
    """Convert the license text to a text that can be written to source
    code."""

    start_line = "-" * 77
    if source_type == "c" or source_type == "js":
        comment = "//"
    else:
        raise ValueError("Wrong extension!")

    source = []
    source.append(comment + " " + start_line)
    for line in license_text.split("\n"):
        if len(line) > 0:
            source.append(comment + " " + line)
        else:
            source.append(comment + line)
    source.append(comment + " " + start_line)
    return "\n".join(source)


def create_cpp_version_headers(dir_path: Path, license_c: str):
    """Create the header containing the version definitions."""

    version_lines = [
        "\n",
        "// Automatic generated header with version information.",
        "#ifndef VERSION_H_",
        "#define VERSION_H_",
        '#define L2A_VERSION_GIT_SHA_HEAD_ "{}"'.format(get_git_sha()),
        "#endif",
        "",
    ]

    # The script is called form the base repository directory.
    write_if_changed(dir_path / "version.h", license_c + "\n".join(version_lines))


def create_cpp_tex_headers(dir_path: Path, license_c: str) -> None:
    """Create the header containing the TeX definitions."""

    def load_tex_code(file_name: str) -> str:
        """Load the TeX code from the templates."""
        tex_path = get_repository_dir() / "tex" / file_name
        with open(tex_path) as tex_file:
            return (tex_file.read().strip()).replace("\\", "\\\\").replace('"', '\\"')

    # Get the LaTeX codes.
    header_code = load_tex_code("LaTeX2AI_header.tex")
    item_code = load_tex_code("LaTeX2AI_item.tex")

    tex_lines = [
        "\n",
        "// Automatic generated header with TeX code.",
        "#ifndef TEX_H_",
        "#define TEX_H_",
        "",
        "#define L2A_LATEX_HEADER_ \\",
        '  "' + '\\n"\\\n  "'.join(header_code.split("\n")) + '"',
        "",
        "#define L2A_LATEX_ITEM_ \\",
        '  "' + '\\n"\\\n  "'.join(item_code.split("\n")) + '"',
        "#endif",
        "",
    ]

    write_if_changed(dir_path / "tex.h", license_c + "\n".join(tex_lines))


def create_cpp_headers() -> None:
    """Create the C++ headers."""

    # Get the license text.
    license_text = get_license_text()
    license_c = license_to_source(license_text, "c")

    # Create the directory for the automatic generated headers.
    dir_path = get_repository_dir() / "src" / "auto_generated"
    dir_path.mkdir(parents=True, exist_ok=True)

    create_cpp_version_headers(dir_path, license_c)
    create_cpp_tex_headers(dir_path, license_c)


def create_js_headers() -> None:
    """Create the headers for the java script files."""

    # Create the header.
    license_text = get_license_text()
    license_c = license_to_source(license_text, "js")
    version_lines = [
        "",
        "",
        "// Automatic generated header with version information.",
        "// This header will be overwritten at each build!",
        "function get_git_sha() {",
        f'    return "{get_git_sha()}"',
        "}",
        "",
    ]

    # If it does not exist, create the directory for the header.
    dir_path = get_repository_dir() / "ui" / "js"
    dir_path.mkdir(parents=True, exist_ok=True)

    # The script is called form the base repository directory.
    write_if_changed(
        dir_path / "auto_generated.js", license_c + "\n".join(version_lines)
    )


if __name__ == "__main__":
    """Execution part of script."""

    create_cpp_headers()
    create_js_headers()
