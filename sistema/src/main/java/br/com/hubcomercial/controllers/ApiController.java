package br.com.hubcomercial.controllers;

import br.com.hubcomercial.config.Erros;
import br.com.hubcomercial.config.UsuarioLogado;
import br.com.hubcomercial.services.AnaliseService;
import br.com.hubcomercial.services.OperacaoService;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;
import java.util.List;
import java.util.Map;

/**
 * API REST em JSON, para testar pelo Postman com Basic Auth (ex.: gestor / 123456).
 * Vale o mesmo recorte das telas: o RCA só recebe a própria carteira.
 */
@RestController
@RequestMapping("/api")
public class ApiController {

    private final AnaliseService analise;
    private final OperacaoService operacao;

    public ApiController(AnaliseService analise, OperacaoService operacao) {
        this.analise = analise;
        this.operacao = operacao;
    }

    @GetMapping("/visao-geral")
    public Map<String, Object> visaoGeral(@AuthenticationPrincipal UsuarioLogado eu, @RequestParam(required = false) Integer rep) {
        return analise.visaoGeral(eu.escopo(rep));
    }

    @GetMapping("/ciclo")
    public List<Map<String, Object>> ciclo(@AuthenticationPrincipal UsuarioLogado eu, @RequestParam(required = false) Integer rep,
                                           @RequestParam(required = false) String situacao) {
        return analise.ciclo(eu.escopo(rep), situacao);
    }

    @GetMapping("/previsibilidade")
    public List<Map<String, Object>> previsibilidade(@AuthenticationPrincipal UsuarioLogado eu,
                                                     @RequestParam(required = false) Integer rep,
                                                     @RequestParam(required = false) String evidencia) {
        return analise.previsibilidade(eu.escopo(rep), evidencia, null, null);
    }

    @GetMapping("/acao")
    public List<Map<String, Object>> acao(@AuthenticationPrincipal UsuarioLogado eu, @RequestParam(required = false) Integer rep,
                                          @RequestParam(defaultValue = "6") int meses,
                                          @RequestParam(defaultValue = "ORCAMENTO") String lista) {
        return analise.listaAcao(eu.escopo(rep), meses == 3 || meses == 9 ? meses : 6, lista);
    }

    @GetMapping("/funil")
    public List<Map<String, Object>> funil(@AuthenticationPrincipal UsuarioLogado eu, @RequestParam(required = false) Integer rep) {
        return analise.funilMensal(eu.escopo(rep));
    }

    @GetMapping("/metas")
    public List<Map<String, Object>> metas(@AuthenticationPrincipal UsuarioLogado eu, @RequestParam(required = false) Integer rep) {
        return analise.fechamentoDoMes(eu.escopo(rep));
    }

    @GetMapping("/curva-abc")
    public List<Map<String, Object>> curvaAbc() {
        return analise.curvaAbc();
    }

    /** Exemplo de procedure chamada pela API: POST /api/pedidos/10/faturar (só gestor). */
    @PostMapping("/pedidos/{id}/faturar")
    public ResponseEntity<Map<String, Object>> faturar(@PathVariable Integer id, @AuthenticationPrincipal UsuarioLogado eu) {
        if (!eu.isGestor()) return ResponseEntity.status(403).body(Map.of("erro", "Só o gestor fatura pedidos"));
        try {
            operacao.faturarPedido(id, null);
            return ResponseEntity.ok(Map.of("pedido", id, "status", "FATURADO"));
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(Map.of("erro", Erros.mensagem(e)));
        }
    }
}
