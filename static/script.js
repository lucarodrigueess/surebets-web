// script.js

document.addEventListener("DOMContentLoaded", () => {
    const filtroLiga = document.getElementById("filtro-liga");
    const surebetsDiv = document.getElementById("surebets");
    const ctx = document.getElementById('profitChart').getContext('2d');
    let profitChart;

    // Função para buscar dados da API
    async function buscarSurebets() {
        try {
            const response = await fetch("/api/surebets");
            const data = await response.json();
            return data;
        } catch (error) {
            console.error("Erro ao buscar surebets:", error);
            return [];
        }
    }

    // Função para atualizar lista de surebets
    async function atualizarLista() {
        const ligaSelecionada = filtroLiga.value;
        const data = await buscarSurebets();

        // Filtrar por liga
        const filtrados = data.filter(s => ligaSelecionada === "all" || s.Esporte === ligaSelecionada);

        // Limpar lista anterior
        surebetsDiv.innerHTML = "";

        if (filtrados.length === 0) {
            surebetsDiv.innerHTML = "<p>⚠️ Nenhuma surebet encontrada para esta liga.</p>";
            atualizarGrafico([]);
            return;
        }

        // Criar cards para cada surebet
        filtrados.forEach(s => {
            const card = document.createElement("div");
            card.classList.add("surebet-card");

            let html = `<h3>${s.Jogo}</h3>`;
            html += `<p>Lucro estimado: ${s.profit_pct}%</p>`;
            html += `<ul>`;
            s.books.forEach((book, i) => {
                const url = s.urls[book] || "#";
                html += `<li>${book}: Odds ${s.odds[i]} | Aposta R$${s.stakes[i]} 
                         <a href="${url}" target="_blank">🔗 Link</a></li>`;
            });
            html += `</ul>`;
            card.innerHTML = html;

            surebetsDiv.appendChild(card);
        });

        // Atualizar gráfico
        const profits = filtrados.map(s => s.profit_pct);
        atualizarGrafico(profits);
    }

    // Função para atualizar gráfico
    function atualizarGrafico(profits) {
        if (profitChart) profitChart.destroy();

        profitChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: profits.map((_, i) => `Surebet ${i+1}`),
                datasets: [{
                    label: 'Lucro %',
                    data: profits,
                    backgroundColor: 'rgba(54, 162, 235, 0.6)',
                    borderColor: 'rgba(54, 162, 235, 1)',
                    borderWidth: 1
                }]
            },
            options: {
                scales: {
                    y: { beginAtZero: true }
                }
            }
        });
    }

    // Atualizar lista quando mudar o filtro
    filtroLiga.addEventListener("change", atualizarLista);

    // Atualização automática a cada 60s
    setInterval(atualizarLista, 60000);

    // Primeira atualização ao carregar a página
    atualizarLista();
});
