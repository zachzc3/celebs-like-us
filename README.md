# Celebrities Are Just Like Us

Put in your birthday, hometown, faith, school and more, and see which famous (and infamous) people share it.
Live page: https://zachzc3.github.io/celebs-like-us/

- **Your birthday:** the day of the week you were born, star sign, Chinese zodiac, birthstone and generation, plus
  everyone born on your exact date, your birthday twins (same month and day), people born the same year, and famous
  people born on the same weekday. Also shows who was born today.
- **Just like me:** fill in any of birthday, gender, birth state, state you grew up in, hometown, religion, Jewish
  heritage, orientation, school, degree, major, politics, times married/divorced, age at first marriage, kids, height
  and favorite team. Get one headline celebrity twin (what you share, where you differ, what isn't on record), more close matches, and a row for each trait. Shared answers count by rarity among people with that fact listed; missing facts never count against anyone; people known for serious crimes can't be the headline twin.
- **At your age:** pick an age (yours, from your birthday) and see what famous people did at exactly that age: major awards won, offices taken, first TIME100, companies founded, famous works released, marriages, divorces, children born, deaths, plus "late bloomers" whose first big milestone came later. Dates come from Wikidata via `scripts/events.py` and `scripts/build_events.py` into `events.json` (loaded only on that tab).
- **Compare:** any two people side by side (birth, age, birthplace, height, scores, views, awards, offices, schools, marriages, kids), what they have in common, the age gap, and the shortest chain of links between their Wikipedia articles. Shareable links like `#compare?a=Q76&b=Q26876`.
- **Families:** how famous people are related. Pick anyone to see a family tree of their famous relatives (spouses, partners, parents, children, siblings, cousins and in-laws), find the shortest chain of marriages, relationships and family between any two people (`#family?a=Q2831&b=Q882`), and browse the big web of 458 people all linked by romance and family, famous families, couples, parents and children, and siblings. Person cards list their famous family. Links come from Wikidata (spouse, partner, child, father, mother, sibling, relative + kinship) via `scripts/family.py` and `scripts/build_family.py` into `family.json`.
- **Explore:** filter all ~12,800 people by kind of famous (actors, athletes, musicians, politicians, writers,
  business, science, infamous and more), state, city, school, religion, gender, orientation, star sign, weekday,
  award (EGOT, Oscar, Nobel, Hall of Fame...), politics, living or dead and nationality, with breakdown charts.
- **Map:** one dot per person, colored by kind of famous (tap a color to hide it), at where they were born and/or grew up, with a religion filter and a birth-year range (e.g. born since 1900).
- **Religion:** how many famous people of each faith, the denominations listed, who's in each, faith by kind of famous, and faith share by decade born. Also takes a birth-year range.
- **Schools:** colleges (all, undergrad only, grad school and up, or acting/arts training) or high schools ranked by famous alumni (optionally rolling law, business and grad schools into their university), each school's alumni, what they're famous for, degrees, majors and birthplaces, the top schools for each kind of famous, and an Ivy League breakdown.
- **Lists:** pick a list (TIME100 2026 or past years, top 100 by fame or impact, presidents, Supreme Court justices,
  senators, governors, world leaders, billionaires, CEOs, founders, each award, the infamous) and see a world map of
  where they were born, their religions, countries, states, colleges, generations and politics, ranked by fame or impact.
  The same list picker filters the Map, Religion, Schools and Explore pages.
- **Fame score (0-100):** the average of two percentiles: legacy (how many Wikipedia languages cover them) and buzz
  (English Wikipedia page views: the median day of the last 60 days, times 60, so one-day spikes don't dominate).
- **Historical impact (0-100):** built on Wikipedia's link graph (PageRank across every language, from the danker
  project): who the world's articles about wars, countries, ideas and discoveries point to. Multiplied by a longevity
  factor and capped so Wikipedia quirks (Linnaeus on every species page, Wikipedia's own founders) don't win.
  Top: Jesus, Aristotle, Napoleon, Plato, Darwin, Newton, Hitler, Shakespeare, Einstein, Stalin, Marx.
  Measures influence for better or worse, not praise.
- **Pre-1800 giants:** anyone born before 1800 with articles in 110+ languages (50+ for Americans) is included, with
  year-only and BC birth dates handled.
- **Honors & offices:** points for offices (president 25, head of state 15, justice 12...), honors (Nobel 12, Oscar 6...),
  TIME100 years, running or founding major companies and net worth. Each card shows the breakdown. Infamous people get none.
- **College levels:** each college is marked undergrad or grad school (from degrees, dates, ages and school names),
  and people who left without a degree (dropped out or transferred) are shown in a second color on the Schools page.
- **Birth-year range** (from / to, plus quick picks like "Since 1900") also works on Explore.
- **By state** and **Records** (most marriages, divorces, kids, youngest/oldest first marriage, tallest, shortest,
  longest marriages, EGOT winners).

- **Wikipedia map:** every person placed on [Wikipedia, Mapped](https://zachzc3.github.io/wikipedia-map/), a map of the 200,000 most important Wikipedia articles laid out by their links (DrL layout, Leiden communities, from the December 2026 English Wikipedia dump). The page loads that site's `map.js` and data and draws our people on top. `wlinks.bin` (uint16 index pairs into `wlinks_ids.json`) holds the ~850,000 links between our people, used for "who they link to" and the Wikipedia race. Wikipedia's link tables include navigation boxes, so links are ranked by mutual linking, fame and specificity.

## Data

From [Wikidata](https://www.wikidata.org/) (CC0) through the QLever SPARQL endpoint, pulled December 2026.
"Famous" = an article in 30+ Wikipedia languages for Americans, 20+ for American athletes, 10+ for people with a
criminal conviction, 110+ for anyone. `scripts/curated.py` adds hand-checked "grew up" towns, team fandom and public
political endorsements.

Rebuild: `cd scripts && python fetch.py && python fetch2.py && python extra.py && python mul.py && python schooltypes.py && python build.py`,
then `supp.py`, `supp2.py`, `supp3.py` and `supp2y.py` (TIME100 people and impact data; `time2026.py` holds the 2026 list read from time.com),
`enwiki.py`, `infobox.py` (education lines from Wikipedia infoboxes) and `pv3.py` (daily page views), `pr.py <danker rank.bz2>` (PageRank from https://danker.s3.amazonaws.com/index.html), then `build.py` again,
and copy `data.json` to the repo root.
