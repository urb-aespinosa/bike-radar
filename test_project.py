import project
import pytest

class FakeResponse:

    def __init__(self, data):
        self.data = data

    def json(self):
        return self.data

    def raise_for_status(self):
        pass

def test_station_information(monkeypatch):
    data = {
        "data": {
            "stations": [
                {"station_id": "1", "name": "Test station"}
            ]
        }
    }
    def fake_get(url, timeout):
        return FakeResponse(data)

    monkeypatch.setattr(project.requests, "get", fake_get)

    result = project.station_information()

    assert result == [
        {"station_id": "1", "name": "Test station"}
    ]
def test_station_information_timeout(monkeypatch):
    def fake_get(url, timeout):
        raise project.requests.Timeout("Request timed out")

    monkeypatch.setattr(project.requests, "get", fake_get)

    with pytest.raises(project.requests.Timeout):
        project.station_information()

def test_validate_choice():
    validate = project.validate_choice
    assert validate("bike") == "bike"
    assert validate("dock") == "dock"
    assert validate("BIKE") == "bike"
    assert validate("DOCK") == "dock"
    with pytest.raises(ValueError):
        validate("b")

def test_validate_coordinates():
    validate = project.validate_coordinates
    assert validate("19.3440, -99.2129") == (19.3440, -99.2129)
    assert validate("19.4711, -99.1308") == (19.4711, -99.1308)
    with pytest.raises(ValueError):
        validate("19.3000, -99.2000")
    with pytest.raises(ValueError):
        validate("19 -90")

def test_validate_radius():
    validate = project.validate_radius
    assert validate("100") == 100
    assert validate("300") == 300
    assert validate("1000") == 1000
    with pytest.raises(ValueError):
        validate("10")
    with pytest.raises(ValueError):
        validate("5000")

def test_calculate_distance():
    calculate = project.calculate_distance
    point = (19.40, -99.17)
    point_b = (19.41, -99.18)
    assert calculate(point, point) == 0
    assert calculate(point, (19.41, -99.18)) > 0
    assert calculate(point, point_b) == calculate(point_b, point)

def test_filter_stations(): #filtra estaciones por radio de distancia
    filter = project.filter_stations
    origin_a = (19.40, -99.17)
    origin_b = (19.50, -99.25)
    radius_a = 100
    radius_b = 10
    stations = [
        {"station_id": "near", "lat": 19.40, "lon": -99.17, "distance_m": 100},
        {"station_id": "far", "lat": 19.45, "lon": -99.20, "distance_m": 500}
    ]
    stations_1 = []
    assert filter(stations, origin_a, radius_a) == [{"station_id": "near", "lat": 19.40, "lon": -99.17, "distance_m": 0.0}]
    assert filter(stations_1, origin_a, radius_a) == []
    assert filter(stations, origin_b, radius_b) == []

def test_station_status(monkeypatch): #consulta API para obtener información de estado de estaciones
    data = {
        "data": {
            "stations": [
                {
                    "station_id": "1",
                    "num_bikes_available": 7,
                    "num_docks_available": 29
                }
            ]
        }
    }
    def fake_get(url, timeout):
        return FakeResponse(data)

    monkeypatch.setattr(project.requests, "get", fake_get)

    result = project.station_status()

    assert result == data["data"]["stations"]

def test_stations_info_status(): #combina la información de las estaciones con su estado
    info_status = project.stations_info_status
    station_list_a = [
                {"station_id": "1", "name": "Estación de prueba", "lat": 19.40, "lon": -99.17, "capacity": 20, "distance_m": 500}
            ]
    station_list_b = [
                {"station_id": "2", "name": "Estación de prueba", "lat": 19.40, "lon": -99.17, "capacity": 20, "distance_m": 300}
            ]
    station_status_a = [
        {
            "station_id": "1",
            "num_bikes_available": 7,
            "num_bikes_disabled": 2,
            "num_docks_available": 10,
            "num_docks_disabled": 3,
            "is_installed": 1,
            "is_renting": 1,
            "is_returning": 1,
            "last_reported": 2517
        }
    ]
    station_status_b = [
        {
            "station_id": "3",
            "num_bikes_available": 7,
            "num_bikes_disabled": 2,
            "num_docks_available": 10,
            "num_docks_disabled": 3,
            "is_installed": 1,
            "is_renting": 1,
            "is_returning": 1,
            "last_reported": 2517
        }
    ]
    assert info_status(station_list_a, station_status_a) == [{
        "station_id": "1",
        "name": "Estación de prueba",
        "lat": 19.40,
        "lon": -99.17,
        "capacity": 20,
        "distance_m": 500,
        "num_bikes_available": 7,
        "num_bikes_disabled": 2,
        "num_docks_available": 10,
        "num_docks_disabled": 3,
        "is_installed": 1,
        "is_renting": 1,
        "is_returning": 1,
        "last_reported": 2517
    }]
    assert info_status(station_list_b, station_status_b) == []

def test_available_bikes(): #cuenta el número de estaciones disponibles
    bikes = project.available_bikes
    station_list_a = [{
        "station_id": "1",
        "name": "Estación de prueba",
        "lat": 19.40,
        "lon": -99.17,
        "capacity": 20,
        "num_bikes_available": 7,
        "num_bikes_disabled": 2,
        "num_docks_available": 10,
        "num_docks_disabled": 3,
        "is_installed": 1,
        "is_renting": 1,
        "is_returning": 1,
        "last_reported": 2517
    }]
    station_list_b = [{
        "station_id": "1",
        "name": "Estación de prueba",
        "lat": 19.40,
        "lon": -99.17,
        "capacity": 20,
        "num_bikes_available": 10,
        "num_bikes_disabled": 2,
        "num_docks_available": 10,
        "num_docks_disabled": 3,
        "is_installed": 1,
        "is_renting": 0,
        "is_returning": 1,
        "last_reported": 2517
    }]
    station_list_c = [{
        "station_id": "1",
        "name": "Estación de prueba",
        "lat": 19.40,
        "lon": -99.17,
        "capacity": 20,
        "num_bikes_available": 0,
        "num_bikes_disabled": 2,
        "num_docks_available": 10,
        "num_docks_disabled": 3,
        "is_installed": 1,
        "is_renting": 1,
        "is_returning": 1,
        "last_reported": 2517
    }]
    station_list_d = [{
        "station_id": "1",
        "name": "Estación de prueba",
        "lat": 19.40,
        "lon": -99.17,
        "capacity": 20,
        "num_bikes_available": 10,
        "num_bikes_disabled": 2,
        "num_docks_available": 10,
        "num_docks_disabled": 3,
        "is_installed": 0,
        "is_renting": 1,
        "is_returning": 1,
        "last_reported": 2517
    }]

    assert bikes(station_list_a) == [{
        "station_id": "1",
        "name": "Estación de prueba",
        "lat": 19.40,
        "lon": -99.17,
        "capacity": 20,
        "num_bikes_available": 7,
        "num_bikes_disabled": 2,
        "num_docks_available": 10,
        "num_docks_disabled": 3,
        "is_installed": 1,
        "is_renting": 1,
        "is_returning": 1,
        "last_reported": 2517
    }]
    assert bikes(station_list_b) == []
    assert bikes(station_list_c) == []
    assert bikes(station_list_d) == []

def test_available_docks():
    docks = project.available_docks
    station_list_a = [{
        "station_id": "1",
        "name": "Estación de prueba",
        "lat": 19.40,
        "lon": -99.17,
        "capacity": 20,
        "num_bikes_available": 7,
        "num_bikes_disabled": 2,
        "num_docks_available": 10,
        "num_docks_disabled": 3,
        "is_installed": 1,
        "is_renting": 1,
        "is_returning": 1,
        "last_reported": 2517
    }]
    station_list_b = [{
        "station_id": "1",
        "name": "Estación de prueba",
        "lat": 19.40,
        "lon": -99.17,
        "capacity": 20,
        "num_bikes_available": 7,
        "num_bikes_disabled": 2,
        "num_docks_available": 10,
        "num_docks_disabled": 3,
        "is_installed": 1,
        "is_renting": 1,
        "is_returning": 0,
        "last_reported": 2517
    }]
    station_list_c = [{
        "station_id": "1",
        "name": "Estación de prueba",
        "lat": 19.40,
        "lon": -99.17,
        "capacity": 20,
        "num_bikes_available": 7,
        "num_bikes_disabled": 2,
        "num_docks_available": 0,
        "num_docks_disabled": 3,
        "is_installed": 1,
        "is_renting": 1,
        "is_returning": 1,
        "last_reported": 2517
    }]
    station_list_d = [{
        "station_id": "1",
        "name": "Estación de prueba",
        "lat": 19.40,
        "lon": -99.17,
        "capacity": 20,
        "num_bikes_available": 7,
        "num_bikes_disabled": 2,
        "num_docks_available": 10,
        "num_docks_disabled": 3,
        "is_installed": 0,
        "is_renting": 1,
        "is_returning": 1,
        "last_reported": 2517
    }]
    assert docks(station_list_a) == [{
    "station_id": "1",
    "name": "Estación de prueba",
    "lat": 19.40,
    "lon": -99.17,
    "capacity": 20,
    "num_bikes_available": 7,
    "num_bikes_disabled": 2,
    "num_docks_available": 10,
    "num_docks_disabled": 3,
    "is_installed": 1,
    "is_renting": 1,
    "is_returning": 1,
    "last_reported": 2517
    }]
    assert docks(station_list_b) == []
    assert docks(station_list_c) == []
    assert docks(station_list_d) == []

def test_main_api_error(monkeypatch, capsys):
    answers = iter(["bike", "19.40, -99.17", "500"])

    def fake_input(prompt):
        return next(answers)

    def fake_station_information():
        raise project.requests.Timeout("Request timed out")

    monkeypatch.setattr("builtins.input", fake_input)
    monkeypatch.setattr(
        project, "station_information", fake_station_information
    )

    project.main()

    output = capsys.readouterr().out
    assert output.strip() == "ECOBICI couldn't be reached"

def test_format_report_time():
    format = project.format_report_time
    assert format(1704110400) == "01/01/2024 06:00"

def test_main_no_bikes(monkeypatch, capsys):
    answers = iter(["bike", "19.40, -99.17", "500"])

    def fake_input(prompt):
        return next(answers)

    def fake_station_information():
        return []

    def fake_station_status():
        return []

    monkeypatch.setattr("builtins.input", fake_input)
    monkeypatch.setattr(
        project, "station_information", fake_station_information
    )
    monkeypatch.setattr(
        project, "station_status", fake_station_status
    )

    project.main()

    output = capsys.readouterr().out
    assert output.strip() == (
        "No stations with available bikes found within a radius "
        "of 500 meters from your location."
    )

def test_main_no_docks(monkeypatch, capsys):
    answers = iter(["dock", "19.40, -99.17", "500"])

    def fake_input(prompt):
        return next(answers)

    def fake_station_information():
        return []

    def fake_station_status():
        return []

    monkeypatch.setattr("builtins.input", fake_input)
    monkeypatch.setattr(
        project, "station_information", fake_station_information
    )
    monkeypatch.setattr(
        project, "station_status", fake_station_status
    )

    project.main()

    output = capsys.readouterr().out
    assert output.strip() == (
        "No stations with available docks found within a radius "
        "of 500 meters from your location."
    )
