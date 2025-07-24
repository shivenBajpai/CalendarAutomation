# Setup Instructions: Authorize Access to Your Calendar

You need to create API credentials so the script can securely connect to your Google account. This process only needs to be done once.

### Step 1: Enable the Google Calendar API
- Go to the Google Cloud Console.
- Create a new project (e.g., name it "Calendar Automation").
- Go to APIs & Services > Library.
- Search for "Google Calendar API" and click Enable.

### Step 2: Create OAuth 2.0 Credentials
- In the left sidebar, go to APIs & Services > Credentials.
- Click + CREATE CREDENTIALS at the top and select OAuth client ID.
- If prompted, configure the consent screen first. Select External and fill in the required fields (App name, User support email, Developer contact information). You can skip the rest and save.
- Go back to Credentials and repeat step 2.
- For Application type, select Desktop app. Give it a name like "Calendar Script Client".
- Click Create. A pop-up will appear showing your Client ID and Client Secret. Click DOWNLOAD JSON and save this file.

### Step 3: Prepare Your Project Folder
- Rename the downloaded file to credentials.json.
- Place credentials.json in the same folder where you will save the Python script below.
- Install the required Python libraries by running this command in your terminal:
Bash

`pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib`

When you run the Python script for the first time, it will open a browser window asking you to log in to your Google account and grant permission. After you approve, it will create a token.json file in your folder. This file stores your authorization, so you won't have to log in every time you run the script. Do not share the token.json or credentials.json files.