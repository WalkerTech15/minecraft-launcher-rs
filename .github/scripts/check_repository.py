"""Check the repository's Rust manifest and lockfile structure."""

from pathlib import Path
import sys
import tomllib


def check_repository(root: Path) -> list[str]:
    errors = []
    documents = {}
    for filename in ("Cargo.toml", "Cargo.lock"):
        path = root / filename
        if not path.is_file():
            errors.append(f"{filename} is missing")
            continue
        try:
            with path.open("rb") as file:
                documents[filename] = tomllib.load(file)
        except (OSError, tomllib.TOMLDecodeError) as error:
            errors.append(f"{filename}: {error}")

    if errors:
        return errors

    package = documents["Cargo.toml"].get("package", {})
    name, version = package.get("name"), package.get("version")
    if not isinstance(name, str) or not isinstance(version, str):
        return ["Cargo.toml must define a package name and version"]

    packages = documents["Cargo.lock"].get("package", [])
    if not any(
        item.get("name") == name
        and item.get("version") == version
        and "source" not in item
        for item in packages
    ):
        errors.append("Cargo.lock does not contain the root package version")
    return errors


if __name__ == "__main__":
    problems = check_repository(Path.cwd())
    for problem in problems:
        print(problem, file=sys.stderr)
    sys.exit(bool(problems))
