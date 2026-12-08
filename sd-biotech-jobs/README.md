# San Diego life science jobs aggregator

A one-page site listing open life science roles in San Diego County with pay,
companies that filed new funding, and a company directory.

    python3 pipeline/fetch.py   # pull live data into data/
    python3 pipeline/build.py   # write site/index.html from site/template.html

- `pipeline/sources.json`: the employers' job-board tokens, the cities searched
  for funding filings, and the trial sponsors. Add a company here.
- Jobs come from public Greenhouse, Lever and Ashby feeds. Funding comes from
  SEC Form D filings. Trial counts come from ClinicalTrials.gov.
- Funding amounts: run `SEC_CONTACT=you@example.com python3 pipeline/fetch.py`.
  The SEC's document server refuses requests that do not name a contact.
- The sign-up form is in preview mode until `FORM_ENDPOINT` is set in
  `site/template.html`.
