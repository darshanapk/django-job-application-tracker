
document.addEventListener('DOMContentLoaded', function () {

    // ==========================================
    // COMMON HELPER FUNCTIONS
    // ==========================================

    function showMessage(messageBox, message, type) {

        if (!messageBox) {
            return;
        }

        messageBox.textContent = message;
        messageBox.className = 'alert alert-' + type;
    }


    function clearMessage(messageBox) {

        if (!messageBox) {
            return;
        }

        messageBox.textContent = '';
        messageBox.className = 'alert d-none';
    }


    function clearFieldErrors(form) {

        form.querySelectorAll('[id^="field-error-"]').forEach(
            function (element) {
                element.textContent = '';
            }
        );

        form.querySelectorAll('.is-invalid').forEach(
            function (element) {
                element.classList.remove('is-invalid');
                element.removeAttribute('aria-invalid');
            }
        );
    }


    function displayFieldErrors(form, errors) {

        let firstErrorField = null;

        Object.keys(errors).forEach(function (fieldName) {

            const errorElement = form.querySelector(
                '#field-error-' + CSS.escape(fieldName)
            );

            const inputElement = form.querySelector(
                '#id_' + CSS.escape(fieldName)
            );

            const fieldErrors = errors[fieldName];

            const messages = Array.isArray(fieldErrors)
                ? fieldErrors.map(function (error) {
                    return typeof error === 'string'
                        ? error
                        : error.message;
                })
                : [String(fieldErrors)];

            if (errorElement) {
                errorElement.textContent = messages.join(' ');
            }

            if (inputElement) {
                inputElement.classList.add('is-invalid');
                inputElement.setAttribute('aria-invalid', 'true');

                if (!firstErrorField) {
                    firstErrorField = inputElement;
                }
            }

            if (fieldName === '__all__') {
                const messageBox = document.getElementById('ajax-message');

                showMessage(messageBox, messages.join(' '), 'danger');
            }
        });

        if (firstErrorField) {

            firstErrorField.focus();

            firstErrorField.scrollIntoView({
                behavior: 'smooth',
                block: 'center'
            });
        }
    }


    async function sendAjaxRequest(form) {

        const response = await fetch(
            form.action || window.location.href,
            {
                method: 'POST',
                headers: {
                    'X-Requested-With': 'XMLHttpRequest'
                },
                body: new FormData(form)
            }
        );

        let data;

        try {
            data = await response.json();
        } catch (error) {
            throw new Error('Invalid server response. Please try again.');
        }

        return {
            response: response,
            data: data
        };
    }


    // ==========================================
    // DASHBOARD CHARTS
    // ==========================================

    const statusCanvas = document.getElementById('statusChart');
    const monthlyCanvas = document.getElementById('monthlyChart');

    if (statusCanvas && monthlyCanvas) {

        const statusLabelsElement = document.getElementById('status-labels');
        const statusValuesElement = document.getElementById('status-values');
        const monthlyLabelsElement = document.getElementById('monthly-labels');
        const monthlyValuesElement = document.getElementById('monthly-values');

        if (
            statusLabelsElement &&
            statusValuesElement &&
            monthlyLabelsElement &&
            monthlyValuesElement &&
            typeof Chart !== 'undefined'
        ) {

            const statusLabels = JSON.parse(statusLabelsElement.textContent);
            const statusValues = JSON.parse(statusValuesElement.textContent);
            const monthlyLabels = JSON.parse(monthlyLabelsElement.textContent);
            const monthlyValues = JSON.parse(monthlyValuesElement.textContent);

            new Chart(statusCanvas, {
                type: 'doughnut',
                data: {
                    labels: statusLabels,
                    datasets: [{
                        data: statusValues,
                        borderWidth: 2,
                        hoverOffset: 8
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom'
                        }
                    }
                }
            });

            new Chart(monthlyCanvas, {
                type: 'bar',
                data: {
                    labels: monthlyLabels,
                    datasets: [{
                        label: 'Applications',
                        data: monthlyValues,
                        borderRadius: 6,
                        maxBarThickness: 50
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        y: {
                            beginAtZero: true,
                            ticks: {
                                precision: 0
                            }
                        }
                    },
                    plugins: {
                        legend: {
                            display: false
                        }
                    }
                }
            });
        }
    }


    // ==========================================
    // GENERIC AJAX CREATE / UPDATE
    // ==========================================

    function attachAjaxForm(formId, buttonId, buttonText) {

        const form = document.getElementById(formId);

        if (!form) {
            return;
        }

        form.addEventListener('submit', async function (event) {

            event.preventDefault();

            // Prevent duplicate submissions.
            if (form.dataset.submitting === 'true') {
                return;
            }

            const submitButton = document.getElementById(buttonId);
            const messageBox = document.getElementById('ajax-message');

            if (!submitButton) {
                console.error('Submit button not found:', buttonId);
                return;
            }

            form.dataset.submitting = 'true';

            // Preserve original button HTML and icons.
            const originalButtonHTML = submitButton.innerHTML;

            clearFieldErrors(form);
            clearMessage(messageBox);

            submitButton.disabled = true;
            submitButton.textContent = 'Saving...';

            try {

                const result = await sendAjaxRequest(form);
                const response = result.response;
                const data = result.data;

                if (!response.ok || !data.success) {

                    if (data.errors) {
                        displayFieldErrors(form, data.errors);
                    }

                    if (data.message) {
                        showMessage(messageBox, data.message, 'danger');
                    } else if (!data.errors) {
                        showMessage(
                            messageBox,
                            'Please correct the errors and try again.',
                            'danger'
                        );
                    }

                    return;
                }

                showMessage(
                    messageBox,
                    data.message || 'Saved successfully!',
                    'success'
                );

                if (data.redirect_url) {
                    window.location.href = data.redirect_url;
                } else {
                    window.location.reload();
                }

            } catch (error) {

                console.error('AJAX form error:', error);

                showMessage(
                    messageBox,
                    'Unable to connect to the server. Please check your internet connection and try again.',
                    'danger'
                );

            } finally {

                form.dataset.submitting = 'false';

                submitButton.disabled = false;
                submitButton.innerHTML = originalButtonHTML;
            }

        });
    }



    // Application form
    attachAjaxForm(
        'application-form',
        'application-submit-button',
        'Save Application'
    );


    // Company form
    attachAjaxForm(
        'company-form',
        'company-submit-button',
        'Save Company'
    );


    // Interview form
    attachAjaxForm(
        'interview-form',
        'interview-submit-button',
        'Save Interview'
    );


    // Follow-up form
    attachAjaxForm(
        'followup-form',
        'followup-submit-button',
        'Save Follow-up'
    );


    // ==========================================
    // GENERIC AJAX DELETE
    // ==========================================


    function attachAjaxDelete(formId, buttonId, confirmMessage) {

        const form = document.getElementById(formId);

        if (!form) {
            return;
        }

        form.addEventListener('submit', async function (event) {

            event.preventDefault();

            // Prevent duplicate deletion requests.
            if (form.dataset.submitting === 'true') {
                return;
            }

            if (!confirm(confirmMessage)) {
                return;
            }

            const deleteButton = document.getElementById(buttonId);
            const messageBox = document.getElementById('ajax-message');

            if (!deleteButton) {
                console.error('Delete button not found:', buttonId);
                return;
            }

            form.dataset.submitting = 'true';

            const originalButtonHTML = deleteButton.innerHTML;

            clearMessage(messageBox);

            deleteButton.disabled = true;
            deleteButton.textContent = 'Deleting...';

            try {

                const result = await sendAjaxRequest(form);
                const response = result.response;
                const data = result.data;

                if (!response.ok || !data.success) {

                    showMessage(
                        messageBox,
                        data.message || 'Unable to delete this record.',
                        'danger'
                    );

                    return;
                }

                showMessage(
                    messageBox,
                    data.message || 'Deleted successfully!',
                    'success'
                );

                if (data.redirect_url) {
                    window.location.href = data.redirect_url;
                } else {
                    window.location.reload();
                }

            } catch (error) {

                console.error('AJAX deletion error:', error);

                showMessage(
                    messageBox,
                    'Unable to connect to the server. Please try again.',
                    'danger'
                );

            } finally {

                form.dataset.submitting = 'false';

                deleteButton.disabled = false;
                deleteButton.innerHTML = originalButtonHTML;
            }

        });
    }



    // Application deletion
    attachAjaxDelete(
        'application-delete-form',
        'application-delete-button',
        'Are you sure you want to delete this application?'
    );


    // Company deletion
    attachAjaxDelete(
        'company-delete-form',
        'company-delete-button',
        'Are you sure you want to delete this company?'
    );


    // Interview deletion
    attachAjaxDelete(
        'interview-delete-form',
        'interview-delete-button',
        'Are you sure you want to delete this interview?'
    );


    // Follow-up deletion
    attachAjaxDelete(
        'followup-delete-form',
        'followup-delete-button',
        'Are you sure you want to delete this follow-up?'
    );


    // ==========================================
    // AJAX FOLLOW-UP COMPLETION TOGGLE
    // ==========================================


    const completionForms = document.querySelectorAll(
        '[data-ajax-followup-complete="true"]'
    );

    completionForms.forEach(function (form) {

        form.addEventListener('submit', async function (event) {

            event.preventDefault();

            // Prevent duplicate requests.
            if (form.dataset.submitting === 'true') {
                return;
            }

            const button = form.querySelector('button[type="submit"]');
            const messageBox = document.getElementById('ajax-message');

            if (!button) {
                return;
            }

            form.dataset.submitting = 'true';

            const originalButtonHTML = button.innerHTML;

            clearMessage(messageBox);

            button.disabled = true;

            try {

                const result = await sendAjaxRequest(form);
                const response = result.response;
                const data = result.data;

                if (!response.ok || !data.success) {

                    showMessage(
                        messageBox,
                        data.message || 'Unable to update follow-up status.',
                        'danger'
                    );

                    return;
                }

                if (data.redirect_url) {
                    window.location.href = data.redirect_url;
                } else {
                    window.location.reload();
                }

            } catch (error) {

                console.error('Follow-up completion error:', error);

                showMessage(
                    messageBox,
                    'Unable to connect to the server. Please try again.',
                    'danger'
                );

            } finally {

                form.dataset.submitting = 'false';

                button.disabled = false;
                button.innerHTML = originalButtonHTML;
            }

        });

    });


});
