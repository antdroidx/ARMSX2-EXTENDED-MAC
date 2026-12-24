"""Make pinned macOS dependency downloads resilient without weakening checksums."""
from pathlib import Path

path = Path(".github/workflows/scripts/macos/build-dependencies-universal.sh")
source = path.read_text()
architecture = 'CMAKE_ARCH_UNIVERSAL=-DCMAKE_OSX_ARCHITECTURES="x86_64;arm64"'
assert source.count(architecture) == 1
# Qt, shaderc and the other large dependencies only need the app's architecture.
# Keep the small upstream dual-build/merge blocks intact; their ARM64 slices
# remain usable with these native libraries.
source = source.replace(architecture, 'CMAKE_ARCH_UNIVERSAL=-DCMAKE_OSX_ARCHITECTURES="arm64"', 1)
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
print("Pinned macOS dependencies target ARM64; downloads retry on checksum mismatch")
