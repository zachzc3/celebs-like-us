# Celebrities Are Just Like Us

Put in your birthday, hometown, faith, school and more, and see which famous (and infamous) people share it.
Live page: https://zachzc3.github.io/celebs-like-us/

- **Your birthday:** the day of the week you were born, star sign, Chinese zodiac, birthstone and generation, plus
  everyone born on your exact date, your birthday twins (same month and day), people born the same year, and famous
  people born on the same weekday. Also shows who was born today.
- **Just like me:** fill in any of birthday, gender, birth state, state you grew up in, hometown, religion, Jewish
  heritage, orientation, school, degree, major, politics, times married/divorced, age at first marriage, kids, height
  and favorite team. Get your closest celebrity matches and a row for each trait.
- **Explore:** filter all ~12,500 people by kind of famous (actors, athletes, musicians, politicians, writers,
  business, science, infamous and more), state, city, school, religion, gender, orientation, star sign, weekday,
  award (EGOT, Oscar, Nobel, Hall of Fame...), politics, living or dead and nationality, with breakdown charts.
- **Map:** one dot per person, colored by kind of famous (tap a color to hide it), at where they were born and/or grew up, with a religion filter and a birth-year range (e.g. born since 1900).
- **Religion:** how many famous people of each faith, the denominations listed, who's in each, faith by kind of famous, and faith share by decade born. Also takes a birth-year range.
- **Schools:** colleges (all, undergrad only, grad school and up, or acting/arts training) or high schools ranked by famous alumni (optionally rolling law, business and grad schools into their university), each school's alumni, what they're famous for, degrees, majors and birthplaces, the top schools for each kind of famous, and an Ivy League breakdown.
- **Birth-year range** (from / to, plus quick picks like "Since 1900") also works on Explore.
- **By state** and **Records** (most marriages, divorces, kids, youngest/oldest first marriage, tallest, shortest,
  longest marriages, EGOT winners).

## Data

From [Wikidata](https://www.wikidata.org/) (CC0) through the QLever SPARQL endpoint, pulled December 2026.
"Famous" = an article in 30+ Wikipedia languages for Americans, 20+ for American athletes, 10+ for people with a
criminal conviction, 110+ for anyone. `scripts/curated.py` adds hand-checked "grew up" towns, team fandom and public
political endorsements.

Rebuild: `cd scripts && python fetch.py && python fetch2.py && python extra.py && python mul.py && python schooltypes.py && python build.py`,
then copy `data.json` to the repo root.
