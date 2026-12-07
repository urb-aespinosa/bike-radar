import requests
import json
from geopy.distance import geodesic
from datetime import datetime
from zoneinfo import ZoneInfo

def main():
    while True: #valida la eleccion
        try:
            choice = validate_choice(input("Are you looking for a bike or a dock? (Enter 'bike' or 'dock'): "))
            break
        except ValueError:
            print("Invalid choice. Please enter 'bike' or 'dock'.")
    while True: #valida que las coordenadas sean correctas
        try:
            origin = validate_coordinates((input("Enter your current location (latitude, longitude): ")))
            break
        except ValueError:
            print("Coordinates are out of bounds for Mexico City.")
    while True: #valida que el radio sea correcto
        try:
            radius = validate_radius((input("Enter the radius in meters: ")))
            break
        except ValueError:
            print("Radius must be between 100 and 1000 meters.")
    try:
        stations = station_information()
        stations_status = station_status()
    except requests.RequestException:
        print("ECOBICI couldn't be reached")
        return

    station_list = filter_stations(stations, origin, radius)
    list_with_status = stations_info_status(station_list, stations_status)
    available_bikes_list = available_bikes(list_with_status)
    available_docks_list = available_docks(list_with_status)
    if choice == 'bike':
        if len(available_bikes_list) > 0:
            print(f"In a radius of {radius} meters from your location, there are {len(available_bikes_list)} stations available:")
            available_bikes_list.sort(key=lambda station: station["distance_m"])
            for station in available_bikes_list:
                reported_at = format_report_time(station["last_reported"])
                distance = station["distance_m"]
                print(f">Station: {station['name']}, Bikes Available: {station['num_bikes_available']} ({distance:.2f} meters (geographical distance) - Last report: {reported_at}")
        else:
            print(f"No stations with available bikes found within a radius of {radius} meters from your location.")
    if choice == 'dock':
        if len(available_docks_list) > 0:
            print(f"In a radius of {radius} meters from your location, there are {len(available_docks_list)} stations available:")
            available_docks_list.sort(key=lambda station: station["distance_m"])
            for station in available_docks_list:
                reported_at = format_report_time(station["last_reported"])
                distance = station["distance_m"]
                print(f">Station: {station['name']}, Docks Available: {station['num_docks_available']} ({distance:.2f} meters (geographical distance) - Last report: {reported_at}")
        else:
            print(f"No stations with available docks found within a radius of {radius} meters from your location.")


def validate_choice(choice): #valida que la eleccion sea correcta
    if choice.lower() not in ['bike', 'dock']:
        raise ValueError("Invalid choice. Please enter 'bike' or 'dock'.")
    return choice.lower()


def validate_coordinates(text): #valida que las coordenadas sean correctas
    latitude, longitude  = text.split(",")
    latitude = float(latitude.strip())
    longitude = float(longitude.strip())
    if 19.3440 <= latitude <= 19.4711 and -99.2129 <= longitude <= -99.1308:
        return (latitude, longitude)
    else:
        raise ValueError


def validate_radius(value): #valida que el radio sea un número positivo
    radius = int(value)
    if 100 <= radius <= 1000:
        return radius
    else:
        raise ValueError("Radius must be between 100 and 1000 meters.")


def calculate_distance(point_a, point_b): #calcula distancia entre dos coordenadas
    distance = geodesic(point_a, point_b).meters
    return distance


def station_information(): #consulta API para obtener información de estaciones
    response = requests.get("https://gbfs.mex.lyftbikes.com/gbfs/en/station_information.json", timeout=10)
    response.raise_for_status()
    data = response.json()
    stations_info = data["data"]["stations"]
    return stations_info


def filter_stations(stations, origin, radius): #filtra estaciones por radio de distancia
    station_list = []
    for station in stations:
        station_coordinates = (station["lat"], station["lon"])
        distance = calculate_distance(origin, station_coordinates)
        if distance <= radius:
            result = station.copy()
            result["distance_m"] = distance
            station_list.append(result)
    return station_list


def station_status(): #consulta API para obtener información de estado de estaciones
    response = requests.get("https://gbfs.mex.lyftbikes.com/gbfs/en/station_status.json", timeout=10)
    response.raise_for_status()
    data = response.json()
    stations_status = data["data"]["stations"]
    return stations_status


def stations_info_status(station_list, station_status): #combina la información de las estaciones con su estado
    statuses_by_id = {}
    for status in station_status:
        statuses_by_id[status["station_id"]] = status
    list_with_status = []
    for station in station_list:
        station_id = station["station_id"]
        result = {}
        if station_id in statuses_by_id:
            status = statuses_by_id[station_id]
            result.update({
                "station_id": station_id,
                "name": station["name"],
                "lat": station["lat"],
                "lon": station["lon"],
                "capacity": station["capacity"],
                "distance_m": station["distance_m"],
                "num_bikes_available": status["num_bikes_available"],
                "num_bikes_disabled": status["num_bikes_disabled"],
                "num_docks_available": status["num_docks_available"],
                "num_docks_disabled": status["num_docks_disabled"],
                "is_installed": status["is_installed"],
                "is_renting": status["is_renting"],
                "is_returning": status["is_returning"],
                "last_reported": status["last_reported"]
            })
            list_with_status.append(result)
    return list_with_status


def available_bikes(station_list): #cuenta el número de estaciones disponibles
    available_bikes = []
    for station in station_list:
        if station["is_installed"] == 1 and station["num_bikes_available"] > 0 and station["is_renting"] == 1:
            available_bikes.append(station)
    return available_bikes


def available_docks(station_list): #cuenta el número de estaciones disponibles
    available_docks = []
    for station in station_list:
        if station["is_installed"] == 1 and station["num_docks_available"] > 0 and station["is_returning"] == 1:
            available_docks.append(station)
    return available_docks

def format_report_time(timestamp):
    reported_at = datetime.fromtimestamp(
        timestamp,
        tz=ZoneInfo("America/Mexico_City")
    )
    return reported_at.strftime("%d/%m/%Y %H:%M")


if __name__ == "__main__":
    main()
