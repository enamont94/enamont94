# Maintenance

## Change the content

| To change | Edit |
| --- | --- |
| Introduction, About, expertise, current work, contact | [README.md](../README.md), outside the markers |
| Projects | [data/projects.json](../data/projects.json) |
| Accounts excluded from external contributions, star threshold | [data/profile.json](../data/profile.json) |
| Banner | `scripts/build-banner.py`, which explains its own requirements |

Never edit the text between `<!-- NAME:START -->` and `<!-- NAME:END -->`: it is rewritten. After editing `data/`, run:

```sh
python3 scripts/update-profile.py --offline
```

## Check before pushing

Python 3.10 or later, nothing to install.

```sh
python3 -m unittest discover -s tests
python3 scripts/update-profile.py --check
python3 scripts/validate-readme.py
python3 scripts/validate-links.py
```

"Not verifiable" means the site refuses automated visits, as LinkedIn does. Open that link by hand.

## What runs by itself

- **Update profile**, every Monday and on demand from the Actions tab. It reads the license, stars and latest release of the listed repositories, and pull requests merged in other people's projects. It commits only if the text changes.
- **Validate profile**, on every pull request and push to `main`. It can only read.

If a request, a test or a link fails, the update stops before the commit and the profile stays as it was.

Stars appear from 10. The open source section appears with the first pull request merged in someone else's repository. A private repository stops the update and is never published.

## Good to know

- GitHub pauses scheduled workflows after 60 days without activity in the repository. Turn it back on from the Actions tab.
- If `main` becomes a protected branch, the weekly commit is refused unless GitHub Actions is allowed to bypass the rule.
- The action is pinned to a commit. Update the hash and the version comment together.
- The text of the banner is drawn with [Inter](https://github.com/rsms/inter), under the SIL Open Font License.
