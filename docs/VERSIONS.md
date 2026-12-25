# Version Information

**Mode:** Reference (status page). This page used to try to track which
Home Assistant version bundled which `total-connect-client` version, to help
debug user issues. It stopped being maintained after the `2022.1` /
`2022.2.0` entry. Rather than guess at the missing HA pairings (they
require checking Home Assistant's own dependency manifests release by
release, which nobody has done reliably), this page tells you
where to look up the pairing yourself.

## How to find which total-connect-client version your Home Assistant uses

Home Assistant pins this package's version in the `totalconnect` integration's
`manifest.json` (`requirements` field), in the
[home-assistant/core](https://github.com/home-assistant/core) repo. To check:

```bash
# from a home-assistant/core checkout, or via the GitHub UI:
grep -A2 '"domain": "totalconnect"' -r homeassistant/components/totalconnect/manifest.json
```

or browse
<https://github.com/home-assistant/core/blob/dev/homeassistant/components/totalconnect/manifest.json>
directly (use the `dev` branch for the upcoming release, or a version tag
like `2026.8.0` for a specific released version).

## This package's release history

See [GitHub Releases](https://github.com/craigjmidwinter/total-connect-client/releases)
for release dates and [`../CHANGELOG.md`](../CHANGELOG.md) for what changed.

## Last known Home Assistant pairing (unverified beyond this point)

This table was accurate when it was last hand-maintained in 2022. It is
**not** independently re-verified — treat it as historical record, not
current guidance:

| total-connect-client | Home Assistant | Notes |
|---|---|---|
| 2022.1 | 2022.2.0 | |
| 2021.11.4 | 2021.12.0 | |
| 2021.8.3 | 2021.11.0 | |
| 0.57 | 2021.3 | |
| 0.55 | 0.111.0 | |
| 0.54.1 | 0.108.2 | |

If you need a current pairing, use the manifest lookup above instead of this
table.
