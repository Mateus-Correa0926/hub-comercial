package br.com.hubcomercial.controllers;

import br.com.hubcomercial.config.Erros;
import br.com.hubcomercial.config.UsuarioLogado;
import br.com.hubcomercial.entities.AcaoContato;
import br.com.hubcomercial.repositories.AcaoContatoRepository;
import br.com.hubcomercial.repositories.RepresentanteRepository;
import br.com.hubcomercial.services.AnaliseService;
import br.com.hubcomercial.services.OperacaoService;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;

/**
 * Tela Ação: a lista de quem a equipe deve procurar hoje e por quê.
 * A lista vem da função fn_lista_acao; o contato é gravado pela procedure sp_registrar_contato.
 */
@Controller
@RequestMapping("/acao")
public class AcaoController {

    private final AnaliseService analise;
    private final OperacaoService operacao;
    private final AcaoContatoRepository contatos;
    private final RepresentanteRepository representantes;

    public AcaoController(AnaliseService analise, OperacaoService operacao,
                          AcaoContatoRepository contatos, RepresentanteRepository representantes) {
        this.analise = analise;
        this.operacao = operacao;
        this.contatos = contatos;
        this.representantes = representantes;
    }

    @GetMapping
    public String lista(@AuthenticationPrincipal UsuarioLogado eu, @RequestParam(required = false) Integer rep,
                        @RequestParam(defaultValue = "6") int meses,
                        @RequestParam(defaultValue = "ORCAMENTO") String lista, Model model) {
        if (meses != 3 && meses != 9) meses = 6;                 // nunca uma data fechada: 3, 6 ou 9 meses
        if (!"CICLO".equals(lista)) lista = "ORCAMENTO";
        Integer escopo = eu.escopo(rep);
        model.addAttribute("rep", escopo);
        model.addAttribute("meses", meses);
        model.addAttribute("lista", lista);
        model.addAttribute("representantes", representantes.findAllByOrderByNome());
        model.addAttribute("resumo", analise.listaAcaoResumo(escopo, meses));
        model.addAttribute("linhas", analise.listaAcao(escopo, meses, lista));
        return "acao";
    }

    @PostMapping("/contato")
    public String contato(@AuthenticationPrincipal UsuarioLogado eu, @RequestParam Integer clienteId,
                          @RequestParam String lista, @RequestParam String resultado,
                          @RequestParam(required = false) String observacao,
                          @RequestParam(defaultValue = "6") int meses,
                          @RequestParam(required = false) Integer rep, RedirectAttributes flash) {
        try {
            operacao.registrarContato(clienteId, eu.getId(), lista, resultado, observacao);
            flash.addFlashAttribute("ok", "Contato registrado.");
        } catch (Exception e) {
            flash.addFlashAttribute("erro", Erros.mensagem(e));
        }
        return voltar(lista, meses, rep);
    }

    @PostMapping("/contato/{id}/desfazer")
    public String desfazer(@PathVariable Integer id, @AuthenticationPrincipal UsuarioLogado eu,
                           @RequestParam String lista, @RequestParam(defaultValue = "6") int meses,
                           @RequestParam(required = false) Integer rep, RedirectAttributes flash) {
        AcaoContato c = contatos.findById(id).orElseThrow();
        if (!eu.podeVer(c.getCliente().getRepresentante().getId()))
            throw new AccessDeniedException("Cliente da carteira de outro representante");
        contatos.delete(c);
        flash.addFlashAttribute("ok", "Contato desfeito: o cliente voltou para a lista.");
        return voltar(lista, meses, rep);
    }

    private String voltar(String lista, int meses, Integer rep) {
        return "redirect:/acao?lista=" + ("CICLO".equals(lista) ? "CICLO" : "ORCAMENTO") + "&meses=" + meses
                + (rep == null ? "" : "&rep=" + rep);
    }
}
