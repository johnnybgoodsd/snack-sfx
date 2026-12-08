# San Diego life science jobs aggregator

A one-page site listing open life science roles in San Diego County with pay,
companies that filed new funding, and a company directory.

    python3 pipeline/fetch.py   # pull live data into data/
    python3 pipeline/build.py   # write site/index.html from site/template.html

- `pipeline/sources.json`: the employers' job-board tokens, the cities searched
  for funding filings, and the trial sponsors. Add a company here.
- Jobs come from public Workday, Greenhouse, Lever and Ashby feeds. Funding
  comes from SEC Form D filings. Trial counts come from ClinicalTrials.gov.
- Run the pull once a day. `data/seen.json` records the day each posting was
  first and last seen, which is what marks a role "New today" and counts the
  roles that closed. `data/history.json` keeps one line of totals per day.
  Both must be kept between runs.
- If an employer's site cannot be read, its roles are kept from the last pull.
  If the total falls by more than a fifth, the pull stops and saves nothing;
  pass `--force` if the drop is real.
- Funding amounts: run `SEC_CONTACT=you@example.com python3 pipeline/fetch.py`.
  The SEC's document server refuses requests that do not name a contact.
- The sign-up form is in preview mode until `FORM_ENDPOINT` is set in
  `site/template.html`.
