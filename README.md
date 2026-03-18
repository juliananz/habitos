# Julian — Execution Tracker

Daily + weekly habit/task tracker for job search, technical practice, and Astro Burger operations.

## Setup (local)

```bash
pip install -r requirements.txt
streamlit run app.py
```

Opens at http://localhost:8501

## Deploy to Streamlit Cloud (free, works on mobile)

1. Push this folder to a GitHub repo (public or private)
2. Go to https://share.streamlit.io
3. Connect your GitHub account
4. Select repo → `app.py` → Deploy
5. Your app gets a public URL you can bookmark on your phone

## Data

All data is stored in `data.json` in the same directory.
- Local: file lives alongside app.py
- Streamlit Cloud: data resets on redeploy — for persistence on cloud, swap the JSON file for a free Supabase or TinyDB instance (ask Claude to add this if needed)

## What it tracks

**Daily (auto-filtered by day of week)**
- Gym: Mon/Tue/Thu/Sat/Sun
- Kudo: Mon/Wed/Fri (7–8:30 PM)
- SQL 30 min: Mon–Fri
- Applications block, recruiter outreach, interview prep
- dbt/BigQuery sessions: Tue/Thu/Sat
- Power BI sessions: Wed/Fri/Sat
- Application count + recruiter touch count

**Weekly**
- Progress bars vs targets: 10 apps, 5 touches, 1 interview, 2 dbt, 2 PBI, 5 SQL, 5 gym
- 14-day SQL and gym streaks

**Journal**
- Morning: focus lock + resistance check
- Evening: signal capture + energy close
- Sunday: weekly review (what worked / drift / 3 targets)

**History**
- 30-day log: completion %, apps, SQL, gym
