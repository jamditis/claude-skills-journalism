---
description: Publish a generated visual-explainer page and return a public URL
argument-hint: <file-path>
---
# Share a visual explainer page

Publish this HTML file with the Vercel CLI: $ARGUMENTS

1. The page becomes public to anyone with the link. Tell the user that, name the file, and get a clear yes before you publish. Do not publish unpublished, embargoed, or private material.
2. Run `scripts/share.sh <file>` from the installed visual-explainer skill directory. It uploads the page and the `vendor/` files that it loads, and nothing else.
3. Give the user the public URL and the expiry time that the CLI prints.
4. Give the user the claim URL separately. Whoever opens it can take ownership of the deployment, so it must not be shared with the page link.

The script needs the Vercel CLI (`npm install -g vercel`) and no account. It ignores any existing Vercel login, because a logged-in deployment does not expire. It uses `vercel deploy --temporary`, which does not work in CI. An unclaimed deployment expires. Options and limits: https://vercel.com/docs/deployments/deploy-without-logging-in
