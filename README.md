# Train Station Timetable Manager

A web-based application for creating and managing train station timetables with automatic JSON feed generation.

## Features

- **Web Interface**: User-friendly form to create train timetables
- **Automatic Schedule Generation**: Creates departure times based on first service and frequency
- **JSON API**: RESTful API for managing timetables
- **Public Feed**: JSON feed endpoint for public consumption
- **Data Persistence**: Saves timetables to local JSON file

## Installation

1. Install Python dependencies:
```bash
pip install flask flask-cors
```

2. Run the application:
```bash
cd main_server
python main.py
```

3. Open your browser and navigate to:
```
http://localhost:5000
```

## API Endpoints

### Web Interface
- `GET /` - Main timetable management interface

### API Endpoints
- `GET /api/timetables` - Get all timetables
- `POST /api/timetables` - Create a new timetable
- `DELETE /api/timetables/{id}` - Delete a timetable

### Public Feed
- `GET /feed.json` - Public JSON feed for transit data

## Timetable Data Structure

### Input Fields
- **Line**: Railway line name (e.g., "Central Line")
- **Destination**: Final destination (e.g., "London Paddington")
- **Carriages**: Number of train carriages (1-20)
- **First Service**: Time of first departure (HH:MM format)
- **Frequency**: Minutes between departures

### Generated Data
The system automatically generates:
- Unique timetable ID
- Complete departure schedule (up to 50 services)
- Creation timestamp
- JSON feed data

## JSON Feed Format

The public feed (`/feed.json`) provides data in this format:

```json
{
  "station_name": "Train Station",
  "last_updated": "2025-08-09T10:30:00.123456",
  "lines": [
    {
      "line": "Central Line",
      "destination": "London Paddington",
      "carriages": 8,
      "frequency_minutes": 15,
      "first_service": "06:00",
      "next_departures": ["06:00", "06:15", "06:30", "06:45", "07:00", ...]
    }
  ]
}
```

## Usage Examples

### Creating a Timetable via Web Interface
1. Open the web interface at `http://localhost:5000`
2. Fill in the form with:
   - Line: "District Line"
   - Destination: "Wimbledon"
   - Carriages: 6
   - First Service: "05:30"
   - Frequency: 10 (minutes)
3. Click "Create Timetable"

### Creating a Timetable via API
```bash
curl -X POST http://localhost:5000/api/timetables \
  -H "Content-Type: application/json" \
  -d '{
    "line": "District Line",
    "destination": "Wimbledon", 
    "carriages": 6,
    "first_service": "05:30",
    "frequency": 10
  }'
```

### Getting the JSON Feed
```bash
curl http://localhost:5000/feed.json
```

## Data Storage

Timetables are stored in `timetables.json` in the same directory as the main script. The file is automatically created and updated when timetables are added or deleted.

## Development

The application is built with:
- **Backend**: Flask (Python)
- **Frontend**: HTML, CSS, JavaScript
- **Data Storage**: JSON file
- **CORS**: Enabled for cross-origin requests

## Configuration

The server runs on:
- **Host**: 0.0.0.0 (accessible from other devices on network)
- **Port**: 5000
- **Debug**: Enabled (for development)

To change these settings, modify the `app.run()` call in `main.py`.
