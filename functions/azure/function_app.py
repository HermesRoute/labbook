from __future__ import annotations

import azure.functions as func
import json
import os
import uuid
import requests
from datetime import date, datetime, timedelta

from azure.cosmos import CosmosClient

app = func.FunctionApp()

def get_sessions_container():
    client = CosmosClient(
        os.environ["COSMOS_ENDPOINT"],
        credential=os.environ["COSMOS_KEY"]
    )
    database = client.get_database_client("labbook")
    return database.get_container_client("sessions")

def check_api_key(req: func.HttpRequest) -> bool:
    key = req.headers.get("x-api-key")
    return key == os.environ.get("FUNCTION_API_KEY")

@app.route(route="log", methods=["POST"], auth_level=func.AuthLevel.ANONYMOUS)
def quick_log(req: func.HttpRequest) -> func.HttpResponse:
    if not check_api_key(req):
        return func.HttpResponse(
            json.dumps({"error": "Unauthorized"}),
            status_code=401,
            mimetype="application/json",
        )

    try:
        body = req.get_json()
    except ValueError:
        return func.HttpResponse(
            json.dumps({"error": "Invalid JSON"}),
            status_code=400,
            mimetype="application/json",
        )

    hours = body.get("hours")
    ref_name = body.get("ref_name")
    session_type = body.get("type")

    if not all([hours, ref_name, session_type]):
        return func.HttpResponse(
            json.dumps({"error": "Missing required fields: hours, ref_name, type"}),
            status_code=400,
            mimetype="application/json",
        )

    doc = {
        "id": str(uuid.uuid4()),
        "date": body.get("date", str(date.today())),
        "hours": hours,
        "type": session_type,
        "ref_name": ref_name,
        "notes": body.get("notes"),
        "created_at": datetime.now().isoformat(),
    }

    container = get_sessions_container()
    container.create_item(body=doc)

    return func.HttpResponse(
        json.dumps(doc),
        status_code=201,
        mimetype="application/json",
    )

@app.timer_trigger(schedule="0 0 4 * * *", arg_name="timer")
def daily_reminder(timer: func.TimerRequest) -> None:
    container = get_sessions_container()

    yesterday = date.today() - timedelta(days=1)
    yesterday_str = str(yesterday)

    items = list(container.query_items(
        query="SELECT * FROM c WHERE c.date = @date",
        parameters=[
            {
                "name": "@date",
                "value": yesterday_str,
            }
        ],
        enable_cross_partition_query=True,
    ))

    yesterday_hours = sum(item["hours"] for item in items)
    yesterday_breakdown = {}
    for item in items:
        name = item["ref_name"]
        yesterday_breakdown[name] = yesterday_breakdown.get(name, 0.0) + item["hours"]

    streak = 0
    check_date = yesterday
    while True:
        check_str = str(check_date)
        result = list(container.query_items(
            query="SELECT VALUE COUNT(1) FROM c WHERE c.date = @date",
            parameters=[
                {
                    "name": "@date",
                    "value": check_str,
                }
            ],
            enable_cross_partition_query=True,
        ))
        if result[0] > 0:
            streak += 1
            check_date -= timedelta(days=1)
        else:
            break

    today = date.today()
    monday = today - timedelta(days=today.weekday())
    week_items = list(container.query_items(
        query="SELECT * FROM c WHERE c.date >= @start AND c.date <= @end",
        parameters=[
            {"name": "@start", "value": str(monday)},
            {"name": "@end", "value": str(today)},
        ],
        enable_cross_partition_query=True,
    ))
    weekly_hours = sum(item["hours"] for item in week_items)

    if yesterday_hours > 0:
        breakdown = " | ".join(f"{name}: {hours}h" for name, hours in yesterday_breakdown.items())
        msg = f"**Yesterday ({yesterday_str}):** {yesterday_hours}h - {breakdown}"
    else:
        msg = f"**Yesterday ({yesterday_str}):** No study logged"

    msg += f"\n **Streak:** {streak} day{'s' if streak != 1 else ''}"
    msg += f"\n **This week:** {weekly_hours}h / 40h target"

    webhook_url = os.environ["DISCORD_WEBHOOK_URL"]
    requests.post(webhook_url, json={"content": msg})

@app.route(route="badge/streak", methods=["GET"], auth_level=func.AuthLevel.ANONYMOUS)
def create_streak_badge(req: func.HttpRequest) -> func.HttpResponse:
    container = get_sessions_container()
    yesterday = date.today() - timedelta(days=1)

    streak = 0
    check_date = yesterday
    while True:
        check_str = str(check_date)
        result = list(container.query_items(
            query="SELECT VALUE COUNT(1) FROM c WHERE c.date = @date",
            parameters=[
                {
                    "name": "@date",
                    "value": check_str,
                }
            ],
            enable_cross_partition_query=True,
        ))
        if result[0] > 0:
            streak += 1
            check_date -= timedelta(days=1)
        else:
            break

    today = date.today()
    monday = today - timedelta(days=today.weekday())
    week_items = list(container.query_items(
        query="SELECT * FROM c WHERE c.date >= @start AND c.date <= @end",
        parameters=[
            {"name": "@start", "value": str(monday)},
            {"name": "@end", "value": str(today)},
        ],
        enable_cross_partition_query=True,
    ))
    weekly_hours = sum(item["hours"] for item in week_items)

    streak_text = f"{streak} day{'s' if streak != 1 else ''}"
    weekly_text = f"{weekly_hours}h / 40h"

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="280" height="20">
  <rect width="70" height="20" fill="#555" rx="3"/>
  <rect x="70" width="80" height="20" fill="#4c1" rx="3"/>
  <rect x="150" width="50" height="20" fill="#555" rx="3"/>
  <rect x="200" width="80" height="20" fill="#07c" rx="3"/>
  <text x="35" y="14" fill="#fff" text-anchor="middle"
        font-family="Verdana" font-size="11">streak</text>
  <text x="110" y="14" fill="#fff" text-anchor="middle"
        font-family="Verdana" font-size="11">{streak_text}</text>
  <text x="175" y="14" fill="#fff" text-anchor="middle"
        font-family="Verdana" font-size="11">week</text>
  <text x="240" y="14" fill="#fff" text-anchor="middle"
        font-family="Verdana" font-size="11">{weekly_text}</text>
</svg>'''

    return func.HttpResponse(
        svg,
        mimetype="image/svg+xml",
        headers={"Cache-Control": "public, max-age=3600"}
    )

@app.route(route="badge/heatmap", methods=["GET"], auth_level=func.AuthLevel.ANONYMOUS)
def create_heatmap_badge(req: func.HttpRequest) -> func.HttpResponse:
    container = get_sessions_container()

    today = date.today()
    start = today - timedelta(days=29)

    items = list(container.query_items(
        query="SELECT * FROM c WHERE c.date >= @start AND c.date <= @end",
        parameters=[
            {"name": "@start", "value": str(start)},
            {"name": "@end", "value": str(today)},
        ],
        enable_cross_partition_query=True,
    ))

    daily_hours = {}
    for item in items:
        day = item["date"]
        daily_hours[day] = daily_hours.get(day, 0.0) + item["hours"]

    def get_color(hours: float) -> str:
        if hours == 0.0:
            return "#161b22"
        elif hours < 1.0:
            return "#0e4429"
        elif hours < 2.0:
            return "#006d32"
        elif hours < 4.0:
            return "#26a641"
        else:
            return "#39d353"

    cell_size = 10
    gap = 2
    padding = 4
    cols = 30
    width = cols * (cell_size + gap) + padding * 2
    height = cell_size + padding * 2

    rects = []
    for i in range(30):
        day = start + timedelta(days=i)
        hours = daily_hours.get(str(day), 0.0)
        color = get_color(hours)
        x = padding + i * (cell_size + gap)
        y = padding
        rects.append(
            f'<rect x="{x}" y="{y}" width="{cell_size}" height="{cell_size}" '
            f'fill="{color}" rx="2"/>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">
  <rect width="{width}" height="{height}" fill="#0d1117" rx="3"/>
  {"".join(rects)}
</svg>'''

    return func.HttpResponse(
        svg,
        mimetype="image/svg+xml",
        headers={"Cache-Control": "public, max-age=3600"},
    )