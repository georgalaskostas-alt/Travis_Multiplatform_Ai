# TRAVIS publisher feed observations (research preview)

`Tools/travis_news_feeds.py` is an explicit one-shot development CLI.
It does not register with the running TRAVIS app, reuse the existing web
research LLM, infer market sentiment, or schedule polling.

Official publisher RSS directories:
- Fed: https://www.federalreserve.gov/feeds/feeds.htm
- ECB: https://www.ecb.europa.eu/home/html/rss.en.html
- SEC: https://www.sec.gov/about/rss-feeds

```sh
cd Tools
python3 -B -m unittest -v test_travis_aegis_export test_travis_news_feeds
python3 -B travis_news_feeds.py --source fed-monetary --live
# Or explicitly supply a synthetic XML file:
python3 -B travis_news_feeds.py --source fed-monetary --fixture /path/to/fixture.xml
```

The fixed feed endpoints are not interchangeable with user-supplied URLs.
No redirects/retries or circumvention of access blocks. Exact publisher host
links and publication fields with explicit timezone are required; Atom updated
and generic RDF date are not accepted as publication. At most 25 candidates
from a bounded 30-day observation window; counts explicitly expose missing,
invalid and duplicate items. Actual feed format and accessibility are still to
be tested on Mac mini. No article-body or summary fetching; title metadata
only. Candidate event uses AEGIS v7.6 schema and direction unknown/confidence 0
for BTC, ETH, SOL and XRP monitor scope. No inferred relevance or trade signals.
Publisher time and content are not independently verified. An explicit
AEGIS canary over the existing authenticated handoff uses only disposable
credentials and journal; no permanent installation.
