import requests
from src.ingest.db import get_connection, init_db

ENDPOINTS = {
    "GitHub": "https://www.githubstatus.com/api/v2/incidents.json",
    "Cloudflare": "https://www.cloudflarestatus.com/api/v2/incidents.json",
    "Discord": "https://discordstatus.com/api/v2/incidents.json",
    "OpenAI": "https://status.openai.com/api/v2/incidents.json",
    "Vercel": "https://www.vercel-status.com/api/v2/incidents.json",
}

def fetch_and_store():
    init_db()
    conn = get_connection()
    cursor = conn.cursor()
    total_saved = 0

    for provider, url in ENDPOINTS.items():
        try:
            resp = requests.get(url, timeout=15)
            resp.raise_for_status()
            incidents = resp.json().get("incidents", [])

            for inc in incidents:
                inc_id = inc["id"]
                cursor.execute("""
                    INSERT OR REPLACE INTO incidents
                    (incident_id, provider, name, impact, status, created_at, updated_at, resolved_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    inc_id,
                    provider,
                    inc.get("name"),
                    inc.get("impact"),
                    inc.get("status"),
                    inc.get("created_at"),
                    inc.get("updated_at"),
                    inc.get("resolved_at"),
                ))

                for upd in inc.get("incident_updates", []):
                    cursor.execute("""
                        INSERT OR REPLACE INTO incident_updates
                        (update_id, incident_id, status, created_at, body)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        upd["id"],
                        inc_id,
                        upd.get("status"),
                        upd.get("created_at"),
                        upd.get("body"),
                    ))

                for comp in inc.get("components", []):
                    cursor.execute("""
                        INSERT OR IGNORE INTO incident_components
                        (incident_id, component_id, component_name, status)
                        VALUES (?, ?, ?, ?)
                    """, (
                        inc_id,
                        comp.get("id"),
                        comp.get("name"),
                        comp.get("status"),
                    ))

            total_saved += len(incidents)
            print(f"[OK] {provider}: Saved {len(incidents)} incidents.")
        except Exception as e:
            print(f"[ERROR] {provider}: {e}")

    conn.commit()
    conn.close()
    print(f"\n[DONE] Total incidents processed: {total_saved}")

if __name__ == "__main__":
    fetch_and_store()
