<template>
  <main class="edge-page">
    <section class="hero">
      <div class="container">
        <span class="eyebrow">EDGE COMPUTING · FILE PROCESSING</span>

        <h1>Upload. Process. Analyze.</h1>

        <p class="subtitle">
          Upload a file to our FPGA-based edge computing platform and
          receive a processing result.
        </p>

        <div class="upload-card">
          <div class="upload-icon">↑</div>

          <h2>Select a file</h2>

          <p class="hint">
            Choose a file from your computer to begin processing.
          </p>

          <input
            ref="fileInput"
            type="file"
            @change="handleFileChange"
          />

          <p v-if="selectedFile" class="selected">
            Selected: {{ selectedFile.name }}
          </p>

          <button
            class="btn"
            :disabled="!selectedFile || uploading"
            @click="upload"
          >
            {{ uploading ? 'Processing...' : 'Upload & Process' }}
          </button>

          <p v-if="error" class="error">
            {{ error }}
          </p>

          <div v-if="result" class="result">
            <span class="result-label">RESULT</span>

            <h3>{{ result.status }}</h3>

            <p>{{ result.result }}</p>

            <p class="file-name">
              File: {{ result.name }}
            </p>

            <p class="file-id">
              File ID: {{ result.id }}
            </p>
          </div>
        </div>
      </div>
    </section>
  </main>
</template>

<script setup>
import { ref } from 'vue'
import { api } from '@/api/client'

const selectedFile = ref(null)
const uploading = ref(false)
const result = ref(null)
const error = ref('')

const handleFileChange = (event) => {
  selectedFile.value = event.target.files[0] || null
  result.value = null
  error.value = ''
}

const upload = async () => {
  if (!selectedFile.value) return

  uploading.value = true
  error.value = ''
  result.value = null

  try {
    const formData = new FormData()
    formData.append('file', selectedFile.value)

    const response = await api.uploadFile(formData)

    result.value = response
  } catch (err) {
    error.value =
      err.response?.data?.error ||
      'Upload failed. Please try again.'
  } finally {
    uploading.value = false
  }
}
</script>

<style scoped>
.edge-page {
  min-height: 100vh;
  background: #050505;
  color: #ffffff;
}

.container {
  max-width: 1000px;
  margin: 0 auto;
  padding: 0 1.5rem;
}

.hero {
  padding: 7rem 0;
}

.eyebrow {
  color: #3b82f6;
  font-size: 0.8rem;
  letter-spacing: 0.12em;
}

h1 {
  font-size: 3.5rem;
  line-height: 1.05;
  margin: 1rem 0;
}

.subtitle {
  max-width: 650px;
  color: #a3a3a3;
  font-size: 1.15rem;
  line-height: 1.7;
}

.upload-card {
  max-width: 650px;
  margin-top: 3rem;
  padding: 3rem;
  border: 1px solid #242424;
  background: #0b0b0b;
  text-align: center;
}

.upload-icon {
  font-size: 2.5rem;
  margin-bottom: 1rem;
}

.upload-card h2 {
  margin-bottom: 0.5rem;
}

.hint {
  color: #888;
  margin-bottom: 2rem;
}

input[type='file'] {
  display: block;
  width: 100%;
  margin-bottom: 1.5rem;
  color: #aaa;
}

.selected {
  color: #ddd;
  margin-bottom: 1.5rem;
}

.btn {
  padding: 0.85rem 1.5rem;
  border: none;
  background: #ffffff;
  color: #000000;
  cursor: pointer;
  font-weight: 600;
}

.btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.error {
  margin-top: 1.5rem;
  color: #ef4444;
}

.result {
  margin-top: 2rem;
  padding: 1.5rem;
  border: 1px solid #242424;
  text-align: left;
}

.result-label {
  font-size: 0.75rem;
  color: #3b82f6;
  letter-spacing: 0.1em;
}

.result h3 {
  margin: 0.5rem 0;
}

.result p {
  color: #aaa;
}

.file-name,
.file-id {
  font-size: 0.85rem;
}
</style>
