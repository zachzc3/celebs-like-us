# Celebrities Are Just Like Us

Put in your birthday, hometown, faith, school and more, and see which famous (and infamous) people share it.
Live page: https://zachzc3.github.io/celebs-like-us/

- **Your birthday:** the day of the week you were born, star sign, Chinese zodiac, birthstone and generation, plus
  everyone born on your exact date, your birthday twins (same month and day), people born the same year, and famous
  people born on the same weekday. Also shows who was born today.
- **Just like me:** fill in any of birthday, gender, birth state, state you grew up in, hometown, religion, Jewish
  heritage, orientation, school, degree, major, politics, times married/divorced, age at first marriage, kids, height
  and favorite team. Get your closest celebrity matches and a row for each trait.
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
  (English Wikipedia page views over the last 60 days, once downloaded).
- **Historical impact (0-100):** how many Wikipedia languages cover someone, with a bonus the longer ago they were
  born, so lasting worldwide attention beats this year's headlines (Einstein, Hitler, Marx, Lenin, Lincoln top it).
  Scored on an absolute scale (Einstein 100, Hitler 98, Trump 78, Ben Stiller 17, typical person under 10). Modeled on MIT Pantheon's Historical Popularity Index. Measures influence for better or worse, not praise.
- **Honors & offices:** points for offices (president 25, head of state 15, justice 12...), honors (Nobel 12, Oscar 6...),
  TIME100 years, running or founding major companies and net worth. Each card shows the breakdown. Infamous people get none.
- **College levels:** each college is marked undergrad or grad school (from degrees, dates, ages and school names),
  and people who left without a degree (dropped out or transferred) are shown in a second color on the Schools page.
- **Birth-year range** (from / to, plus quick picks like "Since 1900") also works on Explore.
- **By state** and **Records** (most marriages, divorces, kids, youngest/oldest first marriage, tallest, shortest,
  longest marriages, EGOT winners).

## Data

From [Wikidata](https://www.wikidata.org/) (CC0) through the QLever SPARQL endpoint, pulled December 2026.
"Famous" = an article in 30+ Wikipedia languages for Americans, 20+ for American athletes, 10+ for people with a
criminal conviction, 110+ for anyone. `scripts/curated.py` adds hand-checked "grew up" towns, team fandom and public
political endorsements.

Rebuild: `cd scripts && python fetch.py && python fetch2.py && python extra.py && python mul.py && python schooltypes.py && python build.py`,
then `supp.py` and `supp2.py` (TIME100 people and impact data; `time2026.py` holds the 2026 list read from time.com),
`enwiki.py`, `infobox.py` (education lines from Wikipedia infoboxes) and `pv2.py` (page views), then `build.py` again,
and copy `data.json` to the repo root.
