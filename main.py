import datetime
import os.path
import json

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# --- USER CONFIGURATION: EDIT THIS SECTION ---

# The name of the calendar you want to add events to. It must exist in your Google Calendar.
CALENDAR_NAME = "AI 2024 Core"

# Your local timezone. A list of valid timezones can be found here:
# https://en.wikipedia.org/wiki/List_of_tz_database_time_zones
TIMEZONE = "Asia/Kolkata"

# Define your segments with start and end dates (YYYY-MM-DD).
# Only 1-2, 3-4 and 5-6 need to be defined
SEGMENTS = {
    "1-2": {"start": "2025-07-28", "end": "2025-09-01"},
    "3-4": {"start": "2025-09-02", "end": "2025-10-13"},
    "5-6": {"start": "2025-10-14", "end": "2026-11-18"}
}

# List all your courses.
COURSES = [   
    {"venue": "LHC-6",     "slot": "P", "segment": "1-6", "name": "Data Structures & Applications - P"},
    {"venue": "LHC-1",     "slot": "D", "segment": "5-6", "name": "Intro to Metric Spaces - D"},
    {"venue": "LHC-2",     "slot": "A", "segment": "1-6", "name": "Numerical Analysis - A"},
    {"venue": "LHC-6",     "slot": "C", "segment": "1-6", "name": "Foundations of ML - C"},
    {"venue": "LHC-4",     "slot": "R", "segment": "3-4", "name": "DBMS 1 - R"},
    {"venue": "LHC-4",     "slot": "E", "segment": "1-6", "name": "LSSP - E"},
    {"venue": "ALH-1",     "slot": "R", "segment": "1-2", "name": "Concentration Inequalities - R"},
    {"venue": "LHC-5",     "slot": "Q", "segment": "1-4", "name": "Environmental Chemistry - Q"},
]

# --- END OF USER CONFIGURATION ---

# The timetable template is already preset, but if it has changed, you can edit it below

# 'day' uses two-letter abbreviations: MO, TU, WE, TH, FR, SA, SU.
# A single slot can have multiple meetings per week.
TIMETABLE_SLOTS = {
    "A": [
        {"day": "MO", "start": "09:00", "end": "10:00"},
        {"day": "WE", "start": "11:00", "end": "12:00"},
        {"day": "TH", "start": "10:00", "end": "11:00"}
    ],
    "B": [
        {"day": "MO", "start": "10:00", "end": "11:00"},
        {"day": "WE", "start": "09:00", "end": "10:00"},
        {"day": "TH", "start": "11:00", "end": "12:00"}
    ],
    "C": [
        {"day": "MO", "start": "11:00", "end": "12:00"},
        {"day": "WE", "start": "10:00", "end": "11:00"},
        {"day": "TH", "start": "09:00", "end": "10:00"}
    ],
    "D": [
        {"day": "MO", "start": "12:00", "end": "13:00"},
        {"day": "TU", "start": "09:00", "end": "10:00"},
        {"day": "FR", "start": "11:00", "end": "12:00"}
    ],
    "E": [
        {"day": "TU", "start": "10:00", "end": "11:00"},
        {"day": "TH", "start": "12:00", "end": "13:00"},
        {"day": "FR", "start": "09:00", "end": "10:00"}
    ],
    "F": [
        {"day": "TU", "start": "11:00", "end": "12:00"},
        {"day": "WE", "start": "14:30", "end": "15:30"},
        {"day": "FR", "start": "10:00", "end": "11:00"}
    ],
    "G": [
        {"day": "TU", "start": "12:00", "end": "13:00"},
        {"day": "WE", "start": "12:00", "end": "13:00"},
        {"day": "FR", "start": "12:00", "end": "13:00"}
    ],
    "P": [
        {"day": "MO", "start": "14:30", "end": "16:00"},
        {"day": "TH", "start": "16:00", "end": "17:30"}
    ],
    "Q": [
        {"day": "MO", "start": "16:00", "end": "17:30"},
        {"day": "TH", "start": "14:30", "end": "16:00"}
    ],
    "R": [
        {"day": "TU", "start": "14:30", "end": "16:00"},
        {"day": "FR", "start": "16:00", "end": "17:30"}
    ],
    "S": [
        {"day": "TU", "start": "16:00", "end": "17:30"},
        {"day": "FR", "start": "14:30", "end": "16:00"}
    ],
    "Challenge Lectures": [
        {"day": "WE", "start": "15:30", "end": "17:30"}
    ],
    "FN1": [{"day": "MO", "start": "09:00", "end": "13:00"}],
    "FN2": [{"day": "TU", "start": "09:00", "end": "13:00"}],
    "FN3": [{"day": "WE", "start": "09:00", "end": "13:00"}],
    "FN4": [{"day": "TH", "start": "09:00", "end": "13:00"}],
    "FN5": [{"day": "FR", "start": "09:00", "end": "13:00"}],
    "AN1": [{"day": "MO", "start": "14:30", "end": "17:30"}],
    "AN2": [{"day": "TU", "start": "14:30", "end": "17:30"}],
    "AN4": [{"day": "TH", "start": "14:30", "end": "17:30"}],
    "AN5": [{"day": "FR", "start": "14:30", "end": "17:30"}],
}

SEGMENTS["1-4"] = {"start": SEGMENTS["1-2"]["start"], "end": SEGMENTS["3-4"]["end"]}
SEGMENTS["3-6"] = {"start": SEGMENTS["3-4"]["start"], "end": SEGMENTS["5-6"]["end"]}
SEGMENTS["1-6"] = {"start": SEGMENTS["1-2"]["start"], "end": SEGMENTS["5-6"]["end"]}

# --- SCRIPT LOGIC: DO NOT EDIT BELOW THIS LINE ---

# Scopes define the level of access you are requesting.
# 'calendar' scope allows reading, writing, and deleting events.
SCOPES = ["https://www.googleapis.com/auth/calendar"]

def authenticate_google():
    """Handles user authentication and returns a service object to interact with the API."""
    creds = None
    # The file token.json stores the user's access and refresh tokens.
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.json", "w") as token:
            token.write(creds.to_json())
    
    try:
        print("Trying to connect to calendar service")
        service = build("calendar", "v3", credentials=creds)
        print("✅ Successfully connected to Google Calendar API.")
        return service
    except HttpError as error:
        print(f"An error occurred during authentication: {error}")
        return None

def get_calendar_id(service, calendar_name):
    """Finds the ID of a calendar by its name."""
    print(f"Searching for calendar: '{calendar_name}'...")
    try:
        page_token = None
        while True:
            calendar_list = service.calendarList().list(pageToken=page_token).execute()
            for calendar_list_entry in calendar_list["items"]:
                if calendar_list_entry["summary"] == calendar_name:
                    print(f"✅ Found calendar! ID: {calendar_list_entry['id']}")
                    return calendar_list_entry["id"]
            page_token = calendar_list.get("nextPageToken")
            if not page_token:
                break
    except HttpError as error:
        print(f"An error occurred while fetching calendar list: {error}")
    
    print(f"❌ Error: Calendar with name '{calendar_name}' not found.")
    return None

def create_course_events(service, calendar_id):
    """Creates recurring events for each course in the specified calendar."""
    print("\n🗓️  Starting to create calendar events...")
    day_map = {"MO": 0, "TU": 1, "WE": 2, "TH": 3, "FR": 4, "SA": 5, "SU": 6}

    for course in COURSES:
        try:
            segment_info = SEGMENTS[course["segment"]]
            slot_timings = TIMETABLE_SLOTS[course["slot"]]
        except KeyError as e:
            print(f"⚠️  Skipping course '{course['name']}' due to missing key: {e}. Check your configuration.")
            continue

        segment_start = datetime.datetime.strptime(segment_info["start"], "%Y-%m-%d").date()
        segment_end = datetime.datetime.strptime(segment_info["end"], "%Y-%m-%d").date()
        
        # RRULE 'UNTIL' date is exclusive. We set it to the day *after* the segment ends at 00:00:00 UTC.
        until_date_formatted = (segment_end + datetime.timedelta(days=1)).strftime("%Y%m%dT000000Z")

        for timing in slot_timings:
            day_of_week_str = timing["day"]
            start_time_str = timing["start"]
            end_time_str = timing["end"]
            
            # Find the first actual date of the class in the segment
            first_event_date = segment_start
            target_weekday = day_map[day_of_week_str]
            while first_event_date.weekday() != target_weekday:
                first_event_date += datetime.timedelta(days=1)
            
            # If the first occurrence is after the segment ends, skip it.
            if first_event_date > segment_end:
                continue

            start_datetime_iso = f"{first_event_date.strftime('%Y-%m-%d')}T{start_time_str}:00"
            end_datetime_iso = f"{first_event_date.strftime('%Y-%m-%d')}T{end_time_str}:00"

            event_body = {
                "summary": course["name"],
                "location": course["venue"],
                "start": {"dateTime": start_datetime_iso, "timeZone": TIMEZONE},
                "end": {"dateTime": end_datetime_iso, "timeZone": TIMEZONE},
                "recurrence": [f"RRULE:FREQ=WEEKLY;UNTIL={until_date_formatted};BYDAY={day_of_week_str}"],
                "reminders": {"useDefault": False, "overrides": [{"method": "popup", "minutes": 10}]},
            }

            try:
                print(f"  -> Creating event: '{course['name']}' on {day_of_week_str}s at {start_time_str}")
                service.events().insert(calendarId=calendar_id, body=event_body).execute()
            except HttpError as error:
                print(f"  ❌ Failed to create event for '{course['name']}'. Reason: {error}")
    
    print("\n✨ All events have been processed!")


def main():
    """Main function to run the script."""
    service = authenticate_google()
    if service:
        calendar_id = get_calendar_id(service, CALENDAR_NAME)
        if calendar_id:
            create_course_events(service, calendar_id)

if __name__ == "__main__":
    main()