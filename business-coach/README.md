# Business coach skills

Skills for the OpenClaw `business-coach` agent, written for a pond and aquarium business.
Each skill is a folder with a `SKILL.md` (YAML front-matter with `name` and `description`, then the instructions).
To use them, copy the folders in `skills/` into the agent's skills directory.

| Skill | What it does |
| --- | --- |
| `weekly-review` | Weekly review: sales by line, fish losses, season and weather, three priorities |
| `goal-setting` | Turns a vague goal into a quarterly target planned around the pond season |
| `pricing-review` | Prices each line: livestock with losses, dry goods vs online, install day rates, maintenance plans |
| `offer-builder` | Good/better/best tiers, scope and guarantees for builds, cleanouts, maintenance and aquarium setups |
| `cash-flow-check` | Runway, money owed, VAT, and the spring stock build |
| `sales-pipeline-coach` | Lead stages, stale quotes, follow-up sequence, add-ons, conversion rates |
| `decision-framework` | Options, risk, seasonal timing, a recommendation and a condition for stopping |
| `accountability-checkin` | Daily or weekly check against commitments |

These files are not part of the website build (`build.py` only reads `src/`).
