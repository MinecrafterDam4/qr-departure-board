from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any

app = Flask(__name__)
CORS(app)

# Storage for timetable data
timetables_data = []

class TimetableService:
    def __init__(self):
        self.data_file = "timetables.json"
        self.load_data()
    
    def load_data(self):
        """Load timetable data from JSON file"""
        global timetables_data
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    timetables_data = json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                timetables_data = []
    
    def save_data(self):
        """Save timetable data to JSON file"""
        with open(self.data_file, 'w') as f:
            json.dump(timetables_data, f, indent=2)
    
    def generate_schedule(self, first_service: str, frequency: int, num_services: int = 50) -> List[str]:
        """Generate departure times based on first service and frequency"""
        try:
            first_time = datetime.strptime(first_service, "%H:%M")
            schedule = []
            
            for i in range(num_services):
                departure_time = first_time + timedelta(minutes=i * frequency)
                schedule.append(departure_time.strftime("%H:%M"))
                
                # Reset to next day if past midnight
                if departure_time.hour >= 24:
                    break
                    
            return schedule
        except ValueError:
            return []
    
    def add_timetable(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add a new timetable entry"""
        schedule = self.generate_schedule(
            data['first_service'], 
            int(data['frequency'])
        )
        
        timetable_entry = {
            'id': len(timetables_data) + 1,
            'line': data['line'],
            'destination': data['destination'],
            'carriages': int(data['carriages']),
            'first_service': data['first_service'],
            'frequency': int(data['frequency']),
            'schedule': schedule,
            'created_at': datetime.now().isoformat()
        }
        
        timetables_data.append(timetable_entry)
        self.save_data()
        return timetable_entry
    
    def get_all_timetables(self) -> List[Dict[str, Any]]:
        """Get all timetables"""
        return timetables_data
    
    def delete_timetable(self, timetable_id: int) -> bool:
        """Delete a timetable by ID"""
        global timetables_data
        original_length = len(timetables_data)
        timetables_data = [t for t in timetables_data if t['id'] != timetable_id]
        
        if len(timetables_data) < original_length:
            self.save_data()
            return True
        return False

# Initialize the service
timetable_service = TimetableService()

@app.route('/')
def index():
    """Main page with timetable creation form"""
    return render_template('index.html')

@app.route('/api/timetables', methods=['GET'])
def get_timetables():
    """API endpoint to get all timetables in JSON format"""
    timetables = timetable_service.get_all_timetables()
    return jsonify({
        'status': 'success',
        'data': timetables,
        'count': len(timetables)
    })

@app.route('/api/timetables', methods=['POST'])
def create_timetable():
    """API endpoint to create a new timetable"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['line', 'destination', 'carriages', 'first_service', 'frequency']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Validate frequency is a positive integer
        try:
            frequency = int(data['frequency'])
            if frequency <= 0:
                return jsonify({'error': 'Frequency must be a positive integer'}), 400
        except ValueError:
            return jsonify({'error': 'Frequency must be a valid number'}), 400
        
        # Validate carriages is a positive integer
        try:
            carriages = int(data['carriages'])
            if carriages <= 0:
                return jsonify({'error': 'Number of carriages must be a positive integer'}), 400
        except ValueError:
            return jsonify({'error': 'Number of carriages must be a valid number'}), 400
        
        # Validate time format
        try:
            datetime.strptime(data['first_service'], "%H:%M")
        except ValueError:
            return jsonify({'error': 'First service time must be in HH:MM format'}), 400
        
        timetable = timetable_service.add_timetable(data)
        return jsonify({
            'status': 'success',
            'data': timetable
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/timetables/<int:timetable_id>', methods=['DELETE'])
def delete_timetable(timetable_id):
    """API endpoint to delete a timetable"""
    if timetable_service.delete_timetable(timetable_id):
        return jsonify({'status': 'success', 'message': 'Timetable deleted'})
    else:
        return jsonify({'error': 'Timetable not found'}), 404

@app.route('/feed.json')
def json_feed():
    """Public JSON feed endpoint for transit data"""
    timetables = timetable_service.get_all_timetables()
    
    # Transform data for public consumption
    feed_data = {
        'station_name': 'Train Station',
        'last_updated': datetime.now().isoformat(),
        'lines': []
    }
    
    for timetable in timetables:
        line_data = {
            'line': timetable['line'],
            'destination': timetable['destination'],
            'carriages': timetable['carriages'],
            'frequency_minutes': timetable['frequency'],
            'first_service': timetable['first_service'],
            'next_departures': timetable['schedule'][:10]  # Next 10 departures
        }
        feed_data['lines'].append(line_data)
    
    return jsonify(feed_data)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)