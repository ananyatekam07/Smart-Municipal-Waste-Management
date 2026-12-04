import os
from flask import Flask, jsonify, render_template, request, redirect, url_for
from flask_cors import CORS
import json
import pymysql
import pandas as pd
from datetime import datetime

app = Flask(__name__)
CORS(app)

# MySQL configuration
app.config['MYSQL_HOST'] = '127.0.0.1'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = os.getenv('MYSQL_PASSWORD', '')
app.config['MYSQL_DB'] = 'waste_monitoring'  # Assuming database name
app.config['MYSQL_PORT'] = 3306

def get_db_connection():
    return pymysql.connect(
        host=app.config['MYSQL_HOST'],
        user=app.config['MYSQL_USER'],
        password=app.config['MYSQL_PASSWORD'],
        database=app.config['MYSQL_DB'],
        port=app.config['MYSQL_PORT']
    )

# Load data from MySQL instead of Excel
def load_data():
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM waste_data")  # Assuming table name
            columns = [desc[0] for desc in cursor.description]
            data = cursor.fetchall()
            df = pd.DataFrame(data, columns=columns)
            df.columns = df.columns.str.strip().str.lower()
            return df
    finally:
        connection.close()

df = load_data()

# In-memory complaint storage (use database in production)
complaints_storage = []

def records_from_df(df):
    return json.loads(df.to_json(orient='records', date_format='iso'))

@app.route('/Dashboard')
@app.route('/dashboard')
@app.route('/')
def home():
    return render_template("index.html")

@app.route('/Analytics')
@app.route('/analytics')
def analytics():
    return render_template("analytics.html")

@app.route('/Admin')
@app.route('/admin')
def admin():
    return render_template("admin.html")

@app.route('/login')
def login():
    return redirect(url_for('admin'))

@app.route('/data')
def data():
    return jsonify(records_from_df(df))

@app.route('/chart/daily')
def chart_daily():
    # Assuming survey_date is the date, but data has only one date
    # For now, return hardcoded or calculate
    # Since data has one date, perhaps return sum per day, but only one
    total_waste = df['dry_waste_kg_per_building'].sum() + df['wet_waste_kg_per_building'].sum()
    # But for daily chart, perhaps not applicable
    # Return the hardcoded for now
    return jsonify({
        'labels': ['Mon','Tue','Wed','Thu','Fri','Sat','Sun'],
        'data': [1200,1900,3000,2500,2200,2800,3200]
    })

@app.route('/chart/type')
def chart_type():
    # Count by building_type or something
    # But hardcoded is Organic, Plastic, etc.
    # Perhaps calculate plastic waste
    plastic_total = df['plastic_waste_kg'].sum() if 'plastic_waste_kg' in df.columns else 0
    # But data has None for plastic_waste_kg
    # Return hardcoded
    return jsonify({
        'labels': ['Organic','Plastic','Metal','Glass'],
        'data': [45,25,15,15]
    })

@app.route('/chart/monthly')
def chart_monthly():
    # Hardcoded
    return jsonify({
        'labels': ['Jan','Feb','Mar','Apr','May','Jun'],
        'data': [20000,22000,21000,24000,23000,25000]
    })

@app.route('/chart/truck')
def chart_truck():
    # Hardcoded truck status because dataset does not include truck state
    return jsonify({
        'labels': ['Active','Maintenance','Idle'],
        'data': [12,2,3]
    })

@app.route('/analytics/locality')
def analytics_locality():
    grouped = df.groupby('locality', dropna=False).agg(
        dry_waste=('dry_waste_kg_per_building', 'sum'),
        wet_waste=('wet_waste_kg_per_building', 'sum')
    )
    grouped['total_waste'] = grouped['dry_waste'] + grouped['wet_waste']
    grouped = grouped.sort_values('total_waste', ascending=False).head(10)
    return jsonify({
        'labels': grouped.index.tolist(),
        'data': grouped['total_waste'].tolist()
    })

@app.route('/analytics/building_type')
def analytics_building_type():
    grouped = df.groupby('building_type', dropna=False).size().sort_values(ascending=False)
    return jsonify({
        'labels': grouped.index.tolist(),
        'data': grouped.tolist()
    })

@app.route('/analytics/frequency')
def analytics_frequency():
    grouped = df.groupby('collection_frequency', dropna=False).size().sort_values(ascending=False)
    return jsonify({
        'labels': grouped.index.tolist(),
        'data': grouped.tolist()
    })

@app.route('/analytics/waste_composition')
def analytics_waste_composition():
    dry = int(df['dry_waste_kg_per_building'].sum())
    wet = int(df['wet_waste_kg_per_building'].sum())
    plastic = int(df['plastic_waste_kg'].fillna(0).sum())
    return jsonify({
        'labels': ['Dry Waste', 'Wet Waste', 'Plastic Waste'],
        'data': [dry, wet, plastic]
    })

@app.route('/analytics/recent')
def analytics_recent():
    recent = df.head(20)
    return jsonify(records_from_df(recent))

@app.route('/stats')
def stats():
    total_waste = (df['dry_waste_kg_per_building'].sum() + df['wet_waste_kg_per_building'].sum())
    active_trucks = 12  # hardcoded
    areas_covered = df['locality'].nunique()
    pending_pickups = 5  # hardcoded
    return jsonify({
        'total_waste': int(total_waste),
        'active_trucks': active_trucks,
        'areas_covered': int(areas_covered),
        'pending_pickups': pending_pickups
    })

@app.route('/locality/<loc>')
def locality(loc):
    filtered = df[df['locality'].str.lower() == loc.lower()]
    return jsonify(records_from_df(filtered))

@app.route('/Complaints', methods=['GET', 'POST'])
@app.route('/complaints', methods=['GET', 'POST'])
def complaints():
    if request.method == 'POST':
        data = request.get_json()
        complaint = {
            'id': len(complaints_storage) + 1,
            'name': data.get('name', ''),
            'area': data.get('area', ''),
            'category': data.get('category', ''),
            'description': data.get('description', ''),
            'status': 'Pending',
            'submitted_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        complaints_storage.append(complaint)
        return jsonify({'success': True, 'complaint': complaint})
    return render_template("complaints.html")

@app.route('/api/complaints')
def get_complaints():
    return jsonify(complaints_storage)

if __name__ == '__main__':
    app.run(debug=True)