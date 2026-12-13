"""Event-specific artwork; no scraping or backend fetching of arbitrary URLs."""
from urllib.parse import urlsplit
import re

# Remote promotional artwork for the demo catalog. See docs/ARTWORK.md.
DEMO_POSTERS = {
    300: 'https://pbs.twimg.com/media/GK-xNrZbsAMLjCO.jpg',
    308: 'https://s1.abcstatics.com/abc/www/multimedia/deportes/2024/10/25/cartel-topuria-Rg4YMaTMk9Z15E9TJLrvFxO-1200x840%40diario_abc.jpg',
    309: 'https://images.squarespace-cdn.com/content/v1/50710c28c4aa65eb3b63d154/403734fe-5dc4-45fb-95ef-b465f880939b/UFC%2B309_final_txt_72.jpg',
    310: 'https://cms-assets.webediamovies.pro/cdn-cgi/image/dpr%3D1%2Cfit%3Dscale-down%2Cgravity%3Dauto%2Cmetadata%3Dnone%2Cquality%3D85%2Cwidth%3D1920%2Cheight%3D1080/production/359/c2d3b4e1ab594fb47b0288749f230f16.jpeg',
    311: 'https://espnpressroom.com/us/files/2025/01/UFC_311_LosAngeles_KA_3840x2160_v3-1920x1080.png',
    312: 'https://images.mma-core.com/images/images/original/257849.jpg',
    313: 'https://www.t-mobilearena.com/assets/img/8228766030_313_TMA_Web_600x600-c3ddb3a27e.jpg',
    314: 'https://fighttime.ru/images/events/2025/ufc_314_poster.jpg?v=1.0.3',
}

def https_artwork(value):
    if not isinstance(value, str) or len(value)>4096 or any(c.isspace() or ord(c)<32 for c in value): return None
    try:
        u=urlsplit(value)
        if u.scheme=='https' and u.hostname and not u.username and not u.password and u.port in (None,443):
            return value
    except ValueError: pass
    return None

def event_poster(event):
    for key in ('posterUrl','poster_url','thumbUrl','thumb_url','thumbnailUrl','thumbnail_url','imageUrl'):
        url=https_artwork(event.get(key))
        if url: return url
    match=re.match(r'^UFC\s+(\d+)\b',str(event.get('title','')),re.I)
    return DEMO_POSTERS.get(int(match[1])) if match else None
