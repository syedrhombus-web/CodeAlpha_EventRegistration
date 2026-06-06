from flask import Flask, request, redirect, render_template, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///events.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Models
class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(500), nullable=False)
    date = db.Column(db.String(50), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    registrations = db.relationship('Registration', backref='event', lazy=True)
    
class Registration(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=False)

# Create tables
with app.app_context():
    db.create_all()
    
    # Add sample events if none exist
    if Event.query.count() == 0:
        sample_events = [
            Event(name="Python Workshop", description="Learn Python programming basics from scratch. Perfect for beginners!", date="2026-06-15", location="Online (Zoom)", capacity=50),
            Event(name="Web Dev Bootcamp", description="Full-stack web development with HTML, CSS, JavaScript, and React", date="2026-06-20", location="Conference Hall A", capacity=100),
            Event(name="AI Summit 2026", description="Future of Artificial Intelligence and Machine Learning", date="2026-06-25", location="Grand Hotel, Hall B", capacity=30),
            Event(name="Data Science Workshop", description="Introduction to data analysis, pandas, and visualization", date="2026-07-01", location="Online", capacity=40),
        ]
        for event in sample_events:
            db.session.add(event)
        db.session.commit()

# Routes
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/events')
def get_events():
    events = Event.query.all()
    events_list = []
    for event in events:
        events_list.append({
            'id': event.id,
            'name': event.name,
            'description': event.description,
            'date': event.date,
            'location': event.location,
            'capacity': event.capacity,
            'registrations_count': len(event.registrations)
        })
    return jsonify(events_list)

@app.route('/api/events/<int:event_id>')
def get_event(event_id):
    event = Event.query.get_or_404(event_id)
    return jsonify({
        'id': event.id,
        'name': event.name,
        'description': event.description,
        'date': event.date,
        'location': event.location,
        'capacity': event.capacity,
        'available_spots': event.capacity - len(event.registrations)
    })

@app.route('/api/register', methods=['POST'])
def register_for_event():
    data = request.get_json()
    
    # Check if event exists
    event = Event.query.get(data.get('event_id'))
    if not event:
        return jsonify({'error': 'Event not found'}), 404
    
    # Check capacity
    if len(event.registrations) >= event.capacity:
        return jsonify({'error': 'Sorry, this event is full!'}), 400
    
    # Check if already registered with same email
    existing = Registration.query.filter_by(email=data['email'], event_id=data['event_id']).first()
    if existing:
        return jsonify({'error': 'You are already registered for this event!'}), 400
    
    # Create registration
    registration = Registration(
        name=data['name'],
        email=data['email'],
        phone=data['phone'],
        event_id=data['event_id']
    )
    db.session.add(registration)
    db.session.commit()
    
    return jsonify({'message': 'Registration successful! 🎉', 'registration_id': registration.id})

@app.route('/api/registrations/<string:email>')
def get_user_registrations(email):
    registrations = Registration.query.filter_by(email=email).all()
    result = []
    for reg in registrations:
        result.append({
            'event_name': reg.event.name,
            'event_date': reg.event.date,
            'registration_id': reg.id,
            'name': reg.name,
            'email': reg.email
        })
    return jsonify(result)

@app.route('/api/cancel/<int:registration_id>', methods=['DELETE'])
def cancel_registration(registration_id):
    registration = Registration.query.get_or_404(registration_id)
    db.session.delete(registration)
    db.session.commit()
    return jsonify({'message': 'Registration cancelled successfully'})

@app.route('/events')
def events_page():
    return render_template('events.html')

@app.route('/register/<int:event_id>')
def register_page(event_id):
    return render_template('register.html', event_id=event_id)

@app.route('/my-registrations')
def my_registrations():
    return render_template('my_registrations.html')

if __name__ == '__main__':
    app.run(debug=True)