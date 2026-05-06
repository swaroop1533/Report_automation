import io
import pandas as pd
from office365.sharepoint.client_context import ClientContext

site_url = "https://empover-my.sharepoint.com/personal/phani_krishna_empover_com"
file_url = "/personal/phani_krishna_empover_com/Documents/Report Automation-AI bots/Input_Data/AllRecords_retailer-check-in (20).xlsx"
LOCAL_SAVE_PATH = "AllRecords_retailer-check-in (20).xlsx"

cert_settings = {
    "tenant": "empover.com",
    "client_id": "a2a749a7-8054-40b8-af2d-8f0bd2540dd5",
    "thumbprint": "1459F652391D004608989826606B76EB313E93A6",
    "cert_path": "C:\\Users\\Ananta Bijay\\PycharmProjects\\PythonProject1\\selfsigncert.pem",
    "scopes": ["https://empover-my.sharepoint.com/.default"]
}

def download_data():
    try:
        ctx = ClientContext(site_url).with_client_certificate(**cert_settings)
        web = ctx.web.get().execute_query()
        print("Connected to SharePoint:", web.url)

        file_stream = io.BytesIO()
        ctx.web.get_file_by_server_relative_url(file_url).download(file_stream).execute_query()
        
        with open(LOCAL_SAVE_PATH, "wb") as f:
            f.write(file_stream.getvalue())
        print(f"✅ Downloaded and saved to {LOCAL_SAVE_PATH}")
        return True
    except Exception as e:
        print(f"❌ ERROR Downloading Data: {e}")
        return False

if __name__ == "__main__":
    download_data()
