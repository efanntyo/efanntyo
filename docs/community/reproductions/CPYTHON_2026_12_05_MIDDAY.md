# CPython controls — 5 December 2026 midday

Read both full issue bodies/discussions, PR patches and all returned issue/inline/review comments before posting. Original PR dates are 5 December 05:32:21 UTC (#163191) and 4 December 21:38:56 UTC (#163175), within the one-month limit. No prior efanntyo contribution existed in either thread. New ZIP/file-processing regression work ranked first; recent async-backend author coordination/core review requests ranked second. Activity is verified; no Trending/star-growth claim is made.

## Partial ZIP read and CRC control

[Published comment](https://github.com/python/cpython/pull/163191#issuecomment-7433159561) at 13:10:41 WIB. [Original probe](cpython-163191-partial-crc.py), Python 3.12.16/Linux, uses only a 64 KiB synthetic deflate member and declared size 5,000. A 100-byte read followed by read-to-end returns 100+4,900 bytes and EOF with the prefix CRC. Wrong CRC still raises BadZipFile. Installed decompressor chunks are [4096,61440]; the exact pinned `_read1` method gives [4096,4096] in both CRC variants. This adds a remaining-size/CRC control after a partial read; the author's existing test concerns initial read(-1) with a corrected CRC.

Pin: 0b5168a78dec285de09ac4a25e9601652e186c42, Lib/zipfile/__init__.py SHA256 3182c2ba5aa657f698a0c3c458a4bece94116775e125d5d02616bc91ff7de9e4. The original script hash-checks remotely fetched source, extracts one unchanged function with AST and binds it only to the test stream. No source vendored, full PR build, other codec result or memory benchmark claimed.

## Non-closing TLS resume control

[Published comment](https://github.com/python/cpython/pull/163175#issuecomment-7433165044) at 13:11:07 WIB. [Original mocked-BIO probe](cpython-163175-resume.py), Python 3.12.16/Linux, supplies buffered-before-FIN bytes and SSLWantReadError. The installed control and three exact PR methods both deliver the chunk once, EOF once, reach SHUTDOWN and schedule transport.close once after resume_reading. The initial application is_closing differs false/true as intended. Suggested a sibling regression to the PR's new close/abort tests, without a close/abort from data_received.

Pin: e97a593bd2a009abe003781edf364a22889c3b0e, Lib/asyncio/sslproto.py SHA256 fd29fb73c1b3ce5df529791c32f3cc31165766217e34da82338748bee4fd7ca4. Only _is_transport_closing, _start_shutdown and _do_flush are substituted into installed SSLProtocol; this is not a real network TLS handshake, sendfile scenario, PR build or upstream suite pass. Browser showed 53 successful and one skipped check for this PR; that is upstream CI, not our local result.

Both comments disclose AI assistance, were posted using the verified efanntyo browser session, reloaded, and independently verified for exact author/ID/time through the API. Midday allocation 2/2; daily total 4/5 with one remaining. Morning threads contain no new substantive human reply; rank_bm25 PR67 remains open/unmerged with no feedback. No redundant reply or competing patch PR created.
