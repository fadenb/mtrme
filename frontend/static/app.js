
document.addEventListener('DOMContentLoaded', () => {
    const contentDiv = document.getElementById('content');
    if (!contentDiv) {
        return;
    }

    const jobId = contentDiv.dataset.jobId;
    if (!jobId) {
        return;
    }

    const progressPercent = document.getElementById('progress_percent');
    const progressEta = document.getElementById('progress_eta');
    const cancelButton = document.getElementById('cancel_button');
    const progressContainer = document.getElementById('progress-container');

    const es = new EventSource(`/events/${jobId}`);

    es.onmessage = (event) => {
        const data = JSON.parse(event.data);
        progressPercent.textContent = `${data.percent}%`;
        progressEta.textContent = `${data.eta_seconds}s`;
    };

    es.addEventListener('end', (event) => {
        es.close();
        const data = JSON.parse(event.data);
        progressContainer.innerHTML = `<p>Status: ${data.status}</p>`;
        if (data.status === 'completed') {
            fetchResult(jobId);
        }
    });

    es.onerror = () => {
        // Only show error if the stream has not been closed gracefully
        if (es.readyState === EventSource.CLOSED) {
            return;
        }
        es.close();
        progressContainer.innerHTML = '<p>Error connecting to the server for updates.</p>';
    };

    cancelButton.addEventListener('click', () => {
        fetch(`/cancel/${jobId}`, { method: 'POST' })
            .then(() => {
                es.close();
                progressContainer.innerHTML = '<p>Job cancelled.</p>';
            });
    });

    function fetchResult(id) {
        fetch(`/result/${id}`)
            .then(response => response.text())
            .then(text => {
                contentDiv.innerHTML = `
                    <pre>${text}</pre>
                    <button id="copy_button">Copy to Clipboard</button>
                    <a href="/">Run again</a>
                `;
                document.getElementById('copy_button').addEventListener('click', () => {
                    navigator.clipboard.writeText(text);
                });
            });
    }
});
