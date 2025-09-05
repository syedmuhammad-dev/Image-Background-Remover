# app.py
import os
from flask import Flask, render_template, request, send_file, jsonify
from werkzeug.utils import secure_filename
from rembg import remove
from rembg.session_factory import new_session
import uuid
import logging
import traceback
import requests
import time

# Set up logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'webp'}
app.config['SECRET_KEY'] = 'your-secret-key-here'

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

os.makedirs(os.path.expanduser('~/.u2net'), exist_ok=True)

def allowed_file(filename):
    if '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    return ext in app.config['ALLOWED_EXTENSIONS']

def download_model_with_retry(model_name, max_retries=3):
    """Download model with retry logic"""
    for attempt in range(max_retries):
        try:
            print(f"Downloading {model_name} model (attempt {attempt + 1})...")
            session = new_session(model_name)
            print(f"✓ {model_name} model downloaded successfully")
            return session
        except Exception as e:
            print(f"✗ Attempt {attempt + 1} failed: {str(e)}")
            if attempt < max_retries - 1:
                print("Retrying in 5 seconds...")
                time.sleep(5)
            else:
                print(f"Failed to download {model_name} after {max_retries} attempts")
                raise

try:
    print("Preparing AI models...")
    session = download_model_with_retry('u2net')
    print("Models are ready!")
except Exception as e:
    print(f"Model preparation failed: {str(e)}")
    print("The app will try to download models when needed.")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    try:
        logger.debug("Upload endpoint hit")
        
        if 'file' not in request.files:
            logger.error("No file part in request")
            return jsonify({'error': 'No file part'}), 400
        
        file = request.files['file']
        logger.debug(f"File received: {file.filename}")
        
        if file.filename == '':
            logger.error("No file selected")
            return jsonify({'error': 'No selected file'}), 400
        
        if not allowed_file(file.filename):
            logger.error(f"Invalid file type: {file.filename}")
            return jsonify({'error': 'Invalid file type. Please upload PNG, JPG, or JPEG images.'}), 400
        
        file_id = str(uuid.uuid4())
        original_filename = secure_filename(file.filename)
        original_ext = original_filename.rsplit('.', 1)[1].lower()
        
        original_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{file_id}_original.{original_ext}")
        logger.debug(f"Saving original to: {original_path}")
        
        file.save(original_path)
        
        if not os.path.exists(original_path):
            logger.error("File failed to save")
            return jsonify({'error': 'File upload failed'}), 500
            
        logger.debug("File saved successfully, starting background removal")
        
        try:
       
            max_retries = 2
            for attempt in range(max_retries):
                try:
                    
                    with open(original_path, 'rb') as f:
                        input_data = f.read()
                    
                    logger.debug("Calling rembg remove function")
                    output_data = remove(input_data)
                    
                    if not output_data or len(output_data) == 0:
                        logger.error("Background removal returned empty data")
                        raise Exception("Background removal failed - no output data")
                        
                    logger.debug("Background removal completed")
                    
                    processed_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{file_id}_processed.png")
                    with open(processed_path, 'wb') as f:
                        f.write(output_data)
                    
                    logger.debug("Processed image saved successfully")
                    
                    return jsonify({
                        'success': True,
                        'original': f"/download/original/{file_id}.{original_ext}",
                        'processed': f"/download/processed/{file_id}.png",
                        'message': 'Background removed successfully!'
                    })
                    
                except Exception as e:
                    if "HTTPSConnectionPool" in str(e) and attempt < max_retries - 1:
                        logger.warning(f"Network error during processing, retrying... (attempt {attempt + 1})")
                        time.sleep(2)  
                    else:
                        raise 
            
        except Exception as e:
            logger.error(f"Error processing image: {str(e)}")
            logger.error(traceback.format_exc())
           
            if os.path.exists(original_path):
                os.remove(original_path)
            return jsonify({'error': f'Background removal failed: {str(e)}'}), 500
        
    except Exception as e:
        logger.error(f"Unexpected error in upload: {str(e)}")
        logger.error(traceback.format_exc())
        return jsonify({'error': 'An unexpected error occurred. Please try again.'}), 500

@app.route('/download/original/<file_id>')
def download_original(file_id):
    try:
       
        file_id = file_id.split('.')[0] 
        for filename in os.listdir(app.config['UPLOAD_FOLDER']):
            if filename.startswith(file_id + '_original'):
                return send_file(
                    os.path.join(app.config['UPLOAD_FOLDER'], filename),
                    as_attachment=True,
                    download_name=f"original_{file_id}.{filename.split('.')[-1]}"
                )
        return "File not found", 404
    except Exception as e:
        logger.error(f"Error downloading original: {str(e)}")
        return "Error downloading file", 500

@app.route('/download/processed/<file_id>')
def download_processed(file_id):
    try:

        file_id = file_id.split('.')[0]  
        for filename in os.listdir(app.config['UPLOAD_FOLDER']):
            if filename.startswith(file_id + '_processed'):
                return send_file(
                    os.path.join(app.config['UPLOAD_FOLDER'], filename),
                    as_attachment=True,
                    download_name=f"no_bg_{file_id}.png"
                )
        return "File not found", 404
    except Exception as e:
        logger.error(f"Error downloading processed: {str(e)}")
        return "Error downloading file", 500

if __name__ == '__main__':
    print("Starting Background Remover Application...")
    print("Upload folder:", app.config['UPLOAD_FOLDER'])
    print("Allowed extensions:", app.config['ALLOWED_EXTENSIONS'])
    app.run(debug=True, host='0.0.0.0', port=5000)