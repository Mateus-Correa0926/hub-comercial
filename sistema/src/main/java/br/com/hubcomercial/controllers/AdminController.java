package br.com.hubcomercial.controllers;

import br.com.hubcomercial.config.Erros;
import br.com.hubcomercial.repositories.LogAuditoriaRepository;
import br.com.hubcomercial.repositories.MovimentoEstoqueRepository;
import br.com.hubcomercial.repositories.RepresentanteRepository;
import br.com.hubcomercial.services.AnaliseService;
import br.com.hubcomercial.services.OperacaoService;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;

/** Telas do gestor: auditoria (o que as triggers gravaram) e distribuição de carteira. */
@Controller
public class AdminController {

    private final LogAuditoriaRepository logs;
    private final MovimentoEstoqueRepository movimentos;
    private final RepresentanteRepository representantes;
    private final AnaliseService analise;
    private final OperacaoService operacao;

    public AdminController(LogAuditoriaRepository logs, MovimentoEstoqueRepository movimentos,
                           RepresentanteRepository representantes, AnaliseService analise, OperacaoService operacao) {
        this.logs = logs;
        this.movimentos = movimentos;
        this.representantes = representantes;
        this.analise = analise;
        this.operacao = operacao;
    }

    @GetMapping("/auditoria")
    public String auditoria(Model model) {
        model.addAttribute("logs", logs.findTop200ByOrderByIdDesc());
        model.addAttribute("movimentos", movimentos.findTop100ByTipoNotOrderByIdDesc("INICIAL"));
        return "auditoria";
    }

    @GetMapping("/carteira")
    public String carteira(Model model) {
        model.addAttribute("carteiras", analise.carteiras());
        model.addAttribute("ativos", representantes.findByAtivoTrueOrderByNome());
        return "carteira";
    }

    @PostMapping("/carteira/distribuir")
    public String distribuir(@RequestParam Integer origemId, @RequestParam(required = false) Integer destinoId,
                             @RequestParam(defaultValue = "false") boolean inativar, RedirectAttributes flash) {
        try {
            int movidos = operacao.distribuirCarteira(origemId, destinoId, inativar);   // sp_distribuir_carteira
            flash.addFlashAttribute("ok", movidos + " cliente(s) mudaram de carteira. Veja o registro na Auditoria.");
        } catch (Exception e) {
            flash.addFlashAttribute("erro", Erros.mensagem(e));
        }
        return "redirect:/carteira";
    }
}
