const form = document.getElementById('pricerForm');
const uploadArea = document.getElementById('uploadArea');
const imageInput = document.getElementById('imageInput');
const imagePreview = document.getElementById('imagePreview');
const uploadPlaceholder = document.getElementById('uploadPlaceholder');
const descriptionInput = document.getElementById('descriptionInput');

const submitBtn = document.getElementById('submitBtn');
const btnText = document.getElementById('btnText');
const btnLoader = document.getElementById('btnLoader');

const placeholderState = document.getElementById('placeholderState');
const resultState = document.getElementById('resultState');

// UI Elements to update
const predictedPrice = document.getElementById('predictedPrice');
const featCategory = document.getElementById('featCategory');
const featBrand = document.getElementById('featBrand');
const featCondition = document.getElementById('featCondition');
const featSize = document.getElementById('featSize');
const listingDesc = document.getElementById('listingDesc');
const copyBtn = document.getElementById('copyBtn');

let selectedFile = null;

// Handle Drag & Drop
uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.classList.add('dragover');
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.classList.remove('dragover');
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.classList.remove('dragover');
    if (e.dataTransfer.files.length > 0) {
        handleFile(e.dataTransfer.files[0]);
    }
});

uploadArea.addEventListener('click', () => {
    imageInput.click();
});

imageInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
        handleFile(e.target.files[0]);
    }
});

function handleFile(file) {
    if (!file.type.startsWith('image/')) {
        alert('Please upload an image file.');
        return;
    }
    selectedFile = file;
    const reader = new FileReader();
    reader.onload = (e) => {
        imagePreview.src = e.target.result;
        imagePreview.style.display = 'block';
        uploadPlaceholder.style.display = 'none';
    };
    reader.readAsDataURL(file);
}

// Form Submission
form.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    if (!selectedFile) {
        alert('Please upload an image first.');
        return;
    }

    // Update UI State
    submitBtn.disabled = true;
    btnText.style.display = 'none';
    btnLoader.style.display = 'block';
    
    placeholderState.style.display = 'flex';
    resultState.style.display = 'none';
    placeholderState.innerHTML = '<div class="pulse-circle"></div><p>Analyzing image and predicting price...</p>';

    const conditionSelect = document.getElementById('conditionSelect');
    const sizeInput = document.getElementById('sizeInput');

    const formData = new FormData();
    formData.append('file', selectedFile);
    formData.append('description', descriptionInput.value);
    formData.append('condition', conditionSelect.value);
    formData.append('size', sizeInput.value);

    try {
        const response = await fetch('/predict', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) throw new Error('Network response was not ok');
        
        const data = await response.json();
        
        if (data.error) {
            throw new Error(data.error);
        }

        // Update Results
        predictedPrice.textContent = `$${data.predicted_price.toFixed(2)}`;
        featCategory.textContent = data.features.category;
        featBrand.textContent = data.features.brand;
        featCondition.textContent = data.features.condition;
        featSize.textContent = data.features.size;
        listingDesc.textContent = data.listing_description;

        // Show Results
        placeholderState.style.display = 'none';
        resultState.style.display = 'flex';

    } catch (error) {
        console.error('Error:', error);
        alert('An error occurred during prediction. Please try again.');
        placeholderState.innerHTML = '<div class="pulse-circle"></div><p>Awaiting item data...</p>';
    } finally {
        submitBtn.disabled = false;
        btnText.style.display = 'block';
        btnLoader.style.display = 'none';
    }
});

// Copy Description
copyBtn.addEventListener('click', () => {
    navigator.clipboard.writeText(listingDesc.textContent).then(() => {
        const originalHTML = copyBtn.innerHTML;
        copyBtn.innerHTML = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#10b981" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"></polyline></svg>';
        setTimeout(() => {
            copyBtn.innerHTML = originalHTML;
        }, 2000);
    });
});
