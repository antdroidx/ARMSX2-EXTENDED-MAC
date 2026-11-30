"""Make pinned macOS dependency downloads resilient without weakening checksums."""
from pathlib import Path

path = Path(".github/workflows/scripts/macos/build-dependencies-universal.sh")
source = path.read_text()
start = source.index("if ! shasum -sa 256 --check SHASUMS 2> /dev/null; then")
download_start = source.index("\tcurl -L \\\n", start)
checksum_start = source.index("shasum -a 256 --check --strict SHASUMS", download_start)
download_end = source.rindex("\nfi", download_start, checksum_start)
download = source[download_start:download_end]
assert download.count("curl -L \\") == 1
download = download.replace(
    "curl -L \\",
    "curl --fail --location --retry 5 --retry-all-errors --retry-delay 2 \\",
    1,
)
replacement = f"""download_dependencies() {{
{download}
}}
for checksum_attempt in {{1..5}}; do
\tif shasum -sa 256 --check SHASUMS 2> /dev/null; then
\t\tbreak
\tfi
\tprintf 'Dependency checksum failed; retrying downloads (attempt %d/5)\\n' "$checksum_attempt"
\tif ! download_dependencies; then
\t\tprintf 'Dependency download attempt %d failed\\n' "$checksum_attempt"
\tfi
done

"""
source = source[:start] + replacement + source[checksum_start:]
path.write_text(source)
print("Pinned macOS dependency downloads now retry on checksum mismatch")
