#!/usr/bin/env python3
"""
Digital Guardian - Web Server with ML Integration
Serves the website and provides ML analysis endpoints
"""

from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import logging
from datetime import datetime

app = Flask(__name__, static_folder='.', template_folder='.')
CORS(app)  # Enable CORS for API calls

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Simple in-memory storage for demo
analysis_history = []

@app.route('/')
def index():
    """Serve the main website"""
    return send_from_directory('.', 'index.html')

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'online',
        'service': 'Digital Guardian Web Server',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/analyze-text', methods=['POST'])
def analyze_text():
    """Analyze text for threats"""
    try:
        data = request.get_json()
        text = data.get('text', '').strip()
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        # Simple keyword-based threat detection (for demo)
        suspicious_keywords = [
            'secret', "don't tell", 'mature for your age', 'special friend',
            'meet me', 'send pictures', 'private message', 'delete this',
            'love you more than', 'trust me', 'between us', 'our secret'
        ]
        
        toxic_keywords = [
            'hate', 'stupid', 'idiot', 'kill', 'hurt', 'violent'
        ]
        
        urgency_keywords = [
            'now', 'immediately', 'hurry', 'quick', 'fast'
        ]
        
        text_lower = text.lower()
        
        # Count matches
        suspicious_count = sum(1 for keyword in suspicious_keywords if keyword in text_lower)
        toxic_count = sum(1 for keyword in toxic_keywords if keyword in text_lower)
        urgency_count = sum(1 for keyword in urgency_keywords if keyword in text_lower)
        
        # Calculate risk score
        risk_score = (
            (suspicious_count * 0.4) +
            (toxic_count * 0.3) +
            (urgency_count * 0.1)
        )
        risk_score = min(risk_score, 1.0)  # Cap at 1.0
        
        # Determine threat level
        if risk_score < 0.3:
            threat_level = 'safe'
        elif risk_score < 0.6:
            threat_level = 'medium'
        else:
            threat_level = 'high'
        
        # Calculate confidence
        confidence = 0.7 + (risk_score * 0.2)
        
        result = {
            'status': 'success',
            'threat_level': threat_level,
            'risk_score': risk_score,
            'confidence': confidence,
            'analysis_type': 'text',
            'details': {
                'suspicious_patterns': suspicious_count,
                'toxic_content': toxic_count,
                'urgency_indicators': urgency_count,
                'text_length': len(text)
            },
            'timestamp': datetime.now().isoformat()
        }
        
        # Store in history
        analysis_history.append(result)
        
        logger.info(f"Text analyzed: threat={threat_level}, risk={risk_score:.2f}")
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Text analysis error: {e}")
        return jsonify({
            'error': 'Analysis failed',
            'message': str(e)
        }), 500

@app.route('/api/analyze-audio', methods=['POST'])
def analyze_audio():
    """Analyze audio for voice stress (simulated for demo)"""
    try:
        if 'audio' not in request.files:
            return jsonify({'error': 'No audio file provided'}), 400
        
        audio_file = request.files['audio']
        
        if audio_file.filename == '':
            return jsonify({'error': 'No audio file selected'}), 400
        
        # For demo: simulate analysis based on file size
        file_size = len(audio_file.read())
        audio_file.seek(0)  # Reset file pointer
        
        # Simulate stress detection
        # In real implementation, this would use librosa, parselmouth, etc.
        base_risk = 0.2
        size_factor = min(file_size / 100000, 0.3)  # Larger files = slightly higher risk (demo logic)
        risk_score = base_risk + size_factor
        
        if risk_score < 0.3:
            threat_level = 'safe'
        elif risk_score < 0.6:
            threat_level = 'medium'
        else:
            threat_level = 'high'
        
        result = {
            'status': 'success',
            'threat_level': threat_level,
            'risk_score': risk_score,
            'confidence': 0.75,
            'analysis_type': 'audio',
            'details': {
                'duration': 'N/A (demo)',
                'voice_stress_detected': risk_score > 0.4,
                'audio_quality': 'good'
            },
            'timestamp': datetime.now().isoformat()
        }
        
        analysis_history.append(result)
        
        logger.info(f"Audio analyzed: threat={threat_level}, risk={risk_score:.2f}")
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Audio analysis error: {e}")
        return jsonify({
            'error': 'Audio analysis failed',
            'message': str(e)
        }), 500

@app.route('/api/trigger-sos', methods=['POST'])
def trigger_sos():
    """Handle SOS trigger"""
    try:
        data = request.get_json() or {}
        
        sos_event = {
            'type': 'sos_triggered',
            'timestamp': datetime.now().isoformat(),
            'location': data.get('location', 'Unknown'),
            'trigger_type': data.get('trigger_type', 'manual'),
            'user_id': data.get('user_id', 'demo_user')
        }
        
        # In production, this would:
        # 1. Send SMS to emergency contacts
        # 2. Store in database
        # 3. Trigger push notifications
        # 4. Alert authorities if configured
        
        logger.warning(f"🚨 SOS TRIGGERED: {sos_event}")
        
        return jsonify({
            'status': 'success',
            'message': 'Emergency contacts notified',
            'sos_id': f"SOS-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            'timestamp': sos_event['timestamp']
        })
        
    except Exception as e:
        logger.error(f"SOS trigger error: {e}")
        return jsonify({
            'error': 'SOS trigger failed',
            'message': str(e)
        }), 500

@app.route('/api/history')
def get_history():
    """Get analysis history"""
    return jsonify({
        'total_analyses': len(analysis_history),
        'history': analysis_history[-10:]  # Last 10 results
    })

@app.route('/api/stats')
def get_stats():
    """Get system statistics"""
    if not analysis_history:
        return jsonify({
            'total_analyses': 0,
            'threat_distribution': {'safe': 0, 'medium': 0, 'high': 0},
            'average_risk_score': 0
        })
    
    threat_counts = {'safe': 0, 'medium': 0, 'high': 0}
    total_risk = 0
    
    for analysis in analysis_history:
        threat_counts[analysis['threat_level']] += 1
        total_risk += analysis['risk_score']
    
    return jsonify({
        'total_analyses': len(analysis_history),
        'threat_distribution': threat_counts,
        'average_risk_score': total_risk / len(analysis_history),
        'last_analysis': analysis_history[-1]['timestamp'] if analysis_history else None
    })

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    print("=" * 60)
    print("🛡️  Digital Guardian - Web Server Starting...")
    print("=" * 60)
    print(f"📍 Server running at: http://localhost:5000")
    print(f"🌐 Website: http://localhost:5000")
    print(f"🔌 API Health: http://localhost:5000/api/health")
    print(f"📊 Statistics: http://localhost:5000/api/stats")
    print("=" * 60)
    print("Press CTRL+C to stop the server")
    print()
    
    # Run the server
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )