// ── File upload & drag-drop on index.html ────────────────────────────────

const fileInput = document.getElementById('fileInput');
const dropZone  = document.getElementById('dropZone');
const fileName  = document.getElementById('fileName');
const uploadBtn = document.getElementById('uploadBtn');
const loader    = document.getElementById('loader');
const errorBox  = document.getElementById('errorBox');

if (fileInput) {
  // File selected via browse
  fileInput.addEventListener('change', () => {
    if (fileInput.files.length > 0) {
      fileName.textContent = fileInput.files[0].name;
      uploadBtn.disabled = false;
    }
  });

  // Drag & drop
  dropZone.addEventListener('dragover', e => {
    e.preventDefault();
    dropZone.classList.add('drag-over');
  });

  dropZone.addEventListener('dragleave', () => dropZone.classList.remove('drag-over'));

  dropZone.addEventListener('drop', e => {
    e.preventDefault();
    dropZone.classList.remove('drag-over');
    const file = e.dataTransfer.files[0];
    if (file && file.name.endsWith('.csv')) {
      // Assign to hidden input via DataTransfer
      const dt = new DataTransfer();
      dt.items.add(file);
      fileInput.files = dt.files;
      fileName.textContent = file.name;
      uploadBtn.disabled = false;
    } else {
      showError('Please drop a valid .csv file.');
    }
  });

  // Upload button
  uploadBtn.addEventListener('click', async () => {
    if (!fileInput.files.length) return;

    loader.classList.remove('hidden');
    errorBox.classList.add('hidden');
    uploadBtn.disabled = true;

    const formData = new FormData();
    formData.append('file', fileInput.files[0]);

    try {
      const res  = await fetch('/upload', { method: 'POST', body: formData });
      const data = await res.json();

      if (!res.ok) {
        showError(data.error || 'Something went wrong.');
        loader.classList.add('hidden');
        uploadBtn.disabled = false;
        return;
      }

      // Store results and redirect
      sessionStorage.setItem('dpResults', JSON.stringify(data));
      window.location.href = '/results';

    } catch (err) {
      showError('Network error. Make sure the server is running.');
      loader.classList.add('hidden');
      uploadBtn.disabled = false;
    }
  });
}

function showError(msg) {
  errorBox.textContent = '⚠ ' + msg;
  errorBox.classList.remove('hidden');
}
