# Bike Radar

## Video Demo

<https://youtu.be/bJKAxEwDj9E>

## Description

Bike Radar is a Python command-line application that helps ECOBICI users find nearby stations with available bicycles or docks in Mexico City.

Users choose whether they need a bicycle (`bike`) or a place to return one (`dock`). They then enter their coordinates and a search radius between 100 and 1,000 meters.

The application retrieves station information and availability from ECOBICI’s public GBFS feeds. It identifies stations within the selected radius and checks whether they are installed, offer the requested service, and have bicycles or docks available.

Results include each station’s name, available bicycles or docks, geographic distance, and latest report time. Stations are displayed from nearest to farthest.

The project connects my interests in urban mobility and software development. Its purpose is to make public bike-sharing data useful for a specific decision: where to pick up or return a bicycle.

## Installation

Python 3.9 or later is required. An internet connection is required to retrieve ECOBICI data.

Download the project and open a terminal in its directory. Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

These activation instructions are for macOS and Linux.

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

The project uses:

- `requests` for HTTP requests.
- `geopy` for geographic distance calculations.
- `pytest` for automated tests.

Other modules, including `datetime` and `zoneinfo`, belong to Python’s standard library.

## Usage

With the virtual environment active, run:

```bash
python project.py
```

The application asks for:

1. A search option: `bike` or `dock`.
2. Coordinates in `latitude, longitude` format.
3. An integer search radius between 100 and 1,000 meters.

Example inputs:

```text
Are you looking for a bike or a dock? (Enter 'bike' or 'dock'): bike
Enter your current location (latitude, longitude): 19.383021, -99.158870
Enter the radius in meters: 250
```

The application then lists matching stations, their availability, geographic distances in meters, and report times in the `America/Mexico_City` time zone.

Availability and the number of results vary between queries. If no stations meet the conditions, the application displays a message instead of a station list.

Invalid choices, coordinates, or search radii cause the corresponding question to repeat. If an API request fails, the application displays an error message and ends the search.

## Project Structure

### `project.py`

Contains the application’s command-line workflow and functions.

`main()` collects and validates user input, coordinates API requests, and displays results.

Separate functions validate search options, coordinates, and radius; retrieve station information and status; calculate geographic distances; filter nearby stations; combine station records by identifier; select stations with available bicycles or docks; and format report timestamps.

### `test_project.py`

Contains automated tests for the application’s behavior.

A `FakeResponse` class and pytest’s `monkeypatch` fixture simulate API responses. Tests also simulate timeouts and user input, allowing relevant behavior to be checked without live API requests.

### `requirements.txt`

Lists the external packages needed to run the application and its tests.

### `README.md`

Documents the project’s purpose, installation, usage, organization, tests, design decisions, and limitations.

The `.venv` directory contains the local Python environment and installed dependencies. It is separate from the application’s source files.

## Testing

Run the automated tests from the project directory:

```bash
python -m pytest
```

The tests cover:

- Valid and invalid search options.
- Coordinate parsing and the configured geographic boundaries.
- Accepted and rejected search radii.
- Geographic distance calculations and filtering.
- Extraction of station lists from simulated API responses.
- Combining station information and status through matching identifiers.
- Exclusion of stations without availability or the required operational status.
- Timestamp formatting in Mexico City’s time zone.
- Propagation of request timeouts.
- Error messages and searches with no results in the main workflow.

API responses are simulated so the tests do not depend on internet connectivity or changing station availability.

## Design Decisions

### Separate information and availability feeds

Station information contains names, coordinates, and capacity. Station status contains availability and operational flags. The application combines these records using `station_id`, rather than assuming both feeds list stations in the same order.

A dictionary indexed by station identifier allows direct access to each station’s status.

### Functions with focused responsibilities

Input validation, API access, distance calculations, filtering, and timestamp formatting are separate functions. This makes each operation easier to understand and test independently.

### Geographic distance

The application uses `geopy` to calculate geodesic distances between the supplied coordinates and station coordinates. Each calculated distance is retained with the station’s data and used to order results.

This approach supports proximity searches without requiring a separate routing service.

### Manual coordinate entry

Users provide coordinates directly. This keeps the interface focused and avoids requiring access to the device’s location.

### Operational availability

A station must be installed and have the requested service enabled. Bicycle searches require available bicycles and rentals enabled; dock searches require available docks and returns enabled.

### Report timestamps

Each result shows the station’s `last_reported` timestamp converted to Mexico City’s time zone. This identifies when its status was reported, rather than when the user ran the search.

## Limitations

- Searches are restricted to a configured rectangle: latitude from `19.3440` to `19.4711` and longitude from `-99.2129` to `-99.1308`. This is an application boundary, not a claim about ECOBICI’s entire service area.
- Search radii are limited to integer values between 100 and 1,000 meters.
- Distances are geographic distances, not walking or cycling route lengths.
- Availability reflects the latest data returned by ECOBICI and may change before the user reaches a station.
- Users must obtain and enter their own coordinates.
- Live searches require internet access and depend on the external feeds.
- The application does not reserve bicycles or docks.

## Data Sources

Bike Radar uses ECOBICI’s public GBFS feeds:

- [Feed directory](https://gbfs.mex.lyftbikes.com/gbfs/gbfs.json)
- [Station information](https://gbfs.mex.lyftbikes.com/gbfs/en/station_information.json)
- [Station status](https://gbfs.mex.lyftbikes.com/gbfs/en/station_status.json)

More information is available on the [ECOBICI open data website](https://ecobici.cdmx.gob.mx/datos-abiertos/).
