from flask import Flask, render_template, request, jsonify
import os
import requests
import base64

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/submit', methods=['POST'])
def submit_form():
    try:
        # Handle multipart form data (for file uploads)
        form_data = {}
        
        # Get all form fields
        for key in request.form:
            values = request.form.getlist(key)
            if len(values) == 1:
                form_data[key] = values[0]
            else:
                form_data[key] = values
        
        # Handle file upload
        if 'photo' in request.files:
            photo = request.files['photo']
            if photo and photo.filename:
                # Read the file and encode as base64
                photo_data = photo.read()
                photo_base64 = base64.b64encode(photo_data).decode('utf-8')
                
                # Add to form data
                form_data['photo_base64'] = photo_base64
                form_data['photo_filename'] = photo.filename
                form_data['photo_mimetype'] = photo.mimetype
                
                print(f"Photo uploaded: {photo.filename}, size: {len(photo_data)} bytes")
                print(f"Base64 length: {len(photo_base64)}")
                print("Photo data added to form_data")
        
        print("Received form data keys:", list(form_data.keys()))
        print("Request files keys:", list(request.files.keys()))
        print("Content type:", request.content_type)
        
        # Check if photo data is in payload before sending
        if 'photo_base64' in form_data:
            print("✓ Photo base64 data is in the payload")
            print(f"Photo filename: {form_data.get('photo_filename', 'N/A')}")
        else:
            print("✗ No photo base64 data in the payload")
        
        # Send data to webhook
        webhook_url = "https://n8n.eoscloudconsulting.com/webhook/2c9fb8a2-8384-463d-8120-dd1495eed953"
        response = requests.post(webhook_url, json=form_data, timeout=30)  # Increased timeout for larger payload
        
        if response.status_code == 200:
            return jsonify({"status": "success", "message": "Form submitted successfully"})
        else:
            print(f"Webhook failed with status {response.status_code}: {response.text}")
            return jsonify({"status": "error", "message": "Failed to submit form"}), 500
            
    except requests.exceptions.RequestException as e:
        print(f"Webhook request failed: {e}")
        return jsonify({"status": "error", "message": "Failed to submit form"}), 500
    except Exception as e:
        print(f"Form submission error: {e}")
        return jsonify({"status": "error", "message": "Internal server error"}), 500

if __name__ == '__main__':
    # Create directories if they don't exist
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static/css', exist_ok=True)
    app.run(debug=True)