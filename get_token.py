# Run once on your computer: pip install google-auth-oauthlib && python get_token.py
from google_auth_oauthlib.flow import InstalledAppFlow
c = InstalledAppFlow.from_client_secrets_file("client_secret.json",
    ["https://www.googleapis.com/auth/youtube.upload",
     "https://www.googleapis.com/auth/youtube.readonly",
     "https://www.googleapis.com/auth/yt-analytics.readonly"]).run_local_server(port=0)
print("YT_REFRESH_TOKEN =", c.refresh_token)
