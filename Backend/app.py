from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
import re
import cv2
import numpy as np
import uuid
import pytesseract
import csv
from datetime import datetime 

# --- TESSERACT CONFIGURATION ---
# If on Windows, uncomment and set your path:
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
# -------------------------------

from omr_engine import pre_process_image, find_document_contour, four_point_transform, analyze_bubbles, extract_name_region

app = Flask(__name__, static_folder='static', static_url_path='/static')
CORS(app)

# --- CONFIG ---
UPLOAD_FOLDER = 'uploads'
STATIC_FOLDER = 'static/graded'
SHEETS_FOLDER = 'sheets'

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(STATIC_FOLDER, exist_ok=True)
os.makedirs(SHEETS_FOLDER, exist_ok=True)

# --- HELPER: SAVE TO CSV ---
def save_to_csv(sheet_name, student_name, score_20, status):
    # Ensure safe filename
    filename = secure_filename(sheet_name) + ".csv"
    filepath = os.path.join(SHEETS_FOLDER, filename)
    
    file_exists = os.path.isfile(filepath)
    
    try:
        with open(filepath, mode='a', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            # Write Header if new file
            if not file_exists:
                writer.writerow(["Timestamp", "Student Name", "Score (/20)", "Status"])
            
            # Write Data
            writer.writerow([
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                student_name,
                f"{score_20:.2f}",
                status
            ])
        return True
    except Exception as e:
        print(f"Error writing to CSV: {e}")
        return False

# --- HELPER: OMR PIPELINE ---
def process_image_pipeline(image_path, save_debug=False, debug_filename="debug.png"):
    """
    Helper function to run the full OMR pipeline, including Name OCR.
    """
    # 1. Pre-process
    data = pre_process_image(image_path)
    
    # 2. Find Paper
    doc_contour = find_document_contour(data["edged"])
    if doc_contour is None:
        raise ValueError("Could not find exam paper contours.")

    # 3. Transform
    original_pts = doc_contour.reshape(4, 2) * data["ratio"]
    warped_paper = four_point_transform(data["orig"], original_pts)

    # --- OCR Name Extraction ---
    extracted_name = "Unknown"
    try:
        name_roi = extract_name_region(warped_paper, top_percentage=0.08)
        custom_config = r'--oem 3 --psm 7 -c tessedit_char_whitelist=abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ '
        raw_text = pytesseract.image_to_string(name_roi, config=custom_config)
        
        # Clean up text
        cleaned_text = re.sub(r"^nom\s*comptet[\s:]*", "", raw_text, flags=re.IGNORECASE)
        cleaned_text = re.sub(r"^nom\s*complet[\s:]*", "", cleaned_text, flags=re.IGNORECASE)        
        cleaned_text = re.sub(r"([A-Z]{2,})([a-z])", r"\1 \2", cleaned_text)
        cleaned_text = cleaned_text.replace("|", "").replace("_", "").strip()
        
        if cleaned_text and len(cleaned_text) > 2:
            extracted_name = cleaned_text
        else:
             extracted_name = "Not detected"
             
    except Exception as e:
        print(f"⚠️ OCR Warning: Could not extract name. Error: {e}")
        extracted_name = "OCR Error"

    # 4. Analyze Bubbles
    pixel_counts, detected_answers = analyze_bubbles(
        warped_paper, 
        output_dir=STATIC_FOLDER, 
        save_debug=save_debug
    )
    
    # 5. Rename output file if we saved it
    if save_debug:
        default_output = os.path.join(STATIC_FOLDER, "3)-debug_graded.png")
        target_output = os.path.join(STATIC_FOLDER, debug_filename)
        if os.path.exists(default_output):
            if os.path.exists(target_output):
                os.remove(target_output)
            os.rename(default_output, target_output)

    return detected_answers, extracted_name

# --- ENDPOINT: GRADE ---
@app.route('/grade', methods=['POST'])
def grade_exam():
    # 1. Validation
    if 'student' not in request.files or 'correct' not in request.files:
        return jsonify({"error": "Missing files. Please upload both Student Sheet and Correction Key."}), 400

    file_student = request.files['student']
    file_correct = request.files['correct']
    
    # Get Settings
    save_sheet = request.form.get('save_sheet') == 'true'
    sheet_name = request.form.get('sheet_name', '')
    is_live = request.form.get('live') == 'true'
    save_debug = not is_live
    
    try:
        # --- A. SAVE CORRECTION KEY ---
        correct_ext = os.path.splitext(file_correct.filename)[1]
        correct_filename = f"correct{correct_ext}"
        correct_path = os.path.join(UPLOAD_FOLDER, correct_filename)
        file_correct.save(correct_path)

        # --- B. SAVE STUDENT SHEET ---
        student_filename = secure_filename(file_student.filename)
        student_path = os.path.join(UPLOAD_FOLDER, student_filename)
        file_student.save(student_path)

        # --- PROCESS CORRECTION KEY ---
        print(f"🔑 Processing Correction Key: {correct_filename}")
        correct_answers, _ = process_image_pipeline(correct_path, save_debug=False)
        
        if not correct_answers:
             raise ValueError("Could not detect any bubbles in the Correction Key.")

        # --- PROCESS STUDENT SHEET ---
        print(f"📝 Processing Student Sheet: {student_filename}")
        output_filename = f"graded_{student_filename}"
        
        student_answers, student_name = process_image_pipeline(
            student_path, 
            save_debug=save_debug, 
            debug_filename=output_filename
        )

        # --- SMART NAME FALLBACK ---
        if student_name in ["Not detected", "Unknown", "OCR Error"]:
            clean_name = os.path.splitext(student_filename)[0]
            clean_name = clean_name.replace("_", " ").replace("-", " ")
            student_name = clean_name.title()

        # --- CALCULATE SCORE ---
        score = 0
        total_questions = len(correct_answers)
        
        for i in range(total_questions):
            if i < len(student_answers):
                if set(student_answers[i]) == set(correct_answers[i]):
                    score += 1

        score_20 = (score / total_questions) * 20 if total_questions > 0 else 0
        display_score = f"{int(score_20)}/20"
        
        # --- DETERMINE STATUS ---
        status = "Approved" if score_20 >= 10 else "Failed"

        # --- SAVE TO SHEET (CSV) IF REQUESTED ---
        if save_sheet and sheet_name:
            save_to_csv(sheet_name, student_name, score_20, status)

        # --- IMAGE URL ---
        image_url = None
        if save_debug:
            image_url = f"http://127.0.0.1:5000/static/graded/{output_filename}"

        # --- CLEANUP ---
        if os.path.exists(correct_path):
            os.remove(correct_path)
            
        if is_live and os.path.exists(student_path): 
            os.remove(student_path)

        return jsonify({
            "student_name": student_name,
            "score": score,
            "score_20": score_20,
            "status": status, # Return status to frontend
            "display_score": display_score,
            "total_questions": total_questions,
            "student_answers": student_answers,
            "correct_answers": correct_answers,
            "image_url": image_url
        })

    except Exception as e:
        print(f"❌ Server Error: {e}")
        # Cleanup on error
        if 'correct_path' in locals() and os.path.exists(correct_path): os.remove(correct_path)
        return jsonify({"error": str(e)}), 500

# --- ENDPOINT: DOWNLOAD SHEET ---
@app.route('/download_sheet/<filename>', methods=['GET'])
def download_sheet(filename):
    # Ensure we look for the secure filename version
    clean_name = secure_filename(filename) + ".csv"
    filepath = os.path.join(SHEETS_FOLDER, clean_name)
    
    if os.path.exists(filepath):
        return send_file(filepath, as_attachment=True)
    else:
        return jsonify({"error": "Sheet not found"}), 404

if __name__ == '__main__':
    app.run(debug=True, port=5000)