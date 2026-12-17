import os
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

def upload(path, title, description, code, kids):
    creds = Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"],
                        client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"],
                        token_uri="https://oauth2.googleapis.com/token")
    body = {"snippet": {"title": title[:95], "description": description, "categoryId": "22",
                        "defaultLanguage": code, "defaultAudioLanguage": code},
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": kids,
                       "containsSyntheticMedia": True},
            "paidProductPlacementDetails": {"hasPaidProductPlacement": False}}
    req = build("youtube", "v3", credentials=creds).videos().insert(
        part="snippet,status,paidProductPlacementDetails", body=body,
        media_body=MediaFileUpload(str(path), mimetype="video/mp4", resumable=True))
    res = None
    while res is None:
        _, res = req.next_chunk(num_retries=3)
    return res["id"]
