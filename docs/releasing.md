# MIYAR release process

This document describes the controlled release path for MIYAR. The first planned package version is 0.2.0.

## Before creating a release

1. Confirm the version in \`pyproject.toml\` matches \`miyar.__version__\`.
2. Add the version's user-visible changes to \`CHANGELOG.md\`.
3. Confirm the default-branch GitHub Actions matrix is green for Python 3.9–3.14.
4. Confirm the build, Twine metadata check, wheel smoke test, source-distribution smoke test, and runnable example pass.
5. Review the final diff and ensure the release commit is on \`main\`.

## Configure PyPI Trusted Publishing

The repository does not store a PyPI API token. Publishing uses GitHub Actions OIDC and PyPI Trusted Publishing.

For a new PyPI project, configure a pending publisher in the PyPI account's **Publishing** settings:

- PyPI project name: \`miyar-arabic\`
- Owner: \`alsalehitech-ux\`
- Repository: \`miyar-arabic\`
- Workflow filename: \`publish.yml\`
- GitHub environment: \`pypi\`

A pending publisher does not reserve the project name until the first successful publication. Confirm that the name is available before relying on it.

In GitHub repository settings, configure the \`pypi\` environment and require manual approval from a trusted maintainer before a publishing job can proceed. This approval gate protects the OIDC publishing permission.

Official guidance:
- [Create a PyPI project with a Trusted Publisher](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/)
- [Add a Trusted Publisher to an existing project](https://docs.pypi.org/trusted-publishers/adding-a-publisher/)
- [Publish using a Trusted Publisher](https://docs.pypi.org/trusted-publishers/using-a-publisher/)

## Publish a release

1. Create a GitHub Release from the verified \`main\` commit.
2. Use the matching version tag, for example \`v0.2.0\`.
3. Publish the GitHub Release only after the PyPI pending publisher and GitHub \`pypi\` approval environment are configured.
4. The \`publish.yml\` workflow runs tests, builds the source distribution and wheel, checks both with Twine, and stores the exact distributions as a workflow artifact.
5. A separate, least-privileged publishing job downloads those exact artifacts and publishes them through PyPI Trusted Publishing.

Pre-releases are intentionally not published to PyPI by this workflow.

## After publication

- Verify the release page and both distribution files on PyPI.
- Install the package in a clean environment using \`python -m pip install miyar-arabic\`.
- Verify \`import miyar\` and \`miyar.__version__\`.
- Confirm the PyPI project links and README rendering are correct.
- Do not upload a second distribution for an already-published version; increment the package version for the next release.

## Current boundary

The workflow is prepared in the repository, but no PyPI package has been published by this project yet. The PyPI publisher configuration and the first GitHub Release must be completed by an account maintainer. No API token or account credentials are required in GitHub Actions.
