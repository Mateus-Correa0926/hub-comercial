package br.com.hubcomercial.controllers;

import br.com.hubcomercial.config.UsuarioLogado;
import br.com.hubcomercial.repositories.RepresentanteRepository;
import br.com.hubcomercial.services.AnaliseService;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;

/** Telas de análise: tudo vem das views e funções do banco (ver AnaliseService). */
@Controller
@RequestMapping("/analises")
public class AnaliseController {

    private final AnaliseService analise;
    private final RepresentanteRepository representantes;

    public AnaliseController(AnaliseService analise, RepresentanteRepository representantes) {
        this.analise = analise;
        this.representantes = representantes;
    }

    private Integer preparar(UsuarioLogado eu, Integer rep, Model model) {
        Integer escopo = eu.escopo(rep);
        model.addAttribute("rep", escopo);
        model.addAttribute("representantes", representantes.findAllByOrderByNome());
        return escopo;
    }

    /** vw_ciclo_cliente */
    @GetMapping("/ciclo")
    public String ciclo(@AuthenticationPrincipal UsuarioLogado eu, @RequestParam(required = false) Integer rep,
                        @RequestParam(defaultValue = "") String situacao, Model model) {
        Integer escopo = preparar(eu, rep, model);
        model.addAttribute("resumo", analise.cicloResumo(escopo));
        model.addAttribute("linhas", analise.ciclo(escopo, situacao));
        model.addAttribute("situacao", situacao);
        return "analises/ciclo";
    }

    /** fn_previsibilidade */
    @GetMapping("/previsibilidade")
    public String previsibilidade(@AuthenticationPrincipal UsuarioLogado eu, @RequestParam(required = false) Integer rep,
                                  @RequestParam(defaultValue = "") String evidencia,
                                  @RequestParam(defaultValue = "") String situacao, Model model) {
        Integer escopo = preparar(eu, rep, model);
        model.addAttribute("resumo", analise.previsibilidadeResumo(escopo));
        model.addAttribute("linhas", analise.previsibilidade(escopo, evidencia, situacao, null));
        model.addAttribute("evidencia", evidencia);
        model.addAttribute("situacao", situacao);
        return "analises/previsibilidade";
    }

    /** vw_funil_mensal */
    @GetMapping("/funil")
    public String funil(@AuthenticationPrincipal UsuarioLogado eu, @RequestParam(required = false) Integer rep, Model model) {
        Integer escopo = preparar(eu, rep, model);
        model.addAttribute("meses", analise.funilMensal(escopo));
        model.addAttribute("porRep", analise.funilPorRepresentante(escopo));
        model.addAttribute("motivos", analise.motivosCancelamento(escopo));
        return "analises/funil";
    }

    /** vw_meta_realizado + fn_dias_uteis */
    @GetMapping("/metas")
    public String metas(@AuthenticationPrincipal UsuarioLogado eu, @RequestParam(required = false) Integer rep, Model model) {
        Integer escopo = preparar(eu, rep, model);
        model.addAttribute("dias", analise.diasUteisDoMes());
        model.addAttribute("fechamento", analise.fechamentoDoMes(escopo));
        model.addAttribute("serie", analise.serieMensal(escopo));
        return "analises/metas";
    }

    /** vw_curva_abc_produto */
    @GetMapping("/abc")
    public String abc(Model model) {
        model.addAttribute("linhas", analise.curvaAbc());
        return "analises/abc";
    }
}
