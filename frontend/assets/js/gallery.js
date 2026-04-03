// ============================================
// GALLERY MODULE
// ============================================

async function initGallery() {
    const galleryContent = document.getElementById('galleryContent');
    const user = Auth.getCurrentUser();
    const isAdmin = user?.role === 'admin';

    galleryContent.innerHTML = `
        <div class="page-header mb-4">
            <div class="header-main">
                <h2 class="section-title">Photo Gallery</h2>
                <p class="text-muted">Explore moments and highlights from our academy events and activities.</p>
            </div>
            ${isAdmin ? `
            <div class="header-actions">
                <button class="btn btn-primary" onclick="showUploadPhotoModal()">
                    <span class="icon">📸</span> Upload New Photo
                </button>
            </div>
            ` : ''}
        </div>
        <div id="galleryItemsContainer" class="gallery-grid">
            <div class="loading-spinner active" style="position:static; background:none;">
                <div class="spinner" style="border-top-color:var(--primary-color)"></div>
            </div>
        </div>
    `;

    try {
        const galleryItems = await GalleryAPI.getGalleries();
        renderGalleryList(galleryItems);
    } catch (err) {
        error('Gallery loading error:', err);
        const container = document.getElementById('galleryItemsContainer');
        container.innerHTML = createEmptyState('🖼️', 'Connection Error', 'Failed to load photos. Please try again later.');
    }
}

function renderGalleryList(items) {
    const container = document.getElementById('galleryItemsContainer');
    const user = Auth.getCurrentUser();
    const isAdmin = user?.role === 'admin';

    if (!items || items.length === 0) {
        container.innerHTML = createEmptyState('📸', 'Gallery is Empty', 'No photos have been uploaded yet. Check back soon!');
        return;
    }

    let html = '';
    items.forEach(item => {
        const imageUrl = formatImageUrl(item.image_url);
        html += `
            <div class="gallery-card" id="gallery-item-${item.id}">
                <div class="gallery-image-container" onclick="previewImage('${imageUrl}', '${escapeHtml(item.title)}')">
                    <img src="${imageUrl}" alt="${escapeHtml(item.title)}" loading="lazy">
                    <div class="gallery-overlay">
                        <div class="gallery-category">${escapeHtml(item.category)}</div>
                        <div class="gallery-info">
                            <h4 class="gallery-title">${escapeHtml(item.title)}</h4>
                            <div class="gallery-meta">
                                <span>📅 ${formatDate(item.upload_date)}</span>
                            </div>
                        </div>
                    </div>
                </div>
                ${isAdmin ? `
                <div class="gallery-actions">
                    <button class="gallery-btn delete" onclick="deleteGalleryItem('${item.id}')" title="Delete Photo">
                        <span class="icon">🗑️</span>
                    </button>
                </div>
                ` : ''}
            </div>
        `;
    });

    container.innerHTML = html;
}

function previewImage(url, title) {
    const safeUrl = escapeHtml(url);
    const safeTitle = escapeHtml(title);
    const content = `
        <div class="image-preview-container">
            <img src="${safeUrl}" alt="${safeTitle}" style="width:100%; border-radius:8px; display:block;">
            ${safeTitle ? `<div class="text-center mt-3"><p style="font-weight:700;">${safeTitle}</p></div>` : ''}
        </div>
    `;
    showModal(safeTitle || 'Image Preview', content);
    document.getElementById('appModal')?.classList.add('image-preview-modal');
}

function showUploadPhotoModal() {
    const fields = [
        {
            id: 'title',
            name: 'title',
            label: 'Photo Title',
            type: 'text',
            placeholder: 'e.g., Science Fair 2024',
            required: true
        },
        {
            id: 'category',
            name: 'category',
            label: 'Category',
            type: 'select',
            required: true,
            options: [
                { value: 'events', label: 'Events' },
                { value: 'campus', label: 'Campus' },
                { value: 'activities', label: 'Activities' },
                { value: 'achievements', label: 'Achievements' },
                { value: 'facilities', label: 'Facilities' }
            ]
        },
        {
            id: 'description',
            name: 'description',
            label: 'Description (Optional)',
            type: 'textarea',
            placeholder: 'Briefly describe what is in the photo...'
        },
        {
            id: 'image',
            name: 'image',
            label: 'Select Image File',
            type: 'file', // Form helper will need to handle this
            required: true,
            helpText: 'Supported: JPG, PNG, WEBP. Max 5MB.'
        }
    ];

    // Modify createForm specifically for file uploads
    const formHtml = `
        <form id="uploadPhotoForm" class="dynamic-form" enctype="multipart/form-data">
            <div class="form-group">
                <label for="title">Photo Title <span class="required">*</span></label>
                <input type="text" id="title" name="title" required placeholder="e.g., Science Fair 2024" class="form-control">
            </div>
            <div class="form-group">
                <label for="category">Category <span class="required">*</span></label>
                <select id="category" name="category" required class="form-control">
                    <option value="events">Events</option>
                    <option value="campus">Campus</option>
                    <option value="activities">Activities</option>
                    <option value="achievements">Achievements</option>
                    <option value="facilities">Facilities</option>
                </select>
            </div>
            <div class="form-group">
                <label for="description">Description</label>
                <textarea id="description" name="description" placeholder="Briefly describe what is in the photo..." rows="3" class="form-control"></textarea>
            </div>
            <div class="form-group">
                <label for="image">Select Photo <span class="required">*</span></label>
                <input type="file" id="image" name="image" required accept="image/*" class="form-control">
                <small class="form-help">Max size: 5MB. Formats: JPG, PNG, WEBP.</small>
            </div>
            <div class="form-actions mt-3">
                <button type="submit" class="btn btn-primary">Upload Photo</button>
                <button type="button" class="btn btn-secondary" onclick="closeModal()">Cancel</button>
            </div>
        </form>
    `;

    showModal('Upload Photo to Gallery', formHtml);

    const form = document.getElementById('uploadPhotoForm');
    form.onsubmit = async (e) => {
        e.preventDefault();

        const fileInput = document.getElementById('image');
        if (!fileInput.files.length) {
            showToast('Please select an image file first.', 'warning');
            return;
        }

        const submitBtn = form.querySelector('button[type="submit"]');
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<span class="spinner-sm"></span> Uploading...';

        try {
            const fileInput = document.getElementById('image');
            const formData = new FormData(form);
            // We pass the actual file input element as expected by APIService.uploadFile
            await GalleryAPI.uploadImage(fileInput, {
                title: formData.get('title'),
                category: formData.get('category'),
                description: formData.get('description')
            });

            showToast('Photo uploaded successfully!', 'success');
            closeModal();
            initGallery(); // Refresh view
        } catch (err) {
            showToast(err.message || 'Upload failed.', 'error');
            submitBtn.disabled = false;
            submitBtn.innerHTML = 'Upload Photo';
        }
    };
}

async function deleteGalleryItem(id) {
    if (!confirm('Are you sure you want to remove this photo from the gallery?')) return;

    try {
        await GalleryAPI.deleteImage(id);
        showToast('Photo removed successfully.', 'success');
        document.getElementById(`gallery-item-${id}`)?.remove();

        // If grid empty now, recheck
        const container = document.getElementById('galleryItemsContainer');
        if (!container.children.length) initGallery();
    } catch (err) {
        showToast(err.message || 'Failed to delete photo.', 'error');
    }
}
