import streamlit as st
import pandas as pd
import base64
import requests
import os
import tempfile
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import urllib.parse
from dotenv import load_dotenv
import streamlit.components.v1 as components

load_dotenv()

# ==========================
# CONFIG
# ==========================
TENANT_ID     = os.getenv("TENANT_ID")
CLIENT_ID     = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")

SENDER   = "swaroop.akasamu@empover.com"
RECEIVER = "ananaya.gupta@empover.com"

st.set_page_config(page_title="Map Debugger", layout="wide")

# ==========================
# LOAD DATA
# ==========================
CSV_PATH = "visit_count 1.csv"
if not os.path.exists(CSV_PATH):
    CSV_PATH = "visit_count.csv"

df = pd.read_csv(CSV_PATH)
df['total_retailers'] = df['total_retailers'].fillna(0)
df['visited_count'] = df['visited_count'].fillna(0)

# ==========================
# FUNCTIONS
# ==========================

def get_google_map_html(filtered_df, zbm_name):
    if not GOOGLE_MAPS_API_KEY:
        return "<h3>Error: GOOGLE_MAPS_API_KEY not found in .env</h3>"

    tbm_counts = filtered_df.groupby("TBM Name")["total_retailers"].sum().to_dict()
    tbm_list = sorted(filtered_df["TBM Name"].unique())
    map_colors = ["#4285F4", "#0F9D58", "#F4B400", "#DB4437", "#9C27B0", "#00BCD4", "#795548", "#CDDC39", "#9E9E9E", "#E91E63"]
    color_map = {tbm: map_colors[i % len(map_colors)] for i, tbm in enumerate(tbm_list)}
    
    markers_js = ""
    for _, row in filtered_df.iterrows():
        lat = row['lat']
        lon = row['lon']
        tbm = row['TBM Name']
        color = color_map[tbm]
        
        markers_js += f"""
        bounds.extend(new google.maps.LatLng({lat}, {lon}));
        new google.maps.Marker({{
            position: {{lat: {lat}, lng: {lon}}},
            map: map,
            icon: {{
                path: google.maps.SymbolPath.CIRCLE,
                scale: 7,
                fillColor: '{color}',
                fillOpacity: 1,
                strokeWeight: 2,
                strokeColor: 'white'
            }},
            title: "{tbm}"
        }});
        """
        
    legend_html = "<div id='legend' style='background: white; padding: 12px; margin: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.3); font-family: sans-serif; font-size: 14px;'><strong>TBM Key</strong><br>"
    for tbm in tbm_list:
        color = color_map[tbm]
        count = int(tbm_counts.get(tbm, 0))
        legend_html += f"<div style='margin-top: 5px;'><span style='display:inline-block; width:12px; height:12px; background-color:{color}; border-radius:50%; margin-right:8px; border: 1px solid #ccc;'></span>{tbm} ({count})</div>"
    legend_html += "</div>"

    html_content = f"""
    <!DOCTYPE html>
    <html>
      <head>
        <style>
          html, body {{ margin: 0; padding: 0; height: 100%; }}
          #map {{ width: 100%; height: 100%; }}
        </style>
      </head>
      <body>
        <div id="map"></div>
        {legend_html}
        <script>
          function initMap() {{
            var map = new google.maps.Map(document.getElementById('map'), {{
              mapTypeId: 'roadmap',
              disableDefaultUI: true,
              zoomControl: true
            }});
            var bounds = new google.maps.LatLngBounds();
            
            {markers_js}
            
            if (!bounds.isEmpty()) {{
                map.fitBounds(bounds);
                var listener = google.maps.event.addListener(map, "idle", function() {{ 
                    if (map.getZoom() > 16) map.setZoom(16); 
                    google.maps.event.removeListener(listener); 
                }});
            }}
            
            var legend = document.getElementById('legend');
            map.controls[google.maps.ControlPosition.RIGHT_BOTTOM].push(legend);
          }}
        </script>
        <script src="https://maps.googleapis.com/maps/api/js?key={GOOGLE_MAPS_API_KEY}&callback=initMap" async defer></script>
      </body>
    </html>
    """
    return html_content

def save_map_as_image_bytes(html_content):
    with tempfile.NamedTemporaryFile(suffix=".html", delete=False, mode="w", encoding="utf-8") as f:
        f.write(html_content)
        tmp_path = f.name

    try:
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--force-device-scale-factor=1.5")
        
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
        driver.set_window_size(1800, 1000)
        
        win_path = tmp_path.replace(chr(92), '/')
        driver.get(f"file:///{win_path}")
        time.sleep(5)
        
        element = driver.find_element(By.ID, "map")
        image_bytes = element.screenshot_as_png
        driver.quit()
    finally:
        if os.path.exists(tmp_path): os.unlink(tmp_path)

    return image_bytes

def get_token():
    url = f"https://login.microsoftonline.com/{TENANT_ID}/oauth2/v2.0/token"
    data = {
        "client_id": CLIENT_ID,
        "scope": "https://graph.microsoft.com/.default",
        "client_secret": CLIENT_SECRET,
        "grant_type": "client_credentials"
    }
    return requests.post(url, data=data).json()["access_token"]

def send_mail(image_bytes, zbm_name):
    token = get_token()
    encoded_img = base64.b64encode(image_bytes).decode()

    body = {
        "message": {
            "subject": f"Retailer Visit Map - {zbm_name}",
            "body": {
                "contentType": "HTML",
                "content": f"Please find attached the high-resolution retailer visit map for {zbm_name}."
            },
            "toRecipients": [{"emailAddress": {"address": RECEIVER}}],
            "attachments": [
                {
                    "@odata.type": "#microsoft.graph.fileAttachment",
                    "name": f"Retailer_Map_{zbm_name}.png",
                    "contentType": "image/png",
                    "contentBytes": encoded_img
                }
            ]
        }
    }

    resp = requests.post(
        f"https://graph.microsoft.com/v1.0/users/{SENDER}/sendMail",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json=body
    )
    return resp.status_code

# ==========================
# MAIN UI
# ==========================
st.title("📍 Retailer Map Debugger (Google Maps)")
st.markdown("Use this to verify map framing and zoom levels for individual ZBMs.")

zbm_list = sorted(df['ZBM Name'].dropna().unique())
selected_zbm = st.selectbox("Select ZBM to View:", zbm_list)

if selected_zbm:
    filtered_df = df[df['ZBM Name'] == selected_zbm]

    if filtered_df.empty:
        st.warning("No data available for this ZBM.")
    else:
        html_content = get_google_map_html(filtered_df, selected_zbm)
        
        # Display the map in Streamlit
        components.html(html_content, height=800)

        if st.button(f"📧 Send Map Report for {selected_zbm}"):
            with st.spinner("Generating and sending map..."):
                img_bytes = save_map_as_image_bytes(html_content)
                status = send_mail(img_bytes, selected_zbm)
                if status in (200, 202):
                    st.success(f"✅ Map Sent for {selected_zbm} to {RECEIVER}")
                else:
                    st.error(f"❌ Failed to send mail. Status: {status}")
