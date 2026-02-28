// ============================================
// LIBRARY MODULE
// ============================================

async function initLibrary() {
    const libraryContent = document.getElementById('libraryContent');
    libraryContent.innerHTML = '<div class="loading-spinner"><div class="spinner"></div></div>';

    try {
        // Show my books first
        const myBooks = await LibraryAPI.getMyBooks().catch(() => null);

        let html = '';

        if (myBooks && myBooks.length > 0) {
            html += '<h3>My Issued Books</h3>';
            html += '<div class="library-container">';
            myBooks.forEach(issue => {
                html += createIssuedBookCard(issue);
            });
            html += '</div>';
            html += '<hr style="margin: 30px 0;">';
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
