document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements - Upload
    const uploadForm = document.getElementById('upload-form');
    const pdfFileInput = document.getElementById('pdf-file-input');
    const fileNameDisplay = document.getElementById('file-name-display');
    const uploadBtn = document.getElementById('upload-btn');
    const uploadStatusBox = document.getElementById('upload-status-box');
    const uploadStatusIndicator = document.getElementById('upload-status-indicator');
    const uploadStatusText = document.getElementById('upload-status-text');
    const uploadDetails = document.getElementById('upload-details');
    const metricPages = document.getElementById('metric-pages');
    const metricChunks = document.getElementById('metric-chunks');

    // DOM Elements - Query
    const queryForm = document.getElementById('query-form');
    const questionInput = document.getElementById('question-input');
    const askBtn = document.getElementById('ask-btn');
    const askBtnText = document.getElementById('ask-btn-text');
    const askSpinner = document.getElementById('ask-spinner');
    const queryStatusBox = document.getElementById('query-status-box');
    const answerSection = document.getElementById('answer-section');
    const answerText = document.getElementById('answer-text');
    const sourcesList = document.getElementById('sources-list');
    const emptyState = document.getElementById('empty-state');

    // Handle File Selection UI
    pdfFileInput.addEventListener('change', (e) => {
        if (e.target.files && e.target.files[0]) {
            const file = e.target.files[0];
            fileNameDisplay.textContent = `${file.name} (${(file.size / (1024 * 1024)).toFixed(2)} MB)`;
        } else {
            fileNameDisplay.textContent = 'Click or drag & drop a PDF file here';
        }
    });

    // Handle Document Upload Form
    uploadForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        if (!pdfFileInput.files || !pdfFileInput.files[0]) {
            showUploadStatus('Please select a PDF file to upload.', 'error');
            return;
        }

        const file = pdfFileInput.files[0];
        const formData = new FormData();
        formData.append('file', file);

        setUploadLoading(true, 'Uploading...');

        try {
            setUploadLoading(true, 'Indexing document...');
            const response = await fetch('/upload', {
                method: 'POST',
                body: formData,
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || 'Failed to upload and index document.');
            }

            // Success UI update
            showUploadStatus(`Document '${data.filename}' indexed successfully!`, 'success');
            metricPages.textContent = data.pages;
            metricChunks.textContent = data.chunks;
            uploadDetails.classList.remove('hidden');

        } catch (error) {
            showUploadStatus(error.message, 'error');
            uploadDetails.classList.add('hidden');
        } finally {
            setUploadLoading(false);
        }
    });

    // Handle RAG Query Submission Form
    queryForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const question = questionInput.value.trim();
        if (!question) return;

        setQueryLoading(true, 'Searching documents...');

        try {
            setQueryLoading(true, 'Generating answer...');

            const response = await fetch('/query', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ question: question }),
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || 'An error occurred while asking the question.');
            }

            // Render Answer & Sources
            renderQueryResults(data);
            queryStatusBox.textContent = 'Answer ready.';

        } catch (error) {
            queryStatusBox.textContent = 'Error processing question.';
            answerText.textContent = `Error: ${error.message}`;
            answerSection.classList.remove('hidden');
            emptyState.classList.add('hidden');
        } finally {
            setQueryLoading(false);
        }
    });

    // Helpers - Upload Status
    function setUploadLoading(isLoading, text = '') {
        uploadBtn.disabled = isLoading;
        if (isLoading) {
            showUploadStatus(text, 'loading');
        }
    }

    function showUploadStatus(message, state) {
        uploadStatusBox.classList.remove('hidden');
        uploadStatusText.textContent = message;
        uploadStatusIndicator.className = `status-indicator ${state}`;
    }

    // Helpers - Query Status & Render
    function setQueryLoading(isLoading, text = '') {
        askBtn.disabled = isLoading;
        if (isLoading) {
            askBtnText.textContent = 'Processing...';
            askSpinner.classList.remove('hidden');
            queryStatusBox.textContent = text;
        } else {
            askBtnText.textContent = 'Ask Question';
            askSpinner.classList.add('hidden');
        }
    }

    function renderQueryResults(data) {
        emptyState.classList.add('hidden');
        answerSection.classList.remove('hidden');

        // Display Answer Text
        answerText.textContent = data.answer;

        // Render Sources List
        sourcesList.innerHTML = '';

        if (data.sources && data.sources.length > 0) {
            data.sources.forEach((src) => {
                const li = document.createElement('li');
                li.className = 'source-item';
                li.innerHTML = `
                    <span class="source-file">📄 ${src.filename} (Page ${src.page_number})</span>
                    <span class="source-meta">Score: ${src.similarity_score.toFixed(4)} | Chunk: ${src.chunk_id}</span>
                `;
                sourcesList.appendChild(li);
            });
        } else {
            const li = document.createElement('li');
            li.className = 'source-item';
            li.innerHTML = `<span class="source-meta">No source documents cited.</span>`;
            sourcesList.appendChild(li);
        }
    }
});
