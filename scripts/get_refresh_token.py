"""
get_refresh_token.py
RUN THIS ONCE, LOCALLY ON YOUR OWN COMPUTER (not in CI/CD).

It opens a browser for you to log into the Google account that owns/manages
your YouTube channel, then prints a refresh token you'll store as a GitHub
Actions secret. See README.md for the full walkthrough.

Prerequisite: download 'client_secret.json' from Google Cloud Console
(OAuth 2.0 Client ID, type "Desktop app") and place it next to this script.
"""

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

def main():
    flow = InstalledAppFlow.from_client_secrets_file("client_secret.json", SCOPES)
    creds = flow.run_local_server(port=0)
    print("\n--- SAVE THESE AS GITHUB SECRETS ---")
    print(f"YT_CLIENT_ID={creds.client_id}")
    print(f"YT_CLIENT_SECRET={creds.client_secret}")
    print(f"YT_REFRESH_TOKEN={creds.refresh_token}")
    print("-------------------------------------")
    print("\nDo not commit client_secret.json or these values to your repo.")

if __name__ == "__main__":
    main()
