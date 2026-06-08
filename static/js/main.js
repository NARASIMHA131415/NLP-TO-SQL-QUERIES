// static/js/main.js
// Utility functions (optional extensions)

function copySQL() {
    const sql = document.getElementById('sqlBox').textContent;
    navigator.clipboard.writeText(sql).then(() => {
        alert('SQL copied to clipboard!');
    });
}

function downloadResults() {
    const rows = document.querySelectorAll('.data-table tr');
    if (!rows.length) return;

    let csv = '';
    rows.forEach(row => {
        const cells = row.querySelectorAll('th, td');
        const line  = Array.from(cells)
            .map(c => `"${c.textContent}"`)
            .join(',');
        csv += line + '\n';
    });

    const blob = new Blob([csv], { type: 'text/csv' });
    const url  = URL.createObjectURL(blob);
    const a    = document.createElement('a');
    a.href     = url;
    a.download = 'results.csv';
    a.click();
    URL.revokeObjectURL(url);
}