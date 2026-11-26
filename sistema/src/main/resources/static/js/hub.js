/* Hub Comercial - comportamento comum a todas as telas */
(function () {
    // marca no menu o item da tela atual (o mais específico que casar com o endereço)
    const aqui = location.pathname.replace(/\/+$/, '') || '/';
    let melhor = null, tamanho = -1;
    document.querySelectorAll('.lateral a[href]').forEach(a => {
        const alvo = new URL(a.href, location.href).pathname.replace(/\/+$/, '') || '/';
        const casa = a.hasAttribute('data-exato') ? aqui === alvo : (aqui === alvo || aqui.startsWith(alvo + '/'));
        if (casa && alvo.length > tamanho) { melhor = a; tamanho = alvo.length; }
    });
    if (melhor) { melhor.classList.add('ativo'); melhor.setAttribute('aria-current', 'page'); }

    // menu retrátil: recolhe para só ícones; a escolha fica guardada neste navegador
    const raiz = document.documentElement, botao = document.querySelector('.lateral .recolhe');
    document.querySelectorAll('.lateral a[href]').forEach(a => { if (!a.title) a.title = a.textContent.trim(); });
    function ajusta() {
        const recolhido = raiz.classList.contains('menu-recolhido');
        if (botao) {
            botao.setAttribute('aria-expanded', String(!recolhido));
            botao.title = recolhido ? 'Expandir menu (Ctrl+B)' : 'Recolher menu (Ctrl+B)';
            botao.setAttribute('aria-label', recolhido ? 'Expandir menu' : 'Recolher menu');
        }
        // gráficos se redesenham com a nova largura
        setTimeout(() => window.dispatchEvent(new Event('resize')), 230);
    }
    if (botao) {
        botao.addEventListener('click', () => {
            raiz.classList.toggle('menu-recolhido');
            try { localStorage.setItem('hub.menu', raiz.classList.contains('menu-recolhido') ? 'recolhido' : 'aberto'); } catch (e) {}
            ajusta();
        });
        ajusta();
    }
    // atalho: Ctrl + B
    document.addEventListener('keydown', e => { if (e.ctrlKey && e.key.toLowerCase() === 'b' && botao) { e.preventDefault(); botao.click(); } });

    // celular: fecha o menu ao tocar fora dele ou apertar Esc
    document.addEventListener('click', e => {
        if (document.body.classList.contains('menu-aberto') && !e.target.closest('.lateral, .abre-menu'))
            document.body.classList.remove('menu-aberto');
    });
    document.addEventListener('keydown', e => { if (e.key === 'Escape') document.body.classList.remove('menu-aberto'); });
})();
