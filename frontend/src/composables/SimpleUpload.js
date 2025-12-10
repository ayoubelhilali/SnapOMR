import { ref, computed, onUnmounted } from "vue";
import axios from "axios";

export function useSimpleUpload() {
  // --- State Variables ---
  // 'file' here represents the Student Sheet (Primary Input)
  const file = ref(null);
  const result = ref(null);
  const loading = ref(false);
  const error = ref(null);
  const isDragging = ref(false);
  const fileInput = ref(null);

  // --- NEW STATE: Sheet Configuration ---
  const sheetName = ref("");
  const saveToSheet = ref(false);

  // Camera State
  const isCameraActive = ref(false);
  const videoRef = ref(null);
  const canvasRef = ref(null);
  const stream = ref(null);

  // --- File Handling Logic (Student Sheet) ---
  const triggerFileInput = () => fileInput.value.click();

  const setFile = (selectedFile) => {
    // Validate file type
    if (
      !selectedFile.type.startsWith("image/") &&
      selectedFile.type !== "application/pdf"
    ) {
      error.value = "Unsupported format. Please upload JPG or PNG.";
      return;
    }
    file.value = selectedFile;
    result.value = null; // Reset results on new file
    error.value = null;
    isCameraActive.value = false;
  };

  const onFileChange = (e) => {
    const selected = e.target.files[0];
    if (selected) setFile(selected);
  };

  const handleDrop = (e) => {
    isDragging.value = false;
    const droppedFiles = e.dataTransfer.files;
    if (droppedFiles.length > 0) setFile(droppedFiles[0]);
  };

  const removeFile = () => {
    file.value = null;
    result.value = null;
    error.value = null;
    if (fileInput.value) fileInput.value.value = "";
    stopCamera();
  };

  // --- Camera Logic ---
  const startCamera = async () => {
    error.value = null;
    try {
      stream.value = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: "environment" },
      });
      isCameraActive.value = true;
      setTimeout(() => {
        if (videoRef.value) videoRef.value.srcObject = stream.value;
      }, 100);
    } catch (err) {
      console.error(err);
      error.value = "Could not access camera. Please check permissions.";
      isCameraActive.value = false;
    }
  };

  const stopCamera = () => {
    if (stream.value) {
      stream.value.getTracks().forEach((track) => track.stop());
      stream.value = null;
    }
    isCameraActive.value = false;
  };

  const captureImage = () => {
    if (!videoRef.value || !canvasRef.value) return;
    const video = videoRef.value;
    const canvas = canvasRef.value;
    const context = canvas.getContext("2d");

    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    context.drawImage(video, 0, 0, canvas.width, canvas.height);

    canvas.toBlob(
      (blob) => {
        if (blob) {
          const capturedFile = new File([blob], "scan_capture.jpg", {
            type: "image/jpeg",
          });
          setFile(capturedFile);
          stopCamera();
        }
      },
      "image/jpeg",
      0.95
    );
  };

  onUnmounted(() => stopCamera());

  // --- API Logic (Updated for Sheets) ---
  const uploadImage = async (correctionFile) => {
    if (!file.value) {
      error.value = "Please upload the Student Answer Sheet.";
      return;
    }
    if (!correctionFile) {
      error.value = "Please upload the Correction Key.";
      return;
    }

    loading.value = true;
    error.value = null;

    const formData = new FormData();
    // 1. Files
    formData.append("student", file.value);
    formData.append("correct", correctionFile);
    formData.append("live", "false");

    // 2. Sheet Configuration
    formData.append("save_sheet", saveToSheet.value);
    if (saveToSheet.value && sheetName.value) {
      formData.append("sheet_name", sheetName.value);
    }

    try {
      const response = await axios.post(
        "http://127.0.0.1:5000/grade",
        formData,
        {
          headers: { "Content-Type": "multipart/form-data" },
        }
      );
      result.value = response.data;
    } catch (err) {
      console.error(err);
      if (err.response && err.response.data && err.response.data.error) {
        error.value = err.response.data.error; // Show backend error
      } else {
        error.value = "Server grading failed. Is the Flask API running?";
      }
    } finally {
      loading.value = false;
    }
  };

  // --- NEW: Download Logic ---
  const downloadSheet = () => {
    if (!sheetName.value) return;
    try {
      // Trigger browser download by hitting the Flask endpoint directly
      window.location.href = `http://127.0.0.1:5000/download_sheet/${sheetName.value}`;
    } catch (e) {
      console.error(e);
      error.value = "Could not initiate download.";
    }
  };

  // --- Helpers ---
  const numberToLetter = (num) =>
    num === null || num === undefined
      ? "-"
      : String.fromCharCode(65 + parseInt(num));

  const formatAnswer = (ans) =>
    Array.isArray(ans)
      ? ans.map(numberToLetter).join(", ")
      : numberToLetter(ans);

  const isAnswerCorrect = (student, correct) => {
    if (correct === null || correct === undefined) return false;
    const sSet = new Set(Array.isArray(student) ? student : [student]);
    const cSet = new Set(Array.isArray(correct) ? correct : [correct]);
    if (sSet.size !== cSet.size) return false;
    for (let item of sSet) if (!cSet.has(item)) return false;
    return true;
  };

  const scoreColorClass = computed(() => {
    if (!result.value) return "";
    const percentage =
      (result.value.score / result.value.total_questions) * 100;
    if (percentage >= 80) return "text-emerald-600";
    if (percentage >= 50) return "text-amber-600";
    return "text-rose-600";
  });

  return {
    file,
    result,
    loading,
    error,
    isDragging,
    fileInput,
    sheetName, // <--- Exported
    saveToSheet, // <--- Exported
    downloadSheet, // <--- Exported
    isCameraActive,
    videoRef,
    canvasRef,
    triggerFileInput,
    onFileChange,
    handleDrop,
    removeFile,
    startCamera,
    stopCamera,
    captureImage,
    uploadImage,
    formatAnswer,
    isAnswerCorrect,
    scoreColorClass,
  };
}
