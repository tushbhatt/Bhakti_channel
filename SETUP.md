# Setup guide for first-timers
Do one part at a time. Keep a private note for the "secrets" (long passwords) you collect.
Never paste a secret into a file in GitHub or share it with anyone. Website button names may differ slightly.

## Part A: Accounts (all free)
1. Make one Gmail account for the channel.
2. Go to youtube.com, sign in, click your picture > Create a channel. Then visit youtube.com/verify and enter your phone code.
3. Sign up at github.com, huggingface.co and dash.cloudflare.com.

## Part B: Put the files on GitHub
1. Unzip bhakti-channel.zip (Windows: right-click > Extract All).
2. On github.com click + (top right) > New repository. Name: bhakti-channel. Choose Public > Create.
3. Click "uploading an existing file". Drag in all files and the music and state folders. Click Commit changes.
4. Click Add file > Create new file. In the name box type exactly: .github/workflows/run.yml
5. Open workflow-copy.txt on your computer, copy everything, paste into the big box > Commit changes.
6. Check that you can see: main.py, stories.json, state/log.json, .github/workflows/run.yml.
   If state/log.json is missing, create it the same way with just [] inside.

## Part C: Collect the secrets
1. Gemini: aistudio.google.com > Get API key > Create. Note it as GEMINI_API_KEY.
2. Cloudflare: Workers AI > Use REST API. Create a Workers AI API token (CF_API_TOKEN) and copy the Account ID (CF_ACCOUNT_ID).
3. Hugging Face: search ai4bharat/indic-parler-tts, open it, agree to the access terms.
   Then your picture > Settings > Access Tokens > New token, type Read (HF_TOKEN).

## Part D: Let the program use your YouTube channel
1. Go to console.cloud.google.com (same Gmail). Top bar > project list > New project > Create, then select it.
2. Search "YouTube Data API v3" > Enable. Do the same for "YouTube Analytics API".
3. Search "Google Auth Platform" > Get started. App name: bhakti, your email, Audience: External. Finish.
4. Audience > Publish app > Confirm. (If you skip this, sign-in stops after 7 days.)
5. Clients > Create client > type Desktop app > Create > Download JSON.
6. Rename the downloaded file to client_secret.json and put it in your unzipped folder. Do NOT upload it to GitHub.
   Open it in Notepad: note client_id (YT_CLIENT_ID) and client_secret (YT_CLIENT_SECRET).
7. Install Python from python.org/downloads. On Windows tick "Add python.exe to PATH".
8. Open the unzipped folder. Windows: click the address bar, type cmd, press Enter. Mac: right-click folder > New Terminal at Folder.
9. Type, pressing Enter after each (Mac: use pip3 and python3):
       pip install google-auth-oauthlib
       python get_token.py
10. A browser opens. Pick your channel. On "Google hasn't verified this app" click Advanced > Go to bhakti. Allow all.
11. The black window shows YT_REFRESH_TOKEN. Note it.

## Part E: Add the secrets to GitHub
In your repository: Settings > Secrets and variables > Actions > New repository secret.
Add all 7, with these exact names: GEMINI_API_KEY, CF_ACCOUNT_ID, CF_API_TOKEN, HF_TOKEN,
YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN.

## Part F: Choose language and audience (optional)
Same page > Variables tab > New repository variable.
- LANGS: default English. For rotation: English,Hindi,Tamil
  (choices: English, Hindi, Tamil, Telugu, Bengali, Marathi, Kannada)
- CAPTION_LANG: leave unset so captions match the voice. For Hindi voice with English captions set LANGS=Hindi, CAPTION_LANG=English.
- AUDIENCES: default elderly,kids (alternates). Or only one of them.

## Part G: Test, then go live
1. Actions tab > channel > Run workflow. Leave "publish" unticked > Run workflow.
2. Wait for it to finish (it can be slow). A green tick is success; click the run and download "video".
3. Watch it fully. Check names, voice, captions, faces and hands.
4. Red cross? Click the run > click the step with the cross > copy the last 20 lines and send them to Claude.
   No video but a green tick? A free limit was probably reached; try tomorrow.
5. Happy? Variables tab > add AUTO_PUBLISH with value true. It now publishes by itself.
6. For failure emails: GitHub picture > Settings > Notifications > Actions.

## Later
Add music: put .mp3 files that allow monetised use into the music folder.
Add stories: add lines to stories.json with a real source.
