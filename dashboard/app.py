#!/usr/bin/env python3
"""
Simple Dashboard for Monitoring AI Agents
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
from flask import Flask, render_template, jsonify
from datetime import datetime
import glob

app = Flask(__name__)


@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')


@app.route('/api/latest_research')
def latest_research():
    """Get latest research results"""
    try:
        with open('data/research/latest_research.json', 'r') as f:
            data = json.load(f)
        return jsonify(data)
    except FileNotFoundError:
        return jsonify({"error": "No research data available yet"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/research_history')
def research_history():
    """Get list of all research sessions"""
    try:
        files = glob.glob('data/research/research_*.json')
        history = []

        for file_path in sorted(files, reverse=True)[:10]:
            with open(file_path, 'r') as f:
                data = json.load(f)
                history.append({
                    'file': os.path.basename(file_path),
                    'timestamp': data.get('saved_at'),
                    'opportunities_found': data.get('scoring', {}).get('passed_threshold', 0)
                })

        return jsonify(history)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/stats')
def stats():
    """Get overall statistics"""
    try:
        with open('data/research/latest_research.json', 'r') as f:
            data = json.load(f)

        scoring = data.get('scoring', {})
        opportunities = scoring.get('opportunities', [])

        # Calculate stats
        total_evaluated = scoring.get('total_evaluated', 0)
        passed_threshold = scoring.get('passed_threshold', 0)

        priority_counts = {
            'VERY HIGH': 0,
            'HIGH': 0,
            'MEDIUM': 0,
            'LOW': 0
        }

        for opp in opportunities:
            priority = opp.get('priority', 'LOW')
            priority_counts[priority] = priority_counts.get(priority, 0) + 1

        return jsonify({
            'total_evaluated': total_evaluated,
            'passed_threshold': passed_threshold,
            'priority_counts': priority_counts,
            'last_updated': scoring.get('scored_at')
        })

    except FileNotFoundError:
        return jsonify({
            'total_evaluated': 0,
            'passed_threshold': 0,
            'priority_counts': {},
            'last_updated': None
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('dashboard/templates', exist_ok=True)

    print("\n" + "="*60)
    print("AI Plugin Company Dashboard")
    print("="*60)
    print("\nDashboard running at: http://localhost:5000")
    print("Press Ctrl+C to stop\n")

    app.run(debug=True, host='localhost', port=5000)
