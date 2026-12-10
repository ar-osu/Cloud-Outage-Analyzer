import requests

ENDPOINTS = {
    "GitHub": "https://www.githubstatus.com/api/v2/incidents.json",
    "Cloudflare": "https://www.cloudflarestatus.com/api/v2/incidents.json",
    "Discord": "https://discordstatus.com/api/v2/incidents.json",
    "OpenAI": "https://status.openai.com/api/v2/incidents.json",
    "Vercel": "https://www.vercel-status.com/api/v2/incidents.json",
}

def check_endpoints():
    for provider, url in ENDPOINTS.items():
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            incidents = data.get("incidents", [])
            sample_keys = list(incidents[0].keys()) if incidents else []
            print(f"[OK] {provider}: {len(incidents)} incidents fetched | Keys: {sample_keys[:6]}...")
        except Exception as e:
            print(f"[FAIL] {provider}: {e}")

if __name__ == "__main__":
    check_endpoints()
