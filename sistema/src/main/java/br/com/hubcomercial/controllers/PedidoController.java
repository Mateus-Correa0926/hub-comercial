package br.com.hubcomercial.controllers;

import br.com.hubcomercial.config.Erros;
import br.com.hubcomercial.config.UsuarioLogado;
import br.com.hubcomercial.entities.*;
import br.com.hubcomercial.repositories.*;
import br.com.hubcomercial.services.OperacaoService;
import org.springframework.data.domain.PageRequest;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;
import java.math.BigDecimal;
import java.time.LocalDate;

/**
 * Pedidos: o orçamento é criado e editado pelo JPA (as triggers recalculam o total);
 * faturar e cancelar passam pelas stored procedures.
 */
@Controller
@RequestMapping("/pedidos")
public class PedidoController {

    private final PedidoRepository pedidos;
    private final ItemPedidoRepository itens;
    private final ClienteRepository clientes;
    private final ProdutoRepository produtos;
    private final RepresentanteRepository representantes;
    private final OperacaoService operacao;

    public PedidoController(PedidoRepository pedidos, ItemPedidoRepository itens, ClienteRepository clientes,
                            ProdutoRepository produtos, RepresentanteRepository representantes, OperacaoService operacao) {
        this.pedidos = pedidos;
        this.itens = itens;
        this.clientes = clientes;
        this.produtos = produtos;
        this.representantes = representantes;
        this.operacao = operacao;
    }

    @GetMapping
    public String listar(@AuthenticationPrincipal UsuarioLogado eu,
                         @RequestParam(required = false) Integer rep,
                         @RequestParam(defaultValue = "") String status, Model model) {
        Integer escopo = eu.escopo(rep);
        model.addAttribute("pedidos", pedidos.buscar(escopo == null ? 0 : escopo, status, 0, PageRequest.of(0, 200)));
        model.addAttribute("representantes", representantes.findAllByOrderByNome());
        model.addAttribute("rep", escopo);
        model.addAttribute("status", status);
        return "pedidos/lista";
    }

    @GetMapping("/novo")
    public String novo(@AuthenticationPrincipal UsuarioLogado eu,
                       @RequestParam(required = false) Integer cliente, Model model) {
        Integer escopo = eu.escopo(null);
        model.addAttribute("clientes", clientes.buscar(escopo == null ? 0 : escopo, ""));
        model.addAttribute("clienteId", cliente);
        return "pedidos/novo";
    }

    @PostMapping("/novo")
    public String criar(@AuthenticationPrincipal UsuarioLogado eu, @RequestParam Integer clienteId,
                        @RequestParam(required = false) String observacao, RedirectAttributes flash) {
        Cliente c = clientes.findById(clienteId).orElseThrow();
        conferir(eu, c);
        Pedido p = new Pedido();
        p.setCliente(c);
        p.setRepresentante(c.getRepresentante());
        p.setDataOrcamento(LocalDate.now());
        p.setObservacao(observacao == null || observacao.isBlank() ? null : observacao.trim());
        pedidos.save(p);
        flash.addFlashAttribute("ok", "Orçamento criado. Agora inclua os produtos.");
        return "redirect:/pedidos/" + p.getId();
    }

    @GetMapping("/{id}")
    public String detalhe(@PathVariable Integer id, @AuthenticationPrincipal UsuarioLogado eu, Model model) {
        Pedido p = carregar(id, eu);
        model.addAttribute("pedido", p);
        model.addAttribute("itens", itens.doPedido(id));
        model.addAttribute("produtos", produtos.findByAtivoTrueOrderByDescricao());
        return "pedidos/detalhe";
    }

    @PostMapping("/{id}/observacao")
    public String observacao(@PathVariable Integer id, @RequestParam(required = false) String observacao,
                             @AuthenticationPrincipal UsuarioLogado eu, RedirectAttributes flash) {
        Pedido p = carregar(id, eu);
        p.setObservacao(observacao == null || observacao.isBlank() ? null : observacao.trim());
        pedidos.save(p);
        flash.addFlashAttribute("ok", "Observação salva.");
        return "redirect:/pedidos/" + id;
    }

    /** Inclui o produto no orçamento; se ele já estiver lá, atualiza quantidade e preço. */
    @PostMapping("/{id}/itens")
    public String salvarItem(@PathVariable Integer id, @RequestParam Integer produtoId,
                             @RequestParam Integer quantidade,
                             @RequestParam(required = false) BigDecimal precoUnitario,
                             @AuthenticationPrincipal UsuarioLogado eu, RedirectAttributes flash) {
        Pedido p = carregar(id, eu);
        try {
            if (quantidade == null || quantidade <= 0) throw new IllegalArgumentException("A quantidade deve ser maior que zero.");
            Produto produto = produtos.findById(produtoId).orElseThrow();
            ItemPedido item = itens.findByPedidoIdAndProdutoId(id, produtoId).orElseGet(ItemPedido::new);
            item.setPedido(p);
            item.setProduto(produto);
            item.setQuantidade(quantidade);
            item.setPrecoUnitario(precoUnitario == null ? produto.getPreco() : precoUnitario);
            itens.save(item);          // dispara trg_item_pedido_total
            flash.addFlashAttribute("ok", "Item salvo. O total foi recalculado pelo banco.");
        } catch (Exception e) {
            flash.addFlashAttribute("erro", Erros.mensagem(e));
        }
        return "redirect:/pedidos/" + id;
    }

    @PostMapping("/{id}/itens/{itemId}/excluir")
    public String excluirItem(@PathVariable Integer id, @PathVariable Integer itemId,
                              @AuthenticationPrincipal UsuarioLogado eu, RedirectAttributes flash) {
        carregar(id, eu);
        try {
            itens.deleteById(itemId);
            flash.addFlashAttribute("ok", "Item removido.");
        } catch (Exception e) {
            flash.addFlashAttribute("erro", Erros.mensagem(e));
        }
        return "redirect:/pedidos/" + id;
    }

    @PostMapping("/{id}/faturar")
    public String faturar(@PathVariable Integer id,
                          @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate data,
                          @AuthenticationPrincipal UsuarioLogado eu, RedirectAttributes flash) {
        if (!eu.isGestor()) throw new AccessDeniedException("Só o gestor fatura pedidos");
        try {
            operacao.faturarPedido(id, data);          // sp_faturar_pedido
            flash.addFlashAttribute("ok", "Pedido faturado. O estoque foi baixado pela trigger.");
        } catch (Exception e) {
            flash.addFlashAttribute("erro", Erros.mensagem(e));
        }
        return "redirect:/pedidos/" + id;
    }

    @PostMapping("/{id}/cancelar")
    public String cancelar(@PathVariable Integer id, @RequestParam String motivo,
                           @AuthenticationPrincipal UsuarioLogado eu, RedirectAttributes flash) {
        Pedido p = carregar(id, eu);
        if (p.isFaturado() && !eu.isGestor()) throw new AccessDeniedException("Só o gestor cancela venda faturada");
        try {
            operacao.cancelarPedido(id, motivo);       // sp_cancelar_pedido
            flash.addFlashAttribute("ok", "Pedido cancelado.");
        } catch (Exception e) {
            flash.addFlashAttribute("erro", Erros.mensagem(e));
        }
        return "redirect:/pedidos/" + id;
    }

    @PostMapping("/{id}/excluir")
    public String excluir(@PathVariable Integer id, @AuthenticationPrincipal UsuarioLogado eu, RedirectAttributes flash) {
        Pedido p = carregar(id, eu);
        if (!p.isOrcamento()) {
            flash.addFlashAttribute("erro", "Só orçamento em aberto pode ser excluído. Venda faturada deve ser cancelada.");
            return "redirect:/pedidos/" + id;
        }
        try {
            pedidos.deleteById(id);                    // os itens saem junto (ON DELETE CASCADE)
            flash.addFlashAttribute("ok", "Orçamento excluído.");
        } catch (Exception e) {
            flash.addFlashAttribute("erro", Erros.mensagem(e));
            return "redirect:/pedidos/" + id;
        }
        return "redirect:/pedidos";
    }

    private Pedido carregar(Integer id, UsuarioLogado eu) {
        Pedido p = pedidos.findById(id).orElseThrow();
        conferir(eu, p.getCliente());
        return p;
    }

    private void conferir(UsuarioLogado eu, Cliente c) {
        if (!eu.podeVer(c.getRepresentante().getId()))
            throw new AccessDeniedException("Cliente da carteira de outro representante");
    }
}
