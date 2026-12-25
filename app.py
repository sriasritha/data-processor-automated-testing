from flask import Flask, render_template, request, jsonify, session
import pandas as pd
import os, json, uuid
from datetime import datetime
from data_checks import run_all_checks

app = Flask(__name__)
app.secret_key = 'svp_secret_2024'
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# ── Home ────────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

# ── Upload & Process CSV ─────────────────────────────────────────────────────
@app.route('/upload', methods=['POST'])
def upload():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    if not file.filename.endswith('.csv'):
        return jsonify({'error': 'Only CSV files are supported'}), 400

    # Save file
    filename = f"{uuid.uuid4().hex}.csv"
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)

    try:
        df = pd.read_csv(filepath)
    except Exception as e:
        return jsonify({'error': f'Could not read CSV: {str(e)}'}), 400

    # Basic info
    info = {
        'filename'  : file.filename,
        'rows'      : int(df.shape[0]),
        'columns'   : int(df.shape[1]),
        'col_names' : df.columns.tolist(),
        'uploaded_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }

    # Summary statistics (numeric columns only)
    summary = {}
    for col in df.select_dtypes(include='number').columns:
        summary[col] = {
            'mean'  : round(float(df[col].mean()), 2),
            'min'   : round(float(df[col].min()),  2),
            'max'   : round(float(df[col].max()),  2),
            'nulls' : int(df[col].isnull().sum())
        }

    # First 10 rows as preview
    preview = df.head(10).fillna('').to_dict(orient='records')

    # Run automated tests / data quality checks
    test_results = run_all_checks(df)

    # Column null counts for chart
    null_counts = {col: int(df[col].isnull().sum()) for col in df.columns}

    # Clean up uploaded file
    os.remove(filepath)

    return jsonify({
        'info'        : info,
        'summary'     : summary,
        'preview'     : preview,
        'test_results': test_results,
        'null_counts' : null_counts
    })

# ── Results Page ─────────────────────────────────────────────────────────────
@app.route('/results')
def results():
    return render_template('results.html')

if __name__ == '__main__':
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    app.run(debug=True)
