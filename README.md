# Bronzed AI — initial local MVP
Python 3.10+. Install with `pip install -r requirements.txt`. Set ADMIN_PASSWORD and SECRET_KEY environment variables (strong random values); optionally OPENAI_API_KEY and OPENAI_MODEL. Run `python app.py` and open http://127.0.0.1:8000. On Windows PowerShell use `$env:ADMIN_PASSWORD = 'your-strong-password'` etc. Do not commit credentials or the database. Local development only; not production hardened.

CSV headers: email,name,salon. Imports deduplicate and default to no consent. Campaign approval never sends messages. Optional AI sends the campaign brief to OpenAI, so do not include customer personal data in briefs.

## Upstream integration plan (not yet implemented)
- https://github.com/coreyhaines31/marketingskills — marketing prompt skills
- https://github.com/thatrebeccarae/claude-marketing — specialist marketing workflows
- https://github.com/affaan-m/ecc — development/testing workflows
Review source, licences and pin revisions before incorporating. No upstream code is bundled. Live delivery, agent orchestration, analytics and production deployment remain pending.

## Business leads (v0.2)
Import CSV with email,business,area,category,source. Only generic role-based email addresses are accepted; source must be a web URL. Categories are Fitness, Beauty, Tanning, Wellness, Salon, Recovery. Locality and category determine a simple heuristic score, not verified distance or purchase intent. Source and address ownership are not independently verified. Filter and export leads separately from customer records. No automated scraping, sending, consent inference or live email verification. Research sources manually or use authorised provider exports.

## V0.3
Six independently prompted AI specialist roles and Brave Search business role-address discovery (search snippets only, not social scraping). Set OPENAI_API_KEY and BRAVE_API_KEY in the environment. Render blueprint uses a paid persistent disk; review charges before deploying. `sh fetch-frameworks.sh` retrieves the three upstream projects for manual inspection; it does not execute or integrate their skills. Review licences and pin revisions before integration. Live delivery, scheduling, social publishing and upstream skill execution remain unimplemented. Do not use real customer data until production security review.
