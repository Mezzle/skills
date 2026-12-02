---
name: pr-screenshots
description: Host screenshots or recordings so they render in a PR description or comment. Use when a PR body or PR comment needs an image.
---

# PR Screenshots

GitHub has no API for the drag-and-drop attachments in its web editor, so
upload images as assets on a prerelease and embed them by URL.

## Where

Use the repo the branch is pushed to. When that is a shared upstream rather
than your fork, ask before creating a release there.

Use one prerelease per branch, tagged `evidence-<branch>` with each `/` in the
branch name replaced by `-`.

## Upload

Before uploading, look at every image for secrets and private details: tokens,
emails, customer data, internal URLs. Crop or redact them out first.

Name each file by what it shows and the short commit it was captured from,
such as `settings-375px-1d6ed9f.png`, so re-proving after a later push never
overwrites a screenshot an earlier comment embeds. When a capture of the same
view and commit is already in the release, embed its existing URL instead of
uploading it again.

Create the release with the first images:

```sh
gh release create evidence-<branch> --repo <owner>/<repo> --prerelease \
  --title "PR evidence: <branch>" --notes "Screenshots for <PR title>" \
  settings-375px-1d6ed9f.png settings-375px-02dacb8.png
```

Add later images to the same release:

```sh
gh release upload evidence-<branch> --repo <owner>/<repo> \
  settings-375px-5e0c2a1.png
```

Check each upload returned without error before embedding it.

## Embed

```html
<img width="520" alt="Before: Save button cut off at 375px" src="https://github.com/<owner>/<repo>/releases/download/evidence-<branch>/settings-375px-1d6ed9f.png" />
```

Write the `alt` text as the finding, so the evidence reads without the image.
Put before and after next to each other. A GIF renders inline; link any other
video format.

The same embed works in a PR description (`file-pr`) and in a comment
(`leaving-pr-comments`).
