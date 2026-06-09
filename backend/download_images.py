import os
import requests

images = {
    "cyberpunk_2077.jpg": "https://cdn.cloudflare.steamstatic.com/steam/apps/1091500/library_600x900_2x.jpg",
    "elden_ring.jpg": "https://cdn.cloudflare.steamstatic.com/steam/apps/1245620/library_600x900_2x.jpg",
    "rdr2.jpg": "https://cdn.cloudflare.steamstatic.com/steam/apps/1174180/library_600x900_2x.jpg",
    "gta5.jpg": "https://cdn.cloudflare.steamstatic.com/steam/apps/271590/library_600x900_2x.jpg",
    "witcher3.jpg": "https://cdn.cloudflare.steamstatic.com/steam/apps/292030/library_600x900_2x.jpg",
    "sekiro.jpg": "https://cdn.cloudflare.steamstatic.com/steam/apps/814380/library_600x900_2x.jpg",
    "death_stranding.jpg": "https://cdn.cloudflare.steamstatic.com/steam/apps/1850570/library_600x900_2x.jpg",
    "gow_ragnarok.jpg": "https://cdn.cloudflare.steamstatic.com/steam/apps/2322010/library_600x900_2x.jpg",
    "ff16.jpg": "https://cdn.cloudflare.steamstatic.com/steam/apps/2515020/library_600x900_2x.jpg",
    "stardew_valley.jpg": "https://cdn.cloudflare.steamstatic.com/steam/apps/413150/library_600x900_2x.jpg"
}

base_dir = os.path.dirname(os.path.abspath(__file__))
static_dir = os.path.join(base_dir, "static", "images")
os.makedirs(static_dir, exist_ok=True)

print(f"Downloading images to {static_dir}...")

# Disable proxies
session = requests.Session()
session.trust_env = False

for name, url in images.items():
    file_path = os.path.join(static_dir, name)
    if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
        print(f"Skipping {name}, already exists.")
        continue
        
    print(f"Downloading {name}...")
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        # Explicitly set proxies to empty
        resp = session.get(url, headers=headers, timeout=30, proxies={"http": None, "https": None})
        if resp.status_code == 200:
            with open(file_path, "wb") as f:
                f.write(resp.content)
            print(f"Saved {name}")
        else:
            print(f"Failed to download {name}: Status {resp.status_code}")
    except Exception as e:
        print(f"Error downloading {name}: {e}")

print("Download complete.")
