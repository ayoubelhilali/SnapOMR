import cv2
import numpy as np
import imutils

import cv2
import numpy as np
import pytesseract # Ensure pytesseract is imported

# omr_engine.py

def extract_name_region(warped_paper, top_percentage=0.12):
    # 1. Safety Checks
    if warped_paper is None or warped_paper.size == 0:
         raise ValueError("Input image to extract_name_region is empty.")

    (h, w) = warped_paper.shape[:2]
    crop_bottom = int(h * top_percentage)

    if crop_bottom < 1:
        raise ValueError(f"Crop region too small.")

    # 2. Crop
    name_roi_bgr = warped_paper[0:crop_bottom, 0:w]

    # --- UNIFORM UPSCALE (4x4) ---
    # Do not use fx=4, fy=2. Use uniform scaling.
    name_roi_bgr = cv2.resize(name_roi_bgr, None, fx=4, fy=3, interpolation=cv2.INTER_CUBIC)

    # 3. Pre-process for Tesseract
    gray_roi = cv2.cvtColor(name_roi_bgr, cv2.COLOR_BGR2GRAY)
    # Standard thresholding
    _, thresh_roi = cv2.threshold(gray_roi, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)

    # --- EROSION IS DISABLED ---
    # kernel = np.ones((2, 2), np.uint8)
    # thresh_roi = cv2.erode(thresh_roi, kernel, iterations=1)
    # ---------------------------
    
    # 4. Background Safety Check
    num_white_pixels = cv2.countNonZero(thresh_roi)
    if thresh_roi is not None and thresh_roi.size > 0:
        total_pixels = thresh_roi.shape[0] * thresh_roi.shape[1]
        if num_white_pixels < (total_pixels / 2):
            thresh_roi = cv2.bitwise_not(thresh_roi)

    # --- IMPORTANT: SAVE DEBUG IMAGE ---
    # This saves exactly what Tesseract sees. Look at this file!
    cv2.imwrite("debug_final_tesseract_input.png", thresh_roi)
    # -----------------------------------
        
    return thresh_roi

def detect_multiple_answers(pixel_counts, bubbles_per_question=5, threshold_ratio=0.8):
    all_answers = []
    for i in range(0, len(pixel_counts), bubbles_per_question):
        group = pixel_counts[i:i + bubbles_per_question]
        max_pixels = max(group)
        current_answers = []
        
        # Noise floor check (100 pixels) to avoid detecting noise on empty rows
        if max_pixels > 100: 
            for index, count in enumerate(group):
                if count >= (max_pixels * threshold_ratio):
                    current_answers.append(index)
        
        all_answers.append(current_answers)
    return all_answers

def analyze_bubbles(warped_paper, output_dir="outputs", bubbles_per_question=5,save_debug=True):
    (h, w) = warped_paper.shape[:2]

    # Relative Tuning
    MIN_DIM, MAX_DIM = w * 0.07, w * 0.15
    MIN_AR, MAX_AR = 0.85, 1.15

    warped_gray = cv2.cvtColor(warped_paper, cv2.COLOR_BGR2GRAY)
    thresh = cv2.adaptiveThreshold(
        warped_gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV, 75, 15
    )
    
    # Save debug image
    if save_debug:
        cv2.imwrite(f"{output_dir}/2)-debug_thresh.png", thresh)

    cnts = cv2.findContours(thresh.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cnts = imutils.grab_contours(cnts)

    questionCnts = []
    for c in cnts:
        x, y, cw, ch = cv2.boundingRect(c)
        ar = cw / float(ch)
        if (MIN_AR <= ar <= MAX_AR) and (MIN_DIM <= cw <= MAX_DIM) and (MIN_DIM <= ch <= MAX_DIM):
            questionCnts.append(c)

    # 1. Sort Rows (Top to Bottom)
    questionCnts = sorted(questionCnts, key=lambda ctr: cv2.boundingRect(ctr)[1])

    pixel_results = []
    sorted_question_cnts = []
    
    # 2. Sort Columns (Left to Right)
    for i in range(0, len(questionCnts), bubbles_per_question):
        cnts_row = questionCnts[i:i + bubbles_per_question]
        cnts_row = sorted(cnts_row, key=lambda ctr: cv2.boundingRect(ctr)[0])
        sorted_question_cnts.extend(cnts_row)

        for c in cnts_row:
            mask = np.zeros(thresh.shape, dtype="uint8")
            cv2.drawContours(mask, [c], -1, 255, -1)
            mask_image = cv2.bitwise_and(thresh, thresh, mask=mask)
            total_pixels = cv2.countNonZero(mask_image)
            pixel_results.append(total_pixels)

    # Determine Answers
    answers = detect_multiple_answers(pixel_results, bubbles_per_question)

    # Draw Results
    if save_debug:
        debug_img = warped_paper.copy()
        for q_idx, marked_indices in enumerate(answers):
            start = q_idx * bubbles_per_question
            for i in range(bubbles_per_question):
                if start + i < len(sorted_question_cnts):
                    c = sorted_question_cnts[start + i]
                    color = (0, 255, 0) if i in marked_indices else (0, 0, 255)
                    cv2.drawContours(debug_img, [c], -1, color, 3)

        cv2.imwrite(f"{output_dir}/3)-debug_graded.png", debug_img)

    return pixel_results, answers