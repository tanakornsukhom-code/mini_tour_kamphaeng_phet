from __future__ import annotations

from urllib.parse import urlencode

import folium
from flask import Flask, render_template

app = Flask(__name__)

# ข้อมูลสถานที่ทั้งหมด สามารถแก้ไขคำบรรยายและ URL รูปภาพได้จากส่วนนี้
PLACES = [
    {
        "order": 1,
        "name": "มหาวิทยาลัยราชภัฏกำแพงเพชร",
        "short_name": "KPRU",
        "category": "START / EDUCATION",
        "latitude": 16.45397638782118,
        "longitude": 99.51376067107863,
        "description": (
            "เริ่มต้นทริปที่มหาวิทยาลัยราชภัฏกำแพงเพชร พื้นที่การศึกษาที่มีบรรยากาศร่มรื่น "
            "เหมาะสำหรับนัดหมายสมาชิก ตรวจสอบสัมภาระ และเตรียมตัวก่อนออกเดินทางท่องเที่ยวแบบ One Day Trip"
        ),
        "image_url": "/static/images/kpru.png",
        "image_source_url": "https://www.kpru.ac.th/",
        "accent": "#C75B39",
    },
    {
        "order": 2,
        "name": "วัดวังยาง",
        "short_name": "WAT WANG YANG",
        "category": "CULTURE / TEMPLE",
        "latitude": 16.446391788168725,
        "longitude": 99.52073571972099,
        "description": (
            "สัมผัสบรรยากาศสงบและวิถีชุมชนที่วัดวังยาง แวะสักการะ ทำบุญ และใช้เวลาชื่นชมพื้นที่โดยรอบ "
            "เป็นจุดพักใจช่วงเช้าที่ช่วยเปิดทริปให้เรียบง่ายและผ่อนคลาย"
        ),
        "image_url": "/static/images/wat-wang-yang.png",
        "image_source_url": "https://www.facebook.com/phey.raphey.khway.wngs/posts/1328391674851729/",
        "accent": "#9B7B45",
    },
    {
        "order": 3,
        "name": "ห้องเสื้อตุ๊กตา รับซ่อมผ้า",
        "short_name": "LOCAL CRAFT STOP",
        "category": "LOCAL / SERVICE",
        "latitude": 16.449781287239794,
        "longitude": 99.51496532895828,
        "description": (
            "แวะเยี่ยมชมร้านบริการในชุมชนที่สะท้อนเสน่ห์ของงานฝีมือและการดูแลเสื้อผ้าอย่างใส่ใจ "
            "จุดแวะนี้ช่วยเติมมิติแบบ Local Experience ให้เส้นทางท่องเที่ยวมีความเป็นกันเองมากขึ้น"
        ),
        "image_url": "/static/images/tookta-tailor.png",
        "image_source_url": "https://www.facebook.com/Tooktatailorshop/",
        "accent": "#4E6E66",
    },
    {
        "order": 4,
        "name": "โรบินสันไลฟ์สไตล์ กำแพงเพชร",
        "short_name": "ROBINSON LIFESTYLE",
        "category": "LUNCH / SHOPPING",
        "latitude": 16.475937081655584,
        "longitude": 99.54937484156677,
        "description": (
            "พักรับประทานอาหารกลางวัน ช้อปปิ้ง หรือเลือกซื้อของใช้ระหว่างวันในศูนย์การค้าครบวงจร "
            "เหมาะเป็นช่วงพักหลักของทริปก่อนเดินทางต่อไปยังจุดหมายสุดท้ายทางตอนเหนือของเมือง"
        ),
        "image_url": "/static/images/robinson-kamphaengphet.png",
        "image_source_url": "https://www.robinson.co.th/",
        "accent": "#244A63",
    },
    {
        "order": 5,
        "name": "เรือนจำกลางกำแพงเพชร",
        "short_name": "FINAL DESTINATION",
        "category": "LANDMARK / END",
        "latitude": 16.518795354101034,
        "longitude": 99.51161879294499,
        "description": (
            "จุดหมายสุดท้ายของเส้นทางตัวอย่าง ตั้งอยู่ทางตอนเหนือของตัวเมืองกำแพงเพชร "
            "ผู้เดินทางควรปฏิบัติตามข้อกำหนดของสถานที่ งดถ่ายภาพในพื้นที่จำกัด และตรวจสอบเงื่อนไขการเข้าพื้นที่ล่วงหน้า"
        ),
        "image_url": "/static/images/kamphaengphet-prison.png",
        "image_source_url": "https://app-kamphaengphet.com/",
        "accent": "#34373D",
    },
]


def google_maps_place_url(latitude: float, longitude: float) -> str:
    """สร้าง URL สำหรับเปิดพิกัดของสถานที่บน Google Maps"""
    query = urlencode({"api": 1, "destination": f"{latitude},{longitude}"})
    return f"https://www.google.com/maps/dir/?{query}"


def google_maps_route_url(places: list[dict]) -> str:
    """สร้าง URL เส้นทาง Google Maps จากจุดแรก ผ่านจุดกลาง ไปยังจุดสุดท้าย"""
    origin = f"{places[0]['latitude']},{places[0]['longitude']}"
    destination = f"{places[-1]['latitude']},{places[-1]['longitude']}"
    waypoints = "|".join(
        f"{place['latitude']},{place['longitude']}" for place in places[1:-1]
    )
    params = {
        "api": 1,
        "origin": origin,
        "destination": destination,
        "travelmode": "driving",
    }
    if waypoints:
        params["waypoints"] = waypoints
    return f"https://www.google.com/maps/dir/?{urlencode(params)}"


def build_map(places: list[dict]) -> str:
    """สร้างแผนที่ Folium พร้อม Marker, Popup และเส้นเชื่อมตามลำดับทริป"""
    coordinates = [(place["latitude"], place["longitude"]) for place in places]
    center_lat = sum(lat for lat, _ in coordinates) / len(coordinates)
    center_lng = sum(lng for _, lng in coordinates) / len(coordinates)

    tour_map = folium.Map(
        location=[center_lat, center_lng],
        zoom_start=13,
        tiles="CartoDB positron",
        control_scale=True,
        width="100%",
        height="560px",
    )

    folium.PolyLine(
        coordinates,
        color="#C75B39",
        weight=4,
        opacity=0.82,
        dash_array="10, 8",
        tooltip="เส้นทาง Mini Tour Trip One Day",
    ).add_to(tour_map)

    for place in places:
        popup_html = f"""
        <div style="font-family:Arial,sans-serif;width:240px;line-height:1.45">
            <div style="font-size:11px;letter-spacing:1.4px;color:#8b6a4f;margin-bottom:6px;">
                STOP {place['order']:02d}
            </div>
            <strong style="font-size:16px;color:#1d1c1a;">{place['name']}</strong>
            <p style="font-size:12px;color:#666;margin:8px 0 10px;">
                {place['description'][:115]}...
            </p>
            <a href="{place['maps_url']}" target="_blank" rel="noopener noreferrer"
               style="display:inline-block;background:#1d1c1a;color:#fff;text-decoration:none;padding:8px 12px;font-size:11px;letter-spacing:.8px;">
                ข้อมูลเส้นทาง
            </a>
        </div>
        """

        marker_html = f"""
        <div style="
            width:38px;height:38px;border-radius:50%;background:{place['accent']};
            border:3px solid #fff;box-shadow:0 4px 14px rgba(0,0,0,.28);
            display:flex;align-items:center;justify-content:center;color:#fff;
            font-family:Georgia,serif;font-size:16px;font-weight:700;">
            {place['order']}
        </div>
        """

        folium.Marker(
            [place["latitude"], place["longitude"]],
            tooltip=f"{place['order']}. {place['name']}",
            popup=folium.Popup(popup_html, max_width=280),
            icon=folium.DivIcon(
                html=marker_html,
                icon_size=(38, 38),
                icon_anchor=(19, 19),
                popup_anchor=(0, -22),
            ),
        ).add_to(tour_map)

    tour_map.fit_bounds(coordinates, padding=(35, 35))
    return tour_map.get_root().render()


@app.route("/")
def index():
    places = []
    for place in PLACES:
        enriched_place = place.copy()
        enriched_place["maps_url"] = google_maps_place_url(
            place["latitude"], place["longitude"]
        )
        places.append(enriched_place)

    route_url = google_maps_route_url(places)
    map_html = build_map(places)

    return render_template(
        "index.html",
        places=places,
        map_html=map_html,
        route_url=route_url,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5035, debug=True)
