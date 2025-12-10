import cv2
import os
from omr_engine import pre_process_image, find_document_contour, four_point_transform, analyze_bubbles

# --- CONFIG ---
INPUT_PATH = "uploads/correct.png"
OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def process_exam():
    try:
        # 1. Pre-process
        data = pre_process_image(INPUT_PATH)
        
        # 2. Find Paper
        doc_contour = find_document_contour(data["edged"])
        if doc_contour is None:
            print("❌ Error: No paper found.")
            return

        # 3. Transform
        print("🔄 Applying Perspective Transform...")
        original_pts = doc_contour.reshape(4, 2) * data["ratio"]
        warped_paper = four_point_transform(data["orig"], original_pts)
        cv2.imwrite(f"{OUTPUT_DIR}/1)-warped_paper.png", warped_paper)

        # 4. Analyze
        print("🔍 Analyzing bubbles...")
        pixel_counts, answers = analyze_bubbles(warped_paper, output_dir=OUTPUT_DIR)

        # 5. Print Results
        print("\n📝 Detected Answers:")
        letter_map = {0: "A", 1: "B", 2: "C", 3: "D", 4: "E"}
        for i, ans_indices in enumerate(answers):
            ans_str = ", ".join([letter_map[idx] for idx in ans_indices]) if ans_indices else "No Answer"
            print(f"Question {i+1}: {ans_str}")

        print(f"\n✅ Done. Check '{OUTPUT_DIR}' for images.")

    except Exception as e:
        print(f"CRITICAL ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    process_exam()