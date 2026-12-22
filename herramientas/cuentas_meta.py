"""Qué páginas e Instagram puede publicar PAGE_TOKEN. Solo nombres públicos; nunca imprime claves."""
import json, os, urllib.parse, urllib.request
u = "https://graph.facebook.com/v23.0/me/accounts?" + urllib.parse.urlencode({"fields": "name,id,tasks,instagram_business_account{username}", "access_token": os.environ["PAGE_TOKEN"].strip()})
for p in json.load(urllib.request.urlopen(u, timeout=30)).get("data", []):
    print("PAGINA:", p["name"], p["id"], "publica=" + str("CREATE_CONTENT" in p.get("tasks", [])), "instagram=" + str((p.get("instagram_business_account") or {}).get("username")))
