package br.com.hubcomercial.controllers;

import br.com.hubcomercial.config.UsuarioLogado;
import br.com.hubcomercial.repositories.RepresentanteRepository;
import br.com.hubcomercial.services.AnaliseService;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;

/** Visão geral: meta do mês, projeção, orçamentos em aberto e situação da carteira. */
@Controller
public class HomeController {

    private final AnaliseService analise;
    private final RepresentanteRepository representantes;

    public HomeController(AnaliseService analise, RepresentanteRepository representantes) {
        this.analise = analise;
        this.representantes = representantes;
    }

    @GetMapping("/")
    public String home(@AuthenticationPrincipal UsuarioLogado eu,
                       @RequestParam(required = false) Integer rep, Model model) {
        Integer escopo = eu.escopo(rep);
        model.addAttribute("rep", escopo);
        model.addAttribute("representantes", representantes.findAllByOrderByNome());
        model.addAttribute("v", analise.visaoGeral(escopo));
        model.addAttribute("serie", analise.serieMensal(escopo));
        model.addAttribute("ciclo", analise.cicloResumo(escopo));
        model.addAttribute("fechamento", analise.fechamentoDoMes(escopo));
        return "home";
    }
}
