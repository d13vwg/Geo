
from flask import Flask, render_template_string, request, redirect, url_for, send_file
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import io

app = Flask(__name__)
borehole_data = []
project_info = {}

template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Borehole Log Entry</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body class="bg-light">
<div class="container mt-4">
    <h2 class="text-center mb-4">Geotechnical Borehole Log</h2>
    <form method="post" action="{{ url_for('submit_info') }}">
        <h5>Project Information</h5>
        <div class="row">
            <div class="col-md-4 mb-3"><input type="text" class="form-control" name="client" placeholder="Client" required></div>
            <div class="col-md-4 mb-3"><input type="text" class="form-control" name="job_no" placeholder="Job Number" required></div>
            <div class="col-md-4 mb-3"><input type="text" class="form-control" name="borehole_no" placeholder="Borehole Number" required></div>
        </div>
        <div class="row">
            <div class="col-md-4 mb-3"><input type="date" class="form-control" name="date" required></div>
            <div class="col-md-4 mb-3"><input type="text" class="form-control" name="drill_model" placeholder="Drill Model" required></div>
            <div class="col-md-4 mb-3"><input type="text" class="form-control" name="location" placeholder="Location" required></div>
        </div>
        <div class="row">
            <div class="col-md-6 mb-3"><input type="text" class="form-control" name="logged_by" placeholder="Logged By" required></div>
            <div class="col-md-6 mb-3"><input type="text" class="form-control" name="checked_by" placeholder="Checked By" required></div>
        </div>
        <button type="submit" class="btn btn-secondary w-100">Save Project Info</button>
    </form>

    <hr class="my-4">

    <form method="post" action="{{ url_for('submit_entry') }}">
        <h5>Core Log Entry</h5>
        <div class="row">
            <div class="col-md-3 mb-3"><input type="number" step="0.01" class="form-control" name="from_depth" placeholder="From Depth (m)" required></div>
            <div class="col-md-3 mb-3"><input type="number" step="0.01" class="form-control" name="to_depth" placeholder="To Depth (m)" required></div>
            <div class="col-md-3 mb-3"><input type="number" step="0.01" class="form-control" name="recovery" placeholder="Core Recovery (%)" required></div>
            <div class="col-md-3 mb-3"><input type="text" class="form-control" name="material" placeholder="Material Description" required></div>
        </div>
        <div class="mb-3"><textarea class="form-control" name="notes" placeholder="Additional Notes" rows="2"></textarea></div>
        <button type="submit" class="btn btn-primary w-100">Add Entry</button>
    </form>

    <hr class="my-4">

    <h4 class="text-center">Log Preview</h4>
    <table class="table table-bordered table-striped mt-3">
        <thead class="table-dark">
            <tr>
                <th>From (m)</th>
                <th>To (m)</th>
                <th>Recovery (%)</th>
                <th>Material</th>
                <th>Notes</th>
            </tr>
        </thead>
        <tbody>
            {% for entry in data %}
            <tr>
                <td>{{ entry['from_depth'] }}</td>
                <td>{{ entry['to_depth'] }}</td>
                <td>{{ entry['recovery'] }}</td>
                <td>{{ entry['material'] }}</td>
                <td>{{ entry['notes'] }}</td>
            </tr>
            {% endfor %}
        </tbody>
    </table>

    <form method="get" action="{{ url_for('download_pdf') }}">
        <button type="submit" class="btn btn-success w-100 mt-3">Download PDF Report</button>
    </form>
</div>
</body>
</html>
"""

@app.route('/', methods=['GET'])
def index():
    return render_template_string(template, data=borehole_data)

@app.route('/submit_info', methods=['POST'])
def submit_info():
    global project_info
    project_info = {
        'client': request.form['client'],
        'job_no': request.form['job_no'],
        'borehole_no': request.form['borehole_no'],
        'date': request.form['date'],
        'drill_model': request.form['drill_model'],
        'location': request.form['location'],
        'logged_by': request.form['logged_by'],
        'checked_by': request.form['checked_by']
    }
    return redirect(url_for('index'))

@app.route('/submit_entry', methods=['POST'])
def submit_entry():
    entry = {
        'from_depth': request.form['from_depth'],
        'to_depth': request.form['to_depth'],
        'recovery': request.form['recovery'],
        'material': request.form['material'],
        'notes': request.form['notes']
    }
    borehole_data.append(entry)
    return redirect(url_for('index'))

@app.route('/download_pdf', methods=['GET'])
def download_pdf():
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    y = height - 40

    c.setFont("Helvetica-Bold", 14)
    c.drawString(30, y, "Geotechnical Borehole Log Report")
    y -= 30

    c.setFont("Helvetica", 10)
    for key, value in project_info.items():
        c.drawString(30, y, f"{key.replace('_', ' ').title()}: {value}")
        y -= 15

    y -= 10
    c.setFont("Helvetica-Bold", 12)
    c.drawString(30, y, "Core Log Entries")
    y -= 20

    c.setFont("Helvetica", 10)
    for entry in borehole_data:
        line = f"From: {entry['from_depth']}m, To: {entry['to_depth']}m, Recovery: {entry['recovery']}%, Material: {entry['material']}, Notes: {entry['notes']}"
        c.drawString(30, y, line)
        y -= 15
        if y < 50:
            c.showPage()
            y = height - 40

    c.save()
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name="borehole_log_report.pdf", mimetype='application/pdf')

if __name__ == '__main__':
    app.run(debug=True)
