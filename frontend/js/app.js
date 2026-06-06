const API = 'http://localhost:8000';

async function loadClients() {
try {
    const res = await fetch(`${API}/clients`);
    const nits = await res.json();
    const select = document.getElementById('clientSelect');
    select.innerHTML = nits.map(n => `<option value="${n}">${n}</option>`).join('');
    document.getElementById('suggestBtn').disabled = false;
} catch {
    document.getElementById('clientSelect').innerHTML = '<option>Error al cargar clientes</option>';
}
}

async function searchProducts() {
    const query = document.getElementById('searchInput').value.trim();
    if (!query) return;

    const btn = document.getElementById('searchBtn');
    const errorEl = document.getElementById('searchError');
    const resultsEl = document.getElementById('searchResults');

    btn.disabled = true;
    btn.textContent = 'Buscando...';
    errorEl.textContent = '';
    resultsEl.innerHTML = '';

    try {
        const res = await fetch(`${API}/products/search`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query })
        });

        if (!res.ok) {
        const err = await res.json();
        errorEl.textContent = err.detail || 'Error al buscar.';
        return;
        }

        const products = await res.json();

        if (products.length === 0) {
        resultsEl.innerHTML = '<div class="empty">Sin resultados.</div>';
        return;
        }

        resultsEl.innerHTML = `
        <table>
            <thead>
            <tr>
                <th>PLU</th>
                <th>Descripción</th>
                <th>Proveedor</th>
                <th>Score</th>
            </tr>
            </thead>
            <tbody>
            ${products.map(p => `
                <tr>
                <td>${p.plu}</td>
                <td>${p.descripcion}</td>
                <td>${p.nompro || '—'}</td>
                <td><span class="badge">${p.score}</span></td>
                </tr>
            `).join('')}
            </tbody>
        </table>
        `;
    } catch {
        errorEl.textContent = 'No se pudo conectar con la API.';
    } finally {
        btn.disabled = false;
        btn.textContent = 'Buscar';
    }
}

async function getSuggested() {
    const nit = document.getElementById('clientSelect').value;
    if (!nit) return;

    const btn = document.getElementById('suggestBtn');
    const errorEl = document.getElementById('suggestError');
    const resultsEl = document.getElementById('suggestResults');

    btn.disabled = true;
    btn.textContent = 'Cargando...';
    errorEl.textContent = '';
    resultsEl.innerHTML = '';

    try {
        const res = await fetch(`${API}/clients/${nit}/suggested-sale`);

        if (!res.ok) {
        const err = await res.json();
        errorEl.textContent = err.detail || 'Error al obtener sugerencias.';
        return;
        }

        const data = await res.json();

        if (data.suggestions.length === 0) {
        resultsEl.innerHTML = '<div class="empty">Sin sugerencias para este cliente.</div>';
        return;
        }

        resultsEl.innerHTML = `
        <p class="meta">Basado en <strong>${data.similar_clients}</strong> clientes similares</p>
        <table>
            <thead>
            <tr>
                <th>PLU</th>
                <th>Descripción</th>
                <th>Proveedor</th>
                <th>Clientes que compraron</th>
            </tr>
            </thead>
            <tbody>
            ${data.suggestions.map(s => `
                <tr>
                <td>${s.plu}</td>
                <td>${s.descripcion}</td>
                <td>${s.nompro || '—'}</td>
                <td><span class="badge">${s.client_count}</span></td>
                </tr>
            `).join('')}
            </tbody>
        </table>
        `;
    } catch {
        errorEl.textContent = 'No se pudo conectar con la API.';
    } finally {
        btn.disabled = false;
        btn.textContent = 'Ver sugerencias';
    }
}

document.getElementById('searchInput').addEventListener('keydown', e => {
    if (e.key === 'Enter') searchProducts();
});

loadClients();