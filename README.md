# spaced_repition_scheduler_calender

The following program was derived in an attempt to simplify scheduling of spaced repetitions for arbitrary study subjects.

## Usage

Install essential libraries

```bash
pip install google-api-python-client google-auth google-auth-oauthlib python-dateutil
```

Register the app to google server cloud:

1. Google Cloud Console
2. Enable Google Calendar API
3. Create OAuth Client ID (Desktop App)
4. Download `credentials.json`  (when downloading filename is arbitrary, rename it) and put in the location of main script

Run in the following way:

```bash
python spaced_calendar.py \
  --lectures 10 \
  --start-date 2026-03-01 \
  --tag "[SR]"
```
