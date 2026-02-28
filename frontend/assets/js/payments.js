// ============================================
// PAYMENTS MODULE
// ============================================

async function initPayments() {
    const paymentsContent = document.getElementById('paymentsContent');
    paymentsContent.innerHTML = '<div class="loading-spinner"><div class="spinner"></div></div>';

    try {
        const payments = await PaymentAPI.getPayments();
        const paymentList = payments.results || payments;

        if (!paymentList || paymentList.length === 0) {
            paymentsContent.innerHTML = createEmptyState(
                '💳',
                'No Payments',
                'Your payment records will appear here.'
            );
            return;
        }

        // Calculate totals
        const totalAmount = paymentList.reduce((sum, p) => sum + parseFloat(p.amount), 0);
        const paidAmount = paymentList
            .filter(p => p.payment_status === 'completed')
            .reduce((sum, p) => sum + parseFloat(p.amount), 0);
        const pendingAmount = totalAmount - paidAmount;

        let html = '<div class="dashboard-grid">';
        html += createStatCard('Total Amount', formatCurrency(totalAmount), 'primary');
        html += createStatCard('Paid Amount', formatCurrency(paidAmount), 'success');
        html += createStatCard('Pending Amount', formatCurrency(pendingAmount), 
            pendingAmount > 0 ? 'danger' : 'success');
        html += '</div>';

        // Payments Table
        html += '<h3>Payment History</h3>';
        html += createTable(
            ['Description', 'Amount', 'Status', 'Due Date', 'Payment Date'],
            paymentList.map(p => [
                p.description,
                formatCurrency(p.amount),
                getStatusBadge(p.payment_status),
                formatDate(p.due_date),
                p.payment_date ? formatDate(p.payment_date) : '-'
            ])
        );

        // Add payment button
        html += '<div style="margin-top: 30px;">';
        html += '<button class="btn btn-primary" onclick="initiatePayment()">Make Payment</button>';
        html += '</div>';

        paymentsContent.innerHTML = html;

    } catch (err) {
        error('Payments loading error:', err);
        paymentsContent.innerHTML = createEmptyState('⚠️', 'Error', err.message);
    }
}

async function initiatePayment() {
    try {
        const amount = prompt('Enter amount to pay (in ₹):');
        if (!amount || isNaN(amount)) return;

        showToast('Payment gateway integration coming soon!', 'info');
        
        // const response = await PaymentAPI.initiatePayment({
        //     amount: parseFloat(amount),
        //     description: 'Manual Payment'
        // });

        // This would integrate with Razorpay or other payment gateway
        log('Payment initiated for amount:', amount);

    } catch (err) {
        error('Payment initiation error:', err);
        showToast('Failed to initiate payment', 'error');
    }
}
