<script setup>
import SimpleUpload from "./components/SimpleUpload.vue";
import { Camera, Heart } from "lucide-vue-next";
import "./style.css"; // Import the new light theme styles
</script>

<template>
  <div class="app-wrapper">
    <div class="mesh-background"></div>

    <div class="app-container">
      <header class="header-modern">
        <div class="brand-pill">
          <div class="logo-icon-wrapper">
            <img
              class="logo-icon"
              src="./assets/images/logo-sm.png"
              alt="SnapOMR Logo"
              width="27"
              height="27"
            />
          </div>
          <span class="brand-name">SnapOMR</span>
          <span class="version-badge">v1.0</span>
        </div>

        <h1 class="main-title">
          Smart <span class="text-gradient">Exam Grading</span>
        </h1>
        <p class="subtitle">
          Upload your scanned answer sheets and get instant, accurate results
          powered by computer vision.
        </p>
      </header>

      <main class="main-stage">
        <SimpleUpload />
      </main>

      <footer class="app-footer">
        <div class="footer-text">
          <img
            src="./assets/images/snapOMR_logo.png"
            alt="logo"
          />
        </div>
      </footer>
    </div>
  </div>
</template>

<style scoped>
.app-wrapper {
  min-height: 100vh;
  position: relative;
  overflow-x: hidden;
}

.mesh-background {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: radial-gradient(
      circle at 15% 50%,
      rgba(79, 70, 229, 0.08),
      transparent 25%
    ),
    radial-gradient(
      circle at 85% 30%,
      rgba(139, 92, 246, 0.08),
      transparent 25%
    );
  z-index: 0;
  pointer-events: none;
}

.app-container {
  max-width: 1000px;
  margin: 0 auto;
  padding: 60px 24px;
  position: relative;
  z-index: 10;
  display: flex;
  flex-direction: column;
  align-items: center;
}

/* Header Styles */
.header-modern {
  text-align: center;
  margin-bottom: 48px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 24px;
}

.brand-pill {
  display: inline-flex;
  align-items: center;
  gap: 12px;
  background: var(--surface);
  border: 1px solid var(--border);
  padding: 6px 16px 6px 6px;
  border-radius: 100px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.03);
  transition: all 0.6s ease;
}
.logo-icon{
  transition: transform 0.6s ease;
}
.brand-pill:hover .logo-icon{
  transform: rotate(90deg);
}
.brand-pill:hover {
  background: #f0f0ff;
  border: 1px solid var(--primary);
}

.logo-icon-wrapper {
  background: linear-gradient(135deg, var(--primary) 0%, #6366f1 100%);
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  box-shadow: 0 4px 10px rgba(79, 70, 229, 0.2);
}

.brand-name {
  font-weight: 700;
  letter-spacing: -0.01em;
  font-size: 15px;
  color: var(--text-main);
}

.version-badge {
  background: var(--bg-app);
  font-size: 10px;
  padding: 2px 8px;
  border-radius: 6px;
  font-weight: 700;
  color: var(--text-muted);
  border: 1px solid var(--border);
}

.main-title {
  font-size: 48px;
  font-weight: 800;
  line-height: 1.1;
  letter-spacing: -0.03em;
  margin: 0;
  color: var(--text-main);
}

.subtitle {
  font-size: 18px;
  color: var(--text-muted);
  max-width: 540px;
  line-height: 1.6;
  margin: 0;
}

.main-stage {
  width: 100%;
}

.app-footer {
  display: flex;            /* keep items in a row */
  flex-direction: row;      /* explicit row */
  align-items: center;      /* vertical center */
  justify-content: center;  /* center horizontally (change to space-between or flex-start if needed) */
  gap: 8px;                 /* spacing between items */
  width: 100%;
  margin-top: 24px;
}

/* make the text part a small flex row so the img lines up nicely */
.footer-text {
  display: flex;
  align-items: center;
  margin: 0;                /* remove p default margins */
}

/* ensure the logo is small and won't force wrapping */
.app-footer img {
  width: 120px;
  height: 120px;
  display: inline-block;
  object-fit: contain;
}


.inline-heart {
  color: #fb7185;
  vertical-align: middle;
  margin: 0 2px;
}
.divider {
  color: var(--border);
}
</style>
