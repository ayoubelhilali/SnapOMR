<script setup>
import { ref } from 'vue';
import {
  UploadCloud, FileText, X, CheckCircle2, AlertCircle, Loader2,
  GraduationCap, ListChecks, Search, ArrowRight, Camera, RotateCcw,
  Key, FileCheck, Download
} from "lucide-vue-next";

import { useSimpleUpload } from "../composables/SimpleUpload.js";

const {
  file: studentFile,
  result, loading, error, isDragging, fileInput,
  isCameraActive, videoRef, canvasRef,
  sheetName, saveToSheet, downloadSheet,
  triggerFileInput, onFileChange, handleDrop, removeFile,
  startCamera, stopCamera, captureImage, uploadImage,
  formatAnswer, isAnswerCorrect, scoreColorClass
} = useSimpleUpload();

// Local logic for Correction Key
const correctFile = ref(null);
const isDraggingCorrect = ref(false);
const correctInput = ref(null);

const triggerCorrectInput = () => correctInput.value.click();
const onCorrectFileChange = (e) => { if (e.target.files.length) correctFile.value = e.target.files[0]; };
const handleCorrectDrop = (e) => { isDraggingCorrect.value = false; if (e.dataTransfer.files.length) correctFile.value = e.dataTransfer.files[0]; };
const removeCorrectFile = () => { correctFile.value = null; if (correctInput.value) correctInput.value.value = ''; };

const handleGradeExam = () => {
  if (studentFile.value && correctFile.value) {
    uploadImage(correctFile.value);
  }
};
</script>

<template>
  <div class="panel-card">
    
    <div v-if="!result" class="input-section">
      <div v-if="error" class="error-toast mb-4">
        <AlertCircle :size="18" />
        <span>{{ error }}</span>
      </div>

      <div v-if="isCameraActive" class="camera-wrapper">
         <video ref="videoRef" autoplay playsinline class="camera-feed"></video>
         <canvas ref="canvasRef" class="hidden"></canvas>
         <div class="camera-overlay">
            <button @click="stopCamera" class="btn-circle secondary" title="Close"><X :size="24"/></button>
            <button @click="captureImage" class="btn-shutter"><div class="shutter-inner"></div></button>
         </div>
      </div>

      <div v-else>
        
        <div class="upload-grid">
           <div class="upload-col">
              <div class="col-header">
                <div class="icon-box key-icon"><Key :size="16" /></div>
                <h4>Correction Key</h4>
              </div>
              <div 
                class="dropzone" 
                :class="{ 'active': isDraggingCorrect, 'has-file': correctFile }" 
                @drop.prevent="handleCorrectDrop" 
                @dragover.prevent="isDraggingCorrect=true" 
                @dragleave.prevent="isDraggingCorrect=false"
                @click="!correctFile ? triggerCorrectInput() : null"
              >
                 <input ref="correctInput" type="file" class="hidden" @change="onCorrectFileChange" accept="image/*"/>
                 
                 <div v-if="!correctFile" class="dropzone-content">
                    <div class="upload-icon-circle"><FileCheck :size="24"/></div>
                    <p>Click or Drag Key</p>
                 </div>
                 
                 <div v-else class="file-selected">
                    <div class="file-info">
                       <FileCheck :size="20" class="text-emerald-500"/>
                       <span class="filename">{{ correctFile.name }}</span>
                    </div>
                    <button @click.stop="removeCorrectFile" class="btn-remove"><X :size="14"/></button>
                 </div>
              </div>
           </div>

           <div class="upload-col">
              <div class="col-header">
                <div class="icon-box student-icon"><FileText :size="16" /></div>
                <h4>Student Sheet</h4>
              </div>
              <div 
                class="dropzone" 
                :class="{ 'active': isDragging, 'has-file': studentFile }" 
                @drop.prevent="handleDrop" 
                @dragover.prevent="isDragging=true" 
                @dragleave.prevent="isDragging=false"
              >
                 <input ref="fileInput" type="file" class="hidden" @change="onFileChange" accept="image/*"/>
                 
                 <div v-if="!studentFile" class="dropzone-content">
                    <div class="split-actions">
                       <div class="action-half" @click="triggerFileInput">
                          <UploadCloud :size="24"/> <span>Upload</span>
                       </div>
                       <div class="divider-vertical"></div>
                       <div class="action-half" @click="startCamera">
                          <Camera :size="24"/> <span>Scan</span>
                       </div>
                    </div>
                 </div>
                 
                 <div v-else class="file-selected">
                    <div class="file-info">
                       <FileText :size="20" class="text-indigo-500"/>
                       <span class="filename">{{ studentFile.name }}</span>
                    </div>
                    <button @click.stop="removeFile" class="btn-remove"><X :size="14"/></button>
                 </div>
              </div>
           </div>
        </div>

        <div class="settings-bar">
          <div class="setting-toggle">
             <input type="checkbox" id="saveSheet" v-model="saveToSheet">
             <label for="saveSheet">Save to Class Report</label>
          </div>
          
          <div v-if="saveToSheet" class="setting-input-wrapper">
             <input 
                 v-model="sheetName" 
                 type="text" 
                 placeholder="Class Name (e.g. Exam_A)" 
                 class="sheet-input"
             />
          </div>
        </div>

        <div class="grade-action-area">
          <button 
            @click="handleGradeExam" 
            :disabled="loading || !studentFile || !correctFile" 
            class="btn-primary full-width"
          >
            <Loader2 v-if="loading" class="animate-spin" :size="20" />
            <span v-else>Grade Exam</span>
            <ArrowRight v-if="!loading" :size="18" />
          </button>
        </div>
      </div>
    </div>

    <div v-else class="results-dashboard">
      <div class="dashboard-header">
        <div class="student-info">
          <div class="avatar-placeholder">{{ result.student_name ? result.student_name.charAt(0).toUpperCase() : '?' }}</div>
          <div>
            <h2 class="student-name">{{ result.student_name }}</h2>
            <div class="status-wrapper">
               <span 
                 class="status-badge" 
                 :class="result.status === 'Approved' ? 'status-green' : 'status-red'"
               >
                 {{ result.status }}
               </span>
            </div>
          </div>
        </div>
        
        <div class="header-actions">
           <button v-if="saveToSheet && sheetName" @click="downloadSheet" class="btn-secondary">
              <Download :size="16" /> <span>Download Sheet</span>
           </button>
           <button @click="removeFile" class="btn-primary small">
              <RotateCcw :size="16" /> <span>Next</span>
           </button>
        </div>
      </div>

      <div class="stats-grid">
         <div class="stat-card">
            <div class="stat-icon bg-indigo-50 text-indigo-600"><GraduationCap :size="24" /></div>
            <div>
               <div class="stat-label">Score</div>
               <div class="stat-val" :class="scoreColorClass">{{ result.display_score }}</div>
            </div>
         </div>
         <div class="stat-card">
            <div class="stat-icon bg-blue-50 text-blue-600"><CheckCircle2 :size="24" /></div>
            <div>
               <div class="stat-label">Correct</div>
               <div class="stat-val text-gray-800">{{ result.score }} / {{ result.total_questions }}</div>
            </div>
         </div>
      </div>
      
      <div class="details-split">
         <div class="answer-section">
             <div class="section-title"><ListChecks :size="16"/> Answer Breakdown</div>
             <div class="answers-grid">
                <div 
                  v-for="(ans, idx) in result.student_answers" :key="idx" 
                  class="answer-pill" 
                  :class="isAnswerCorrect(ans, result.correct_answers[idx]) ? 'pill-correct' : 'pill-incorrect'"
                >
                   <span class="q-idx">{{ idx+1 }}</span>
                   <span class="q-ans">{{ formatAnswer(ans) }}</span>
                </div>
             </div>
         </div>
         <div class="image-section">
            <div class="section-title"><Search :size="16"/> Scan Preview</div>
            <div class="img-container">
               <img v-if="result.image_url" :src="result.image_url" />
            </div>
         </div>
      </div>
    </div>

  </div>
</template>

<style scoped>
/* --- CONTAINER --- */
.panel-card {
  background: white;
  border-radius: 16px;
  box-shadow: 0 4px 20px -2px rgba(0,0,0,0.1);
  padding: 24px;
  max-width: 850px;
  margin: 0 auto;
  font-family: 'Inter', sans-serif;
  color: #1f2937;
}

/* --- GRID LAYOUT --- */
.upload-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  margin-bottom: 20px;
}

@media (max-width: 640px) {
  .upload-grid { grid-template-columns: 1fr; }
}

.col-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
}

.col-header h4 {
  font-size: 0.95rem;
  font-weight: 600;
  color: #374151;
  margin: 0;
}

.icon-box {
  width: 28px; height: 28px;
  border-radius: 6px;
  display: flex; align-items: center; justify-content: center;
}
.key-icon { background: #ECFDF5; color: #059669; }
.student-icon { background: #EEF2FF; color: #4F46E5; }

/* --- DROPZONES --- */
.dropzone {
  border: 2px dashed #E5E7EB;
  border-radius: 12px;
  height: 140px;
  background: #F9FAFB;
  transition: all 0.2s;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  position: relative;
}

.dropzone:hover { border-color: #9CA3AF; }
.dropzone.active { border-color: #4F46E5; background: #EEF2FF; }
.dropzone.has-file { border-style: solid; border-color: #E5E7EB; background: white; }

.dropzone-content {
  text-align: center;
  color: #6B7280;
  font-size: 0.9rem;
}

/* Split Actions for Student Upload */
.split-actions {
  display: flex;
  align-items: center;
  gap: 15px;
}

.action-half {
  display: flex; flex-direction: column; align-items: center; gap: 5px;
  padding: 10px;
  border-radius: 8px;
}
.action-half:hover { background: #e0e7ff; color: #4338ca; }

.divider-vertical { width: 1px; height: 40px; background: #D1D5DB; }

/* File Selected State */
.file-selected {
  width: 100%; padding: 0 15px;
  display: flex; justify-content: space-between; align-items: center;
}

.file-info {
  display: flex; align-items: center; gap: 10px;
  overflow: hidden;
}

.filename {
  font-size: 0.85rem; font-weight: 500;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 150px;
}

.btn-remove {
  width: 24px; height: 24px; border-radius: 50%; border: 1px solid #E5E7EB;
  background: white; color: #EF4444; cursor: pointer;
  display: flex; align-items: center; justify-content: center;
}
.btn-remove:hover { background: #FEF2F2; border-color: #FECACA; }

/* --- SETTINGS BAR --- */
.settings-bar {
  background: #F3F4F6;
  border: 1px solid #E5E7EB;
  border-radius: 8px;
  padding: 12px 16px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  gap: 15px;
}

.setting-toggle {
  display: flex; align-items: center; gap: 10px;
  font-size: 0.9rem; font-weight: 500; color: #374151;
  cursor: pointer;
}

.setting-toggle input { width: 16px; height: 16px; accent-color: #4F46E5; cursor: pointer; }
.setting-toggle label { cursor: pointer; }

.setting-input-wrapper { flex: 1; }
.sheet-input {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid #D1D5DB;
  border-radius: 6px;
  font-size: 0.9rem;
  outline: none;
}
.sheet-input:focus { border-color: #4F46E5; box-shadow: 0 0 0 2px rgba(79, 70, 229, 0.1); }

/* --- BUTTONS --- */
.btn-primary {
  background: #4F46E5; color: white;
  border: none; border-radius: 8px; padding: 12px 24px;
  font-weight: 600; cursor: pointer;
  display: flex; align-items: center; justify-content: center; gap: 8px;
  width: 100%; transition: background 0.2s;
}
.btn-primary:hover:not(:disabled) { background: #4338CA; }
.btn-primary:disabled { opacity: 0.6; cursor: not-allowed; }

.btn-primary.small { width: auto; padding: 8px 16px; font-size: 0.9rem; }

.btn-secondary {
  background: white; border: 1px solid #D1D5DB; color: #374151;
  padding: 8px 16px; border-radius: 8px; font-weight: 500;
  display: flex; align-items: center; gap: 8px; cursor: pointer; font-size: 0.9rem;
}
.btn-secondary:hover { background: #F9FAFB; border-color: #9CA3AF; }

/* --- DASHBOARD --- */
.dashboard-header {
  display: flex; justify-content: space-between; align-items: center;
  margin-bottom: 24px; padding-bottom: 16px; border-bottom: 1px solid #F3F4F6;
}

.student-info { display: flex; align-items: center; gap: 16px; }

.avatar-placeholder {
  width: 48px; height: 48px; background: #EEF2FF; color: #4F46E5;
  border-radius: 12px; display: flex; align-items: center; justify-content: center;
  font-size: 1.5rem; font-weight: 700;
}

.student-name { font-size: 1.25rem; font-weight: 700; color: #111827; margin: 0; line-height: 1.2; }

.status-badge {
  font-size: 0.75rem; font-weight: 600; padding: 2px 8px; border-radius: 12px;
  text-transform: uppercase;
}
.status-green { background: #ECFDF5; color: #059669; }
.status-red { background: #FEF2F2; color: #DC2626; }

.header-actions { display: flex; gap: 10px; }

/* Stats */
.stats-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 24px; }
.stat-card {
  background: #F9FAFB; padding: 16px; border-radius: 12px;
  display: flex; align-items: center; gap: 16px;
}
.stat-icon {
  width: 40px; height: 40px; border-radius: 8px;
  display: flex; align-items: center; justify-content: center;
}
.stat-label { font-size: 0.8rem; color: #6B7280; font-weight: 600; text-transform: uppercase; }
.stat-val { font-size: 1.5rem; font-weight: 700; line-height: 1; }

/* Details */
.details-split { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
@media (max-width: 768px) { .details-split { grid-template-columns: 1fr; } }

.section-title {
  display: flex; align-items: center; gap: 8px;
  font-size: 0.9rem; font-weight: 600; color: #4B5563; margin-bottom: 12px;
}

.answer-section { max-height: 350px; overflow-y: auto; }
.answers-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(60px, 1fr)); gap: 8px; }

.answer-pill {
  padding: 6px; border-radius: 6px; text-align: center;
  border: 1px solid transparent; display: flex; flex-direction: column;
}
.pill-correct { background: #ECFDF5; border-color: #A7F3D0; }
.pill-correct .q-ans { color: #059669; font-weight: 700; }

.pill-incorrect { background: #FEF2F2; border-color: #FECACA; }
.pill-incorrect .q-ans { color: #DC2626; font-weight: 700; }

.q-idx { font-size: 0.7rem; color: #6B7280; }

.img-container {
  border-radius: 8px; overflow: hidden; border: 1px solid #E5E7EB;
}
.img-container img { width: 100%; display: block; }

/* Camera */
.camera-wrapper { position: relative; border-radius: 12px; overflow: hidden; background: black; }
.camera-feed { width: 100%; display: block; }
.camera-overlay {
  position: absolute; bottom: 20px; width: 100%;
  display: flex; justify-content: center; gap: 20px;
}
.btn-circle {
  width: 40px; height: 40px; border-radius: 50%; border: none;
  background: rgba(255,255,255,0.2); color: white; cursor: pointer;
  display: flex; align-items: center; justify-content: center;
}
.btn-shutter {
  width: 60px; height: 60px; border-radius: 50%; border: 3px solid white;
  background: transparent; padding: 3px; cursor: pointer;
}
.shutter-inner { width: 100%; height: 100%; background: white; border-radius: 50%; }

.error-toast {
  background: #FEF2F2; border: 1px solid #FECACA; color: #991B1B;
  padding: 10px; border-radius: 8px; display: flex; align-items: center; gap: 10px; font-size: 0.9rem;
}
</style>