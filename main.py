# using classical scheme:
# День 0   — лекция
# День 1   — повторение 1
# День 3   — повторение 2
# День 7   — повторение 3
# День 14  — повторение 4
# День 30  — повторение 5

import argparse
from datetime import datetime, timedelta
from dateutil.parser import parse as parse_date

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/calendar"]

# 🔹 ИНТЕРВАЛЫ ПОВТОРЕНИЙ (Free Spaced Repetition)
SPACED_INTERVALS = [0, 1, 3, 7, 14, 30]

LECTURE_INTERVAL_DAYS = 7 # honestly don't know if it's something anyone'd wanna change but here you go

# 🔹 ИМЯ СУЩЕСТВУЮЩЕГО КАЛЕНДАРЯ
TARGET_CALENDAR_NAME = "SRS"



def get_calendar_service():
    creds = None
    try:
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    except Exception:
        pass

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json", SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open("token.json", "w") as token:
            token.write(creds.to_json())

    return build("calendar", "v3", credentials=creds)


def get_calendar_id_by_name(service, calendar_name: str) -> str:
    calendars = []
    page_token = None

    while True:
        response = service.calendarList().list(pageToken=page_token).execute()
        calendars.extend(response.get("items", []))
        page_token = response.get("nextPageToken")
        if not page_token:
            break

    matched = [c for c in calendars if c["summary"] == calendar_name]

    if not matched:
        raise RuntimeError(f"Календарь '{calendar_name}' не найден")

    if len(matched) > 1:
        raise RuntimeError(
            f"Найдено несколько календарей с именем '{calendar_name}'. "
            f"Сделай имя уникальным."
        )

    return matched[0]["id"]


def create_event(service, calendar_id, title, date, tag):
    event = {
        "summary": f"{tag} {title}",
        "start": {"date": date.strftime("%Y-%m-%d")},
        "end": {"date": (date + timedelta(days=1)).strftime("%Y-%m-%d")},
        "reminders": {
            "useDefault": False,
            "overrides": [{"method": "popup", "minutes": 60}],
        },
    }

    service.events().insert(calendarId=calendar_id, body=event).execute()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--lectures", type=int, required=True)
    parser.add_argument("--start-date", type=str, required=True)
    parser.add_argument("--tag", type=str, required=True)

    args = parser.parse_args()

    lecture_count = args.lectures
    start_date = parse_date(args.start_date).date()
    tag = args.tag

    service = get_calendar_service()
    calendar_id = get_calendar_id_by_name(service, TARGET_CALENDAR_NAME)

    print(f"Используется календарь: {TARGET_CALENDAR_NAME}")

    for lecture_index in range(lecture_count):

        lecture_day = start_date + timedelta(days=lecture_index * LECTURE_INTERVAL_DAYS)

        for repetition_index, offset in enumerate(SPACED_INTERVALS):
            event_date = lecture_day + timedelta(days=offset)

            title = f"Лекция по {tag} #{lecture_index + 1} - повторение {repetition_index + 1}"

            create_event(
                service=service,
                calendar_id=calendar_id,
                title=title,
                date=event_date,
                tag=tag,
            )

            print(
                f"Создано: {event_date} — "
                f"Лекция {lecture_index + 1}, повторение {repetition_index + 1}"
            )


if __name__ == "__main__":
    main()
