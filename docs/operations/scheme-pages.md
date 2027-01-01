# Looking at SchemeSetu's official pages again

Seven official pages stand behind the scheme answers. Look at them every few months, and before each release. Decision: ADR-085.

The commands run in the project's container with the repository mounted, for example the API image. Without an option the tool lists the pages and their dates and goes nowhere.

## Compare
1. `python scripts/check_scheme_pages.py --fetch` asks each site once for its page, five seconds apart, over verified TLS. It asks only for the cited addresses, follows no link to another site, and leaves out
   a page that the site's `robots.txt` keeps from programs. **It contacts government sites, so the maintainer decides each time.**
2. Or save the pages from a browser under the names in `data/source_pages.json` and run `--from <folder> --on <day>`.
3. Read what it prints. `SAME`: nothing to do. `CHANGED`: the new lines are shown. "Look by hand": the site did not answer, or showed something else, such as a question for robots.
4. Run it again with `--write` to store the results. Then run the scorecard (`python -m app.evaluation.scorecard`, from `apps/api`) and commit both.
5. What you saw yourself in a browser: `--seen CHANGED <address>` or `--seen GONE <address>`.

From the next deployment the answers show the warning, and no release can be made until the page has been read again.

## After a change, or for a page without a fingerprint
1. **Read the page.** Check every statement about it in `packages/schemesetu/schemesetu/thresholds.py` (`supports`) and the plain words in `source_words.py`.
2. Correct the rules (`rules.py`) first if the official text now says something else, with a test.
3. Set `retrieved_on` of that page to the day you read it, everywhere the page is cited.
4. Store the new fingerprint on the same day: `--fetch --keep`, or `--from <folder> --on <day> --keep`. The tool refuses a page whose day of reading is another one.
5. Run the scorecard and the tests, then commit.

A page that is gone: look for the new address on the publisher's site. Replace the citation, or remove the rule that rested on it.

## State on 1 January 2027
Three PDFs have a fingerprint. The two press releases and the Jalna page need one reading (steps above) before they can be compared. `--fetch` was tested with invented pages only and has not been run against the real sites.
