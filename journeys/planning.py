from datetime import timedelta
from itertools import permutations
from math import cos, radians, hypot, ceil
from .catalog import CATALOG
from .recommendations import rank

TRIP_FIELDS = ('title', 'destination', 'start', 'end', 'travelers', 'budget', 'interests', 'pace', 'accessibility')


def trip_snapshot(trip):
    return {name: getattr(trip, name).isoformat() if name in ('start', 'end') else getattr(trip, name)
            for name in TRIP_FIELDS}


def travel_minutes(a, b):
    latitude = (a[4] + b[4]) / 2
    distance = hypot((a[4] - b[4]) * 111, (a[5] - b[5]) * 111 * cos(radians(latitude)))
    return max(10, ceil(distance / 25 * 60))


def plan_trip(trip):
    destination = CATALOG[trip.destination]
    days = (trip.end - trip.start).days + 1
    available = trip.budget - destination.daily * trip.travelers * days
    places = [place for place in destination.places if not trip.accessibility or place[6]]
    places.sort(key=lambda p: (-rank(p, trip.interests, available, trip.travelers, trip.accessibility), p[0]))
    result = []
    max_activities = {"relaxed": 2, "regular": 3, "packed": 4}[trip.pace]
    for index in range(days):
        selected = []
        for place in places[:]:
            if len(selected) >= max_activities:
                break
            cost = place[2] * trip.travelers
            if cost > max(0, available):
                continue
            candidate = selected + [place]
            order = min(permutations(candidate), key=lambda route: sum(travel_minutes(a, b) for a, b in zip(route, route[1:])))
            minutes = sum(p[3] for p in order) + sum(travel_minutes(a, b) for a, b in zip(order, order[1:]))
            if minutes > 480:
                continue
            selected = list(order)
            places.remove(place)
            available -= cost
        activities = []
        cursor = 9 * 60
        for position, place in enumerate(selected):
            transfer = travel_minutes(selected[position - 1], place) if position else 0
            cursor += transfer
            activities.append({"name": place[0], "category": place[1], "cost": place[2] * trip.travelers,
                               "minutes": place[3], "time": f"{cursor // 60:02}:{cursor % 60:02}",
                               "transfer": transfer, "lat": place[4], "lng": place[5]})
            cursor += place[3]
        result.append({"date": (trip.start + timedelta(days=index)).isoformat(), "activities": activities, "note": ""})
    return result


def estimate(trip):
    base = CATALOG[trip.destination].daily * trip.travelers * len(trip.itinerary)
    activities = sum(a["cost"] for day in trip.itinerary for a in day["activities"])
    return {"base": base, "activities": activities, "total": base + activities, "remaining": trip.budget - base - activities}


def reschedule(activities):
    cursor = 9 * 60
    previous = None
    for activity in activities:
        point = (None, None, None, None, activity['lat'], activity['lng'])
        transfer = travel_minutes(previous, point) if previous else 0
        cursor += transfer
        activity['transfer'] = transfer
        activity['time'] = f'{cursor // 60:02}:{cursor % 60:02}'
        cursor += activity['minutes']
        previous = point
    return cursor <= 17 * 60


def add_activity(trip, day, place_index):
    destination = CATALOG[trip.destination]
    if not 0 <= place_index < len(destination.places):
        raise ValueError('Unknown place.')
    place = destination.places[place_index]
    if trip.accessibility and not place[6]:
        raise ValueError('This place does not match your mobility preference.')
    if any(item['name'] == place[0] for entry in trip.itinerary for item in entry['activities']):
        raise ValueError('This place is already in your itinerary.')
    if place[2] * trip.travelers > max(0, estimate(trip)['remaining']):
        raise ValueError('This activity exceeds your budget.')
    day['activities'].append({'name': place[0], 'category': place[1], 'cost': place[2] * trip.travelers,
                              'minutes': place[3], 'lat': place[4], 'lng': place[5]})
    if not reschedule(day['activities']):
        raise ValueError('This activity would exceed the available day.')
