import streamlit as st
from supabase import create_client, Client
from datetime import date, timedelta, datetime
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/Monterrey")

st.set_page_config(page_title="Julian — Execution Tracker", page_icon="✓", layout="centered")

APP_STATE_ID = "main"

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

TASK_DEFS = {
    "must": [
        {"id": "gym",  "name": "Gym session",           "tag": "health", "days": [0,1,2,3,4,5,6], "gym_days": [0,1,3,5,6]},
        {"id": "kudo", "name": "Kudo (7–8:30 PM)",      "tag": "health", "days": [0,2,4]},
        {"id": "sql",  "name": "SQL 30 min from memory", "tag": "tech",   "days": [0,1,2,3,4]},
    ],
    "career": [
        {"id": "apps_block",    "name": "Applications block (12–14h)",   "tag": "career", "days": [0,1,2,3,4,5]},
        {"id": "outreach",      "name": "Recruiter / LinkedIn outreach",  "tag": "career", "days": [0,2,4]},
        {"id": "interview_prep", "name": "Interview prep block",          "tag": "career", "days": [0,2,4]},
    ],
    "tech": [
        {"id": "dbt",     "name": "dbt / BigQuery session", "tag": "tech", "days": [1,3,5]},
        {"id": "powerbi", "name": "Power BI session",       "tag": "tech", "days": [2,4,5]},
    ],
}

COUNTS = [
    {"id": "c_apps",    "name": "Applications sent", "target": 3},
    {"id": "c_touches", "name": "Recruiter touches", "target": 1},
]

WEEKLY_TARGETS = [
    {"id": "w_apps",       "label": "Applications sent",      "target": 10},
    {"id": "w_touches",    "label": "Recruiter touches",      "target": 5},
    {"id": "w_interviews", "label": "Interviews / follow-ups", "target": 1},
    {"id": "w_dbt",        "label": "dbt / BigQuery sessions", "target": 2},
    {"id": "w_pbi",        "label": "Power BI sessions",       "target": 2},
    {"id": "w_sql",        "label": "SQL sessions done",       "target": 5},
    {"id": "w_gym",        "label": "Gym sessions",            "target": 5},
]


def get_supabase() -> Client:
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)


def require_app_password() -> None:
    expected_password = st.secrets.get("APP_PASSWORD")
    if not expected_password:
        return

    if st.session_state.get("authenticated"):
        return

    st.title("Julian — Execution Tracker")
    st.info("Enter password")
    entered = st.text_input("Password", type="password")
    if st.button("Unlock"):
        if entered == expected_password:
            st.session_state["authenticated"] = True
            st.rerun()
        else:
            st.error("Incorrect password")
    st.stop()


def load_data(supabase: Client) -> dict:
    response = (
        supabase.table("app_state")
        .select("data")
        .eq("id", APP_STATE_ID)
        .limit(1)
        .execute()
    )
    rows = response.data or []
    if rows:
        return rows[0].get("data") or {}
    return {}


def save_data(supabase: Client, data: dict) -> None:
    (
        supabase.table("app_state")
        .upsert({"id": APP_STATE_ID, "data": data}, on_conflict="id")
        .execute()
    )


def local_today() -> date:
    return datetime.now(TZ).date()


def today_key():
    return local_today().isoformat()


def week_key():
    d = local_today()
    monday = d - timedelta(days=d.weekday())
    return monday.isoformat()


def get_day_state(data, day_iso=None):
    k = day_iso or today_key()
    return data.get("days", {}).get(k, {})


def set_day_state(data, key, val, day_iso=None):
    k = day_iso or today_key()
    if "days" not in data:
        data["days"] = {}
    if k not in data["days"]:
        data["days"][k] = {}
    data["days"][k][key] = val


def get_week_state(data):
    return data.get("weeks", {}).get(week_key(), {})


def is_task_today(task):
    dow = local_today().weekday()
    if task["id"] == "gym":
        return dow in [0, 1, 3, 5, 6]
    return dow in task.get("days", list(range(7)))


def task_pill(tag):
    color_map = {
        "health": ("#EEEDFE", "#3C3489"),
        "career": ("#E6F1FB", "#0C447C"),
        "tech":   ("#EAF3DE", "#27500A"),
    }
    bg, fg = color_map.get(tag, ("#F1EFE8", "#444441"))
    return f'<span style="background:{bg};color:{fg};font-size:11px;font-weight:500;padding:2px 8px;border-radius:999px">{tag}</span>'


def progress_color(pct):
    if pct >= 100:
        return "#27500A"
    if pct >= 50:
        return "#854F0B"
    return "#A32D2D"


def render_progress_bar(pct):
    color = progress_color(pct)
    st.markdown(f"""
    <div style="height:6px;background:#E5E5E5;border-radius:3px;overflow:hidden;margin-top:4px">
      <div style="height:100%;width:{min(pct,100)}%;background:{color};border-radius:3px;transition:width 0.3s"></div>
    </div>""", unsafe_allow_html=True)


supabase = get_supabase()
require_app_password()
data = load_data(supabase)

today = local_today()
dow = today.weekday()
day_label = f"{DAYS[dow]}, {MONTHS[today.month-1]} {today.day}"

st.markdown("""
<style>
div[data-testid="stCheckbox"] label {font-size: 15px !important}
div.stButton button {border-radius: 8px; font-size: 13px;}
div[data-testid="stMetricValue"] {font-size: 24px !important; font-weight: 500 !important}
.block-container {padding-top: 1.5rem !important}
hr {margin: 0.5rem 0 !important; opacity: 0.15}
</style>
""", unsafe_allow_html=True)

st.markdown(f"### {day_label}")

tab_today, tab_week, tab_journal, tab_history = st.tabs(["Today", "This week", "Journal", "History"])

with tab_today:
    day_state = get_day_state(data)

    all_today = [t for group in TASK_DEFS.values() for t in group if is_task_today(t)]
    done_count = sum(1 for t in all_today if day_state.get(t["id"]))
    total_count = len(all_today)
    apps_today = day_state.get("c_apps", 0)
    pct_today = round(done_count / total_count * 100) if total_count else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Done", f"{done_count}")
    c2.metric("Total", f"{total_count}")
    c3.metric("Apps sent", f"{apps_today}")
    c4.metric("Complete", f"{pct_today}%")

    st.markdown("---")

    def render_task_section(title, task_group):
        tasks = [t for t in TASK_DEFS[task_group] if is_task_today(t)]
        if not tasks:
            return
        st.markdown(f"**{title}**")
        changed = False
        for t in tasks:
            current = bool(day_state.get(t["id"]))
            cols = st.columns([0.05, 0.75, 0.2])
            with cols[0]:
                checked = st.checkbox("", value=current, key=f"task_{t['id']}_{today_key()}", label_visibility="collapsed")
            with cols[1]:
                label_style = "text-decoration:line-through;color:#888" if checked else ""
                st.markdown(f'<span style="{label_style};font-size:14px">{t["name"]}</span>', unsafe_allow_html=True)
            with cols[2]:
                st.markdown(task_pill(t["tag"]), unsafe_allow_html=True)
            if checked != current:
                set_day_state(data, t["id"], checked)
                if t["id"] == "sql" and checked:
                    wk = data.setdefault("weeks", {}).setdefault(week_key(), {})
                    if not wk.get(f"sql_credited_{today_key()}"):
                        wk[f"sql_credited_{today_key()}"] = True
                        wk["w_sql"] = wk.get("w_sql", 0) + 1
                if t["id"] == "gym" and checked:
                    wk = data.setdefault("weeks", {}).setdefault(week_key(), {})
                    if not wk.get(f"gym_credited_{today_key()}"):
                        wk[f"gym_credited_{today_key()}"] = True
                        wk["w_gym"] = wk.get("w_gym", 0) + 1
                if t["id"] == "dbt" and checked:
                    wk = data.setdefault("weeks", {}).setdefault(week_key(), {})
                    if not wk.get(f"dbt_credited_{today_key()}"):
                        wk[f"dbt_credited_{today_key()}"] = True
                        wk["w_dbt"] = wk.get("w_dbt", 0) + 1
                if t["id"] == "powerbi" and checked:
                    wk = data.setdefault("weeks", {}).setdefault(week_key(), {})
                    if not wk.get(f"pbi_credited_{today_key()}"):
                        wk[f"pbi_credited_{today_key()}"] = True
                        wk["w_pbi"] = wk.get("w_pbi", 0) + 1
                changed = True
        if changed:
            save_data(supabase, data)
            st.rerun()

    render_task_section("Non-negotiables", "must")
    st.markdown("---")
    render_task_section("Career blocks", "career")
    st.markdown("---")
    render_task_section("Technical", "tech")
    st.markdown("---")

    st.markdown("**Counts**")
    count_changed = False
    for c in COUNTS:
        current_val = day_state.get(c["id"], 0)
        cols = st.columns([0.55, 0.45])
        with cols[0]:
            st.markdown(f'<span style="font-size:14px">{c["name"]}</span>', unsafe_allow_html=True)
        with cols[1]:
            new_val = st.number_input(
                f"target {c['target']}",
                min_value=0, max_value=50,
                value=int(current_val),
                key=f"count_{c['id']}",
                label_visibility="collapsed"
            )
        if new_val != current_val:
            set_day_state(data, c["id"], int(new_val))
            wk = data.setdefault("weeks", {}).setdefault(week_key(), {})
            if c["id"] == "c_apps":
                old_total = wk.get("w_apps_credited_today", 0)
                wk["w_apps"] = wk.get("w_apps", 0) - old_total + int(new_val)
                wk["w_apps_credited_today"] = int(new_val)
            if c["id"] == "c_touches":
                old_total = wk.get("w_touches_credited_today", 0)
                wk["w_touches"] = wk.get("w_touches", 0) - old_total + int(new_val)
                wk["w_touches_credited_today"] = int(new_val)
            count_changed = True
    if count_changed:
        save_data(supabase, data)
        st.rerun()

with tab_week:
    st.markdown("**Week at a glance**")
    week_start = today - timedelta(days=dow)
    cols = st.columns(7)
    for i, col in enumerate(cols):
        d = week_start + timedelta(days=i)
        dk = d.isoformat()
        ds = data.get("days", {}).get(dk, {})
        day_dow = d.weekday()
        all_tasks = []
        for group in TASK_DEFS.values():
            for t in group:
                if t["id"] == "gym":
                    if day_dow in [0, 1, 3, 5, 6]:
                        all_tasks.append(t)
                elif day_dow in t.get("days", []):
                    all_tasks.append(t)
        done = sum(1 for t in all_tasks if ds.get(t["id"]))
        total = len(all_tasks)
        pct = round(done / total * 100) if total else 0
        is_today = d == today
        border = "2px solid #185FA5" if is_today else "0.5px solid #ddd"
        color = progress_color(pct) if total else "#888"
        col.markdown(f"""
        <div style="border:{border};border-radius:8px;padding:8px 4px;text-align:center;background:{'#E6F1FB' if is_today else 'transparent'}">
          <div style="font-size:11px;color:#888;margin-bottom:3px">{DAYS[i]}</div>
          <div style="font-size:16px;font-weight:500;color:{color}">{pct}%</div>
          <div style="height:3px;background:#eee;border-radius:2px;margin-top:4px;overflow:hidden">
            <div style="height:100%;width:{pct}%;background:{color}"></div>
          </div>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("**Weekly targets**")
    ws = get_week_state(data)
    for wt in WEEKLY_TARGETS:
        val = ws.get(wt["id"], 0)
        pct = round(val / wt["target"] * 100) if wt["target"] else 0
        c1, c2 = st.columns([0.7, 0.3])
        with c1:
            st.markdown(f'<span style="font-size:13px">{wt["label"]}</span>', unsafe_allow_html=True)
            render_progress_bar(pct)
        with c2:
            color = progress_color(pct)
            st.markdown(f'<div style="text-align:right;font-size:14px;font-weight:500;color:{color};padding-top:2px">{val} / {wt["target"]}</div>', unsafe_allow_html=True)
        st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("**Interviews / follow-ups logged this week**")
    ws = data.setdefault("weeks", {}).setdefault(week_key(), {})
    interviews_val = ws.get("w_interviews", 0)
    new_interviews = st.number_input("Interviews this week", min_value=0, max_value=50, value=int(interviews_val), key="w_interviews_input")
    if new_interviews != interviews_val:
        ws["w_interviews"] = int(new_interviews)
        save_data(supabase, data)
        st.rerun()

    st.markdown("---")
    st.markdown("**Streaks (last 14 days)**")

    def streak_row(task_id, label):
        dots = []
        streak = 0
        for i in range(13, -1, -1):
            d = today - timedelta(days=i)
            dk = d.isoformat()
            ds = data.get("days", {}).get(dk, {})
            done = bool(ds.get(task_id))
            is_t = d == today
            if is_t:
                color = "#B5D4F4" if not done else "#639922"
                border = "1.5px solid #185FA5"
            else:
                color = "#639922" if done else "#E5E5E5"
                border = "none"
            dots.append(f'<div style="width:14px;height:14px;border-radius:3px;background:{color};border:{border};display:inline-block;margin:1px" title="{d.strftime("%a %d")}"></div>')
        for i in range(14):
            d = today - timedelta(days=i)
            dk = d.isoformat()
            ds = data.get("days", {}).get(dk, {})
            if ds.get(task_id):
                streak += 1
            elif i > 0:
                break
        st.markdown(f"""
        <div style="margin-bottom:8px">
          <span style="font-size:12px;color:#888;display:block;margin-bottom:4px">{label}</span>
          {''.join(dots)}
          <span style="font-size:11px;color:#888;margin-left:6px">{streak} day streak</span>
        </div>""", unsafe_allow_html=True)

    streak_row("sql", "SQL daily")
    streak_row("gym", "Gym")

with tab_journal:
    j_data = data.setdefault("journal", {}).setdefault(today_key(), {})

    st.markdown("**Morning — before applications**")
    q1 = st.text_area("One thing that makes today a success?", value=j_data.get("q1", ""), key="j1", height=80)
    q2 = st.text_area("What am I tempted to do instead of what I planned?", value=j_data.get("q2", ""), key="j2", height=80)

    st.markdown("---")
    st.markdown("**Evening — after Burger**")
    q3 = st.text_area("Did anything today change how I think about the job search?", value=j_data.get("q3", ""), key="j3", height=80)
    q4 = st.text_area("Did I protect my priorities today?", value=j_data.get("q4", ""), key="j4", height=80)

    if st.button("Save journal"):
        data["journal"][today_key()] = {"q1": q1, "q2": q2, "q3": q3, "q4": q4}
        save_data(supabase, data)
        st.success("Saved.")

    st.markdown("---")
    st.markdown("**Sunday weekly review**")
    wr = data.setdefault("weekly_review", {}).setdefault(week_key(), {})

    wr1 = st.text_area("What worked this week?", value=wr.get("wr1", ""), key="wr1", height=80)
    wr2 = st.text_area("Where did I drift?", value=wr.get("wr2", ""), key="wr2", height=80)
    wr3 = st.text_area(
        "3 targets for next week (one career, one technical, one operational)",
        value=wr.get("wr3", ""),
        key="wr3",
        height=100,
    )

    if st.button("Save weekly review"):
        data["weekly_review"][week_key()] = {"wr1": wr1, "wr2": wr2, "wr3": wr3}
        save_data(supabase, data)
        st.success("Saved.")

with tab_history:
    st.markdown("**Past 30 days**")
    rows = []
    for i in range(30):
        d = today - timedelta(days=i)
        dk = d.isoformat()
        ds = data.get("days", {}).get(dk, {})
        day_dow = d.weekday()
        all_tasks = []
        for group in TASK_DEFS.values():
            for t in group:
                if t["id"] == "gym":
                    if day_dow in [0, 1, 3, 5, 6]:
                        all_tasks.append(t)
                elif day_dow in t.get("days", []):
                    all_tasks.append(t)
        done = sum(1 for t in all_tasks if ds.get(t["id"]))
        total = len(all_tasks)
        pct = round(done / total * 100) if total else 0
        apps = ds.get("c_apps", 0)
        sql = "✓" if ds.get("sql") else "—"
        gym = "✓" if ds.get("gym") else "—"
        rows.append({
            "Date": f"{DAYS[day_dow]} {d.strftime('%b %d')}",
            "Complete": f"{pct}%",
            "Apps": apps,
            "SQL": sql,
            "Gym": gym,
        })

    st.dataframe(rows, use_container_width=True, hide_index=True)
