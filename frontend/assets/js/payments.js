// ============================================
// PAYMENTS MODULE
// ============================================

async function initPayments() {
    const paymentsContent = document.getElementById('paymentsContent');
    paymentsContent.innerHTML = '<div class="loading-spinner active" style="position:static; background:none;"><div class="spinner" style="border-top-color:var(--primary-color)"></div></div>';

    try {
        const user = Auth.getCurrentUser();
        const isAdmin = user.role === 'admin' || user.role === 'accountant';

        const payments = await PaymentAPI.getPayments();
        const paymentList = Array.isArray(payments) ? payments : (payments.results || []);

        if (!paymentList || paymentList.length === 0) {
            paymentsContent.innerHTML = createEmptyState(
                '💳',
                'No Payments',
                isAdmin ? 'No payment records found in the system.' : 'Your payment records will appear here.'
            );
            return;
        }

        // Calculate totals
        const totalAmount = paymentList.reduce((sum, p) => sum + parseFloat(p.amount || 0), 0);
        const paidAmount = paymentList
            .filter(p => (p.status || p.payment_status) === 'completed')
            .reduce((sum, p) => sum + parseFloat(p.amount || 0), 0);
        const pendingAmount = totalAmount - paidAmount;

        let html = '<div class="dashboard-grid" style="margin-bottom:30px;">';
        html += createStatCard(isAdmin ? 'System Total' : 'Total Applied', formatCurrency(totalAmount), 'primary');
        html += createStatCard('Total Paid', formatCurrency(paidAmount), 'success');
        html += createStatCard('Outstanding', formatCurrency(pendingAmount),
            pendingAmount > 0 ? 'danger' : 'success');
        html += '</div>';

        // Payments Table
        html += `<div class="section-header">
            <h3>${isAdmin ? 'All Student Payments' : 'My Payment History'}</h3>
        </div>`;

        const headers = isAdmin ? ['Student', 'Description', 'Amount', 'Status', 'Date'] : ['Description', 'Amount', 'Status', 'Due Date'];
        const rows = paymentList.map(p => {
            const status = p.status || p.payment_status || 'pending';
            const rowData = isAdmin ? [
                `<strong>${escapeHtml(p.student || 'Unknown')}</strong>`,
                escapeHtml(p.description || p.payment_type),
                formatCurrency(p.amount),
                getStatusBadge(status),
                formatDate(p.completed_at || p.created_at)
            ] : [
                escapeHtml(p.description || p.payment_type),
                formatCurrency(p.amount),
                getStatusBadge(status),
                formatDate(p.due_date)
            ];
            return rowData;
        });

        const actions = isAdmin ? [
            { type: 'edit', label: 'Update Status', onClick: 'editPaymentStatus' }
        ] : [];

        html += createDataTable(headers, rows, actions);

        if (!isAdmin) {
            // Add payment button for students
            html += '<div style="margin-top: 30px;">';
            html += '<button class="btn btn-primary" onclick="initiatePayment()">Make New Payment</button>';
            html += '</div>';
        }

        paymentsContent.innerHTML = html;
        window.allPayments = paymentList;

    } catch (err) {
        error('Payments loading error:', err);
        paymentsContent.innerHTML = createEmptyState('⚠️', 'Error', err.message);
    }
}

async function editPaymentStatus(index) {
    const payment = window.allPayments[index];
    if (!payment) return;

    const fields = [
        {
            id: 'status', name: 'status', label: 'Payment Status', type: 'select', value: payment.status || payment.payment_status,
            options: [
                { value: 'pending', label: 'Pending / Unpaid' },
                { value: 'initiated', label: 'Initiated / Processing' },
                { value: 'completed', label: 'Completed / Paid' },
                { value: 'failed', label: 'Failed' },
                { value: 'refunded', label: 'Refunded' }
            ]
        },
        { id: 'amount', name: 'amount', label: 'Amount', type: 'number', value: payment.amount },
        { id: 'description', name: 'description', label: 'Description', type: 'textarea', value: payment.description },
        { id: 'payment_method', name: 'payment_method', label: 'Payment Method', value: payment.payment_method || '' },
        { id: 'reference_id', name: 'reference_id', label: 'Reference ID', value: payment.reference_id || '' }
    ];

    const formHtml = createForm(fields, 'Update Payment', 'editPaymentForm');
    showModal(`Update Payment Record: ${payment.student}`, formHtml);

    const form = document.getElementById('editPaymentForm');
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(form);
        const data = Object.fromEntries(formData.entries());

        try {
            API.showLoading();
            await PaymentAPI.updatePayment(payment.id, data);
            showToast('Payment record updated', 'success');
            closeModal();
            initPayments();
        } catch (err) {
            showToast(err.message, 'error');
        } finally {
            API.hideLoading();
        }
    });
}
