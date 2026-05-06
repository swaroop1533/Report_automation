import os
import time
import base64
import requests
import pandas as pd
import math
import tempfile
import plotly.express as px
from PIL import Image
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import urllib.parse
from dotenv import load_dotenv

load_dotenv()

TENANT_ID     = os.getenv("TENANT_ID")
CLIENT_ID     = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
SENDER        = "swaroop.akasamu@empover.com"
OUTPUT_DIR    = "Screenshots"
DASHBOARD_URL = "http://localhost:8501"

VIEWPORT_WIDTH  = 1600
SLICE_HEIGHT    = 1100
BOTTOM_BUFFER   = 200

def capture_and_slice_dashboard(target_name, driver):
    encoded_name = urllib.parse.quote(target_name)
    url = f"{DASHBOARD_URL}/?target_name={encoded_name}"
    print(f"📸 Capturing Dashboard for {target_name}")
    
    driver.get(url)
    time.sleep(6)
 
    driver.execute_script("var h = document.querySelector('header[data-testid=\"stHeader\"]'); if(h) h.style.display='none'; var t = document.querySelector('[data-testid=\"stToolbar\"]'); if(t) t.style.display='none';")
 
    true_height = driver.execute_script("var sels = ['[data-testid=\"stMainBlockContainer\"]', '.block-container', '.main']; var max_h = 1080; for (var i=0; i<sels.length; i++) { var el = document.querySelector(sels[i]); if(el && el.scrollHeight>max_h) max_h=el.scrollHeight; } return max_h;")
 
    driver.set_window_size(VIEWPORT_WIDTH, int(true_height) + BOTTOM_BUFFER)
    time.sleep(3)
 
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    target_safe_name = urllib.parse.quote(target_name)
    master_path = os.path.join(OUTPUT_DIR, f"master_dashboard_{target_safe_name}.png")
    driver.save_screenshot(master_path)
 
    img = Image.open(master_path)
    w, h = img.size
    image_paths = []
    part = 1
 
    for top in range(0, h, SLICE_HEIGHT):
        bottom = min(top + SLICE_HEIGHT, h)
        chunk = img.crop((0, top, w, bottom))
        chunk_path = os.path.join(OUTPUT_DIR, f"dashboard_part_{part}_{target_safe_name}.png")
        chunk.save(chunk_path, format="PNG", optimize=False)
        image_paths.append(chunk_path)
        part += 1
 
    os.remove(master_path)
    return image_paths

def capture_map(target_name, role_type, driver):
    try:
        # Load visit count and master roles to handle ABM roll-ups
        vc_df = pd.read_csv("visit_count 1.csv")
        # Fix for NaN values
        vc_df['total_retailers'] = vc_df['total_retailers'].fillna(0)
        vc_df['visited_count'] = vc_df['visited_count'].fillna(0)
        
        master_df = pd.read_csv("Master_1_Roles.csv")
    except Exception as e:
        print(f"⚠️ Could not load map data: {e}")
        return None
        
    vc_df['TBM Name'] = vc_df['TBM Name'].astype(str).str.strip().str.upper()
    master_df['TBM'] = master_df['TBM'].astype(str).str.strip().str.upper()
    master_df['ZBM'] = master_df['ZBM'].astype(str).str.strip().str.upper()
    master_df['ABM'] = master_df['ABM'].astype(str).str.strip().str.upper()
    
    # Merge to associate TBM visits with their ZBM and ABM
    df = pd.merge(vc_df, master_df[['TBM', 'ABM', 'ZBM']], left_on='TBM Name', right_on='TBM', how='inner')
    
    if role_type == "ABM":
        filtered_df = df[df['ABM'] == target_name.upper()]
    else:
        filtered_df = df[df['ZBM'] == target_name.upper()]
        
    if filtered_df.empty:
        print(f"⚠️ No map data found for {role_type} {target_name}")
        return None

    api_key = os.getenv("GOOGLE_MAPS_API_KEY")
    if not api_key:
        print("⚠️ GOOGLE_MAPS_API_KEY not found in .env!")
        return None

    # Map colors for TBMs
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
        
        # Build JS commands to add Google Maps markers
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
        
    # Add a custom legend HTML
    legend_html = "<div id='legend' style='background: white; padding: 12px; margin: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.3); font-family: sans-serif; font-size: 14px;'><strong>TBM Key</strong><br>"
    for tbm in tbm_list:
        color = color_map[tbm]
        count = int(tbm_counts.get(tbm, 0))
        legend_html += f"<div style='margin-top: 5px;'><span style='display:inline-block; width:12px; height:12px; background-color:{color}; border-radius:50%; margin-right:8px; border: 1px solid #ccc;'></span>{tbm} ({count})</div>"
    legend_html += "</div>"

    # Build the complete HTML file
    html_content = f"""
    <!DOCTYPE html>
    <html>
      <head>
        <style>
          html, body {{ margin: 0; padding: 0; height: 100%; }}
          #map {{ width: 1800px; height: 900px; }}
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
                // Adjust zoom slightly if it's too close for a single pin
                var listener = google.maps.event.addListener(map, "idle", function() {{ 
                    if (map.getZoom() > 16) map.setZoom(16); 
                    google.maps.event.removeListener(listener); 
                }});
            }}
            
            var legend = document.getElementById('legend');
            map.controls[google.maps.ControlPosition.RIGHT_BOTTOM].push(legend);
          }}
        </script>
        <script src="https://maps.googleapis.com/maps/api/js?key={api_key}&callback=initMap" async defer></script>
      </body>
    </html>
    """
    
    with tempfile.NamedTemporaryFile(suffix=".html", delete=False, mode="w", encoding="utf-8") as f:
        f.write(html_content)
        tmp_path = f.name
        
    try:
        print(f"🗺️ Capturing Google Map for {target_name}...")
        driver.set_window_size(1800, 1000)
        win_path = tmp_path.replace(chr(92), '/')
        driver.get(f"file:///{win_path}")
        time.sleep(6) # wait for Google Maps tiles to fully render
        
        element = driver.find_element(By.ID, "map")
        target_safe_name = urllib.parse.quote(target_name)
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        map_path = os.path.join(OUTPUT_DIR, f"Retailer_Map_{target_safe_name}.png")
        element.screenshot(map_path)
        return map_path
    finally:
        if os.path.exists(tmp_path): os.unlink(tmp_path)


def get_access_token():
    resp = requests.post(f"https://login.microsoftonline.com/{TENANT_ID}/oauth2/v2.0/token", data={"client_id": CLIENT_ID, "scope": "https://graph.microsoft.com/.default", "client_secret": CLIENT_SECRET, "grant_type": "client_credentials"})
    resp.raise_for_status()
    return resp.json()["access_token"]

def send_mail(image_paths, map_path, target_name, receiver_email):
    token = get_access_token()
    attachments = []
    html_imgs = ""
    
    # Inline Dashboard 
    for i, path in enumerate(image_paths):
        with open(path, "rb") as f:
            encoded = base64.b64encode(f.read()).decode("utf-8")
        cid = f"dashboard_part_{i}"
        attachments.append({"@odata.type": "#microsoft.graph.fileAttachment", "name": os.path.basename(path), "contentType": "image/png", "contentBytes": encoded, "contentId": cid, "isInline": True})
        html_imgs += f'<img src="cid:{cid}" style="width:100%; display:block; border:none;" alt="Part {i+1}">'
        
    # Map Attachment 
    if map_path and os.path.exists(map_path):
        with open(map_path, "rb") as f:
            encoded_map = base64.b64encode(f.read()).decode("utf-8")
        attachments.append({
            "@odata.type": "#microsoft.graph.fileAttachment", 
            "name": f"Retailer_Map_{target_name}.png", 
            "contentType": "image/png", 
            "contentBytes": encoded_map,
            "isInline": False
        })
        map_html = "<p><i>📍 A detailed Retailer Map is attached to this email.</i></p>"
    else:
        map_html = ""
        
    email_html = f"<html><body><h3>Hi {target_name},</h3><p>Your Monthly Dashboard is below.</p>{map_html}{html_imgs}</body></html>"
    body = {"message": {"subject": f"{target_name} - Monthly Dashboard & Retailer Map", "body": {"contentType": "HTML", "content": email_html}, "toRecipients": [{"emailAddress": {"address": receiver_email}}], "attachments": attachments}}
    resp = requests.post(f"https://graph.microsoft.com/v1.0/users/{SENDER}/sendMail", headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"}, json=body)
    print(f"✅ Email status for {receiver_email}: {resp.status_code}")
    
    # Cleanup 
    if map_path and os.path.exists(map_path): os.remove(map_path)
    for path in image_paths:
        if os.path.exists(path): os.remove(path)

def process_leader(target_name, role_type, receiver_email):
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--force-device-scale-factor=1.5")
    
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    try:
        map_path = capture_map(target_name, role_type, driver)
        dash_paths = capture_and_slice_dashboard(target_name, driver)
        if dash_paths:
            send_mail(dash_paths, map_path, target_name, receiver_email)
    finally:
        driver.quit()
