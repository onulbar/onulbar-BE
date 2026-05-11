import math


EARTH_RADIUS_M = 6_371_000


def haversine(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """두 좌표 사이의 직선 거리(미터) 반환"""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lam = math.radians(lng2 - lng1)

    a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lam / 2) ** 2
    return EARTH_RADIUS_M * 2 * math.asin(math.sqrt(a))


def attach_distance(bars: list[dict], lat: float, lng: float) -> list[dict]:
    """bars 리스트 각 항목에 distance_m 필드 추가 후 거리순 정렬"""
    for bar in bars:
        bar["distance_m"] = round(haversine(lat, lng, bar["lat"], bar["lng"]))
    return sorted(bars, key=lambda b: b["distance_m"])
