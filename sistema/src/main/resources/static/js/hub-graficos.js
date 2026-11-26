/* Hub Comercial - padrão visual dos gráficos (carregar logo depois do chart.umd.js) */
window.HUB = {
    cor: {
        marca: '#5f8a6e', marcaEscura: '#2f4a3a', marcaClara: '#a9c3b1', meta: '#b4bab6',
        verde: '#3f8a5c', amarelo: '#d1a253', vermelho: '#c0534a', azul: '#4d7a8f', lilas: '#8e83b5',
        cinza: '#b9bdb8', cinzaClaro: '#e2e1db', texto: '#1d2420', suave: '#727c76', grade: '#efeee9'
    },
    moeda: v => (v ?? 0).toLocaleString('pt-BR', {style: 'currency', currency: 'BRL', maximumFractionDigits: 0}),
    mil: v => 'R$ ' + (v / 1000).toLocaleString('pt-BR', {maximumFractionDigits: 0}) + ' mil',
    /** degradê vertical para a área abaixo de uma linha */
    degrade(ctx, cor) {
        const {chart} = ctx, area = chart.chartArea;
        if (!area) return 'transparent';
        const g = chart.ctx.createLinearGradient(0, area.top, 0, area.bottom);
        g.addColorStop(0, cor + '40'); g.addColorStop(1, cor + '00');
        return g;
    }
};

if (window.Chart) {
    const d = Chart.defaults, c = HUB.cor;
    d.font.family = '"DM Sans", "Segoe UI", system-ui, sans-serif';
    d.font.size = 12;
    d.color = c.suave;
    d.borderColor = c.grade;
    d.maintainAspectRatio = false;
    d.plugins.legend.labels.usePointStyle = true;
    d.plugins.legend.labels.boxWidth = 8;
    d.plugins.legend.labels.boxHeight = 8;
    d.plugins.legend.labels.padding = 16;
    Object.assign(d.plugins.tooltip, {
        backgroundColor: '#1d2420', titleColor: '#fff', bodyColor: '#e7ece8', padding: 12, cornerRadius: 10,
        boxPadding: 4, usePointStyle: true, titleFont: {weight: '600'}
    });
    d.elements.line.tension = .38;
    d.elements.line.borderWidth = 2.5;
    d.elements.point.radius = 0;
    d.elements.point.hoverRadius = 5;
    d.elements.point.hitRadius = 12;
    d.elements.bar.borderRadius = 6;
    d.elements.bar.borderSkipped = false;
    d.elements.arc.borderWidth = 0;
    d.scale.grid.drawTicks = false;
    d.scale.border.display = false;
    d.scale.ticks.padding = 8;
    d.interaction.mode = 'index';
    d.interaction.intersect = false;
}
