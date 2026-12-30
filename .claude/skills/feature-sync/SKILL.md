---
name: feature-sync
description: Bring the landing page up to date with what changed in the Postvak app since the last sync. Use when the user says "feature sync", "sync the site with the app", "what's new in postvak that the site misses", or asks whether the landing page is out of date.
---

# Feature sync

The README's "Feature sync" section records the postvak-app/postvak commit the landing page last matched. This skill finds what changed in the app since then and updates the two pages, `index.html` and `rule-examples.html` (and `style.css` if needed), to match.

## Steps

1. **Read the baseline.** Take the full SHA from the "Feature sync" section of `README.md`.
2. **List what changed in the app.**
   - `gh api repos/postvak-app/postvak/compare/<baseline>...main --jq '.commits[] | .sha[0:7] + " " + (.commit.message | split("\n")[0])'`. The compare API returns at most 250 commits; if `total_commits` is higher, page through it or work from the CHANGELOG alone.
   - Read the new entries in `CHANGELOG.md`: `gh api repos/postvak-app/postvak/contents/CHANGELOG.md --jq .content | base64 -d`.
   - For unclear changes, read the docs they touch (`docs/src/*.md`, especially `rules.md`, `mcp.md`, `cli.md`, `install.md`).
   - Note the head SHA of `main` now, so commits landing during the sync don't get skipped: `gh api repos/postvak-app/postvak/commits/main --jq .sha`.
3. **Keep only what a visitor would notice.** New or removed features, rule keys and actions, install methods, platforms, MCP scopes and tools, renamed CLI commands. Skip refactors, CI, dependency bumps and internal fixes.
4. **Check the page against them.** For each change, look for what `index.html` says about that area: the hero copy and example rule, the install tabs, the "why" cards, the rules in the sorting animation's script (`MAIL`; they use real rule keys, so check them against `docs/src/rules.schema.json`), the MCP section, the four-surfaces grid, and every `/docs/...#anchor` link.
   - `rule-examples.html` is all rules. Check each recipe's keys, actions and the behaviour its text and "Needs" line describe (lists, `authenticated` and `trusted_authserv_ids`, `after`, body downloads, tags) against `docs/src/rules.md`. Then check every code block against the schema at the head SHA:
     ```sh
     gh api "repos/postvak-app/postvak/contents/docs/src/rules.schema.json?ref=<head>" --jq .content | base64 -d > /tmp/rules.schema.json
     python3 .claude/skills/feature-sync/rule_examples_toml.py > /tmp/rule-examples.toml
     uvx --from check-jsonschema check-jsonschema --schemafile /tmp/rules.schema.json /tmp/rule-examples.toml
     ```
     A new rule key or action that combines with others is a candidate for a new recipe; propose it in the report.
5. **Check the screenshots.** `assets/gui_inbox_light.png`, `gui_inbox_dark.png`, `gui_rules_hits_and_proposal.png` and `gui_rules_hits_and_proposal_dark.png` are the app's snapshots rendered at 2x, so they stay sharp on Retina screens. The app's own files are 1x and it has no dark rules view, so compare the app with itself: for each of the first three names, the blob SHA from `gh api "repos/postvak-app/postvak/contents/tests/snapshots/<name>.png?ref=<ref>" --jq .sha` at the baseline and at the head. If one differs, render all four again in a scratch clone of the app at the head, never in the user's checkout:
   ```sh
   python3 <site>/.claude/skills/feature-sync/snapshots_2x.py
   TZ=UTC UPDATE_SNAPSHOTS=1 cargo test -p postvak-gui -- snapshots::inbox_light snapshots::inbox_dark snapshots::rules_hits
   ```
   Copy the four PNGs from `tests/snapshots/`, look at them, and re-encode the AVIF beside each. `style.css` crops them (`.shot`), so check the crops when a layout changes, and update the `alt` text if what an image shows changed:
   ```sh
   avifenc -q 62 -s 4 -y 444 -r full --cicp 1/13/1 gui_x.png gui_x.avif
   ```
   Decode one AVIF back to PNG and look at it: text must stay sharp. `social-preview.png` is drawn by hand; leave it unless the rule it shows stopped being valid.
6. **Report before editing.** List each change as: app change → what the page says now → proposed edit, or "no change needed". Include any screenshots that differ. Flag claims the app no longer supports. Let the user pick what to apply.
7. **Apply and verify.** Edit the page, then run `pnpx html-validate@10.17.0 index.html rule-examples.html` (the same check as CI) and look at the changed parts in the browser at desktop and phone width.
8. **Move the baseline.** Replace the SHA in the README's "Feature sync" section with the head SHA from step 2, even for changes the user chose to skip. They have been reviewed.

Commit only when the user asks, using a conventional commit such as `docs: sync landing page with postvak <short-sha>`.
