// ============================================
// LIBRARY MODULE
// ============================================

async function initLibrary() {
    const libraryContent = document.getElementById('libraryContent');
    libraryContent.innerHTML = '<div class="loading-spinner"><div class="spinner"></div></div>';

    try {
        // Show my books first (if available). if the request fails due to
        // authorization we'll fall back gracefully and display a notice later.
        let myBooks;
        try {
            myBooks = await LibraryAPI.getMyBooks();
        } catch (e) {
            console.warn('Could not fetch myBooks:', e.message);
            myBooks = null;
        }

        let html = '';

        if (myBooks && myBooks.length > 0) {
            html += '<h3>My Issued Books</h3>';
            html += '<div class="library-container">';
            myBooks.forEach(issue => {
                html += createIssuedBookCard(issue);
            });
            html += '</div>';
            html += '<hr style="margin: 30px 0;">';
        } else if (myBooks === null) {
            // could not load – probably not authenticated
            html += '<div class="alert alert-warning">';
            html += 'Login to view any books you have issued.';
            html += '</div>';
        }

        // Load available books
        const books = await LibraryAPI.getBooks();
        const bookList = books.results || books;

        if (!bookList || bookList.length === 0) {
            libraryContent.innerHTML = html + createEmptyState(
                '📚',
                'No Books Available',
                'No books are currently available in the library.'
            );
            return;
        }

        html += '<h3>Available Books</h3>';
        html += '<div class="library-container">';
        bookList.forEach(book => {
            html += createBookCard(book);
        });
        html += '</div>';

        // Admin Management Table
        const user = Auth.getCurrentUser();
        if (user.role === 'admin' || user.role === 'librarian') {
            html += '<div class="mt-30"><h3>Manage Library Books</h3>';
            const headers = ['Code', 'Title', 'Author', 'Available', 'Total'];
            const rows = bookList.map(b => [
                b.book_code,
                `<strong>${b.title}</strong>`,
                b.author,
                b.available_copies,
                b.total_copies
            ]);
            const actions = [
                { type: 'edit', label: 'Edit', onClick: 'editBook' },
                { type: 'delete', label: 'Delete', onClick: 'deleteBook' }
            ];
            html += createDataTable(headers, rows, actions);
            html += '</div>';

            // Store books globally for action handlers
            window.allBooks = bookList;

            // Add "Add Book" button if it doesn't exist in the header
            const headerActions = document.querySelector('.header-actions');
            if (headerActions && !document.getElementById('addBookBtn')) {
                const addBtn = document.createElement('button');
                addBtn.id = 'addBookBtn';
                addBtn.className = 'btn btn-primary';
                addBtn.innerHTML = 'Add New Book';
                addBtn.onclick = showAddBookModal;
                headerActions.appendChild(addBtn);
            }
        }

        libraryContent.innerHTML = html;

        // Attach search functionality
        const bookSearch = document.getElementById('bookSearch');
        if (bookSearch) {
            bookSearch.addEventListener('input', debounce(async (e) => {
                const query = e.target.value;
                if (query.length < 2) {
                    initLibrary();
                    return;
                }

                libraryContent.innerHTML = '<div class="loading-spinner"><div class="spinner"></div></div>';
                const results = await LibraryAPI.searchBooks(query);
                const searchResults = results.results || results;

                if (!searchResults || searchResults.length === 0) {
                    libraryContent.innerHTML = createEmptyState(
                        '🔍',
                        'No Results Found',
                        `No books found matching "${query}"`
                    );
                    return;
                }

                let searchHtml = '<div class="library-container">';
                searchResults.forEach(book => {
                    searchHtml += createBookCard(book);
                });
                searchHtml += '</div>';
                libraryContent.innerHTML = searchHtml;
            }, 300));
        }

    } catch (err) {
        error('Library loading error:', err);
        libraryContent.innerHTML = createEmptyState('⚠️', 'Error', err.message);
    }
}

async function issueBook(bookId) {
    try {
        const confirmed = await showConfirmDialog('Issue this book?');
        if (!confirmed) return;

        const response = await LibraryAPI.issueBook(bookId);
        showToast('Book issued successfully!', 'success');

        // Reload library
        setTimeout(() => initLibrary(), 1000);

    } catch (err) {
        error('Issue book error:', err);
        showToast(err.message || 'Failed to issue book', 'error');
    }
}

async function returnBook(bookId) {
    try {
        const confirmed = await showConfirmDialog('Return this book?');
        if (!confirmed) return;

        const response = await LibraryAPI.returnBook(bookId);
        showToast('Book returned successfully!', 'success');

        // Reload library
        setTimeout(() => initLibrary(), 1000);

    } catch (err) {
        error('Return book error:', err);
        showToast(err.message || 'Failed to return book', 'error');
    }
}
async function showAddBookModal() {
    const fields = [
        { id: 'book_code', name: 'book_code', label: 'Book Code', required: true, placeholder: 'e.g. LIB-001' },
        { id: 'title', name: 'title', label: 'Title', required: true },
        { id: 'author', name: 'author', label: 'Author', required: true },
        { id: 'publisher', name: 'publisher', label: 'Publisher' },
        { id: 'isbn', name: 'isbn', label: 'ISBN' },
        { id: 'publication_year', name: 'publication_year', label: 'Year', type: 'number' },
        { id: 'total_copies', name: 'total_copies', label: 'Total Copies', type: 'number', value: 1 },
        { id: 'language', name: 'language', label: 'Language', value: 'English' },
        { id: 'pages', name: 'pages', label: 'Pages', type: 'number' },
        { id: 'cost', name: 'cost', label: 'Cost', type: 'number', step: '0.01' },
        { id: 'description', name: 'description', label: 'Description', type: 'textarea' }
    ];

    const formHtml = createForm(fields, 'Add Book', 'addBookForm');
    showModal('Add New Book', formHtml);

    const form = document.getElementById('addBookForm');
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(form);
        const data = Object.fromEntries(formData.entries());

        try {
            API.showLoading();
            await LibraryAPI.createBook(data);
            showToast('Book added successfully', 'success');
            closeModal();
            initLibrary();
        } catch (err) {
            showToast(err.message, 'error');
        } finally {
            API.hideLoading();
        }
    });
}

async function editBook(index) {
    const book = window.allBooks[index];
    if (!book) return;

    const fields = [
        { id: 'book_code', name: 'book_code', label: 'Book Code', required: true, value: book.book_code },
        { id: 'title', name: 'title', label: 'Title', required: true, value: book.title },
        { id: 'author', name: 'author', label: 'Author', required: true, value: book.author },
        { id: 'publisher', name: 'publisher', label: 'Publisher', value: book.publisher },
        { id: 'isbn', name: 'isbn', label: 'ISBN', value: book.isbn },
        { id: 'publication_year', name: 'publication_year', label: 'Year', type: 'number', value: book.publication_year },
        { id: 'total_copies', name: 'total_copies', label: 'Total Copies', type: 'number', value: book.total_copies },
        { id: 'language', name: 'language', label: 'Language', value: book.language },
        { id: 'pages', name: 'pages', label: 'Pages', type: 'number', value: book.pages },
        { id: 'cost', name: 'cost', label: 'Cost', type: 'number', step: '0.01', value: book.cost },
        { id: 'description', name: 'description', label: 'Description', type: 'textarea', value: book.description }
    ];

    const formHtml = createForm(fields, 'Update Book', 'editBookForm');
    showModal(`Edit Book: ${book.title}`, formHtml);

    const form = document.getElementById('editBookForm');
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(form);
        const data = Object.fromEntries(formData.entries());

        try {
            API.showLoading();
            await LibraryAPI.updateBook(book.id, data);
            showToast('Book updated successfully', 'success');
            closeModal();
            initLibrary();
        } catch (err) {
            showToast(err.message, 'error');
        } finally {
            API.hideLoading();
        }
    });
}

async function deleteBook(index) {
    const book = window.allBooks[index];
    if (!book) return;

    const confirmed = await showConfirmDialog(`Are you sure you want to delete "${book.title}"?`);
    if (!confirmed) return;

    try {
        API.showLoading();
        await LibraryAPI.deleteBook(book.id);
        showToast('Book deleted successfully', 'success');
        initLibrary();
    } catch (err) {
        showToast(err.message, 'error');
    } finally {
        API.hideLoading();
    }
}
