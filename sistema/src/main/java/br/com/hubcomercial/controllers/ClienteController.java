package br.com.hubcomercial.controllers;

import br.com.hubcomercial.config.Erros;
import br.com.hubcomercial.config.UsuarioLogado;
import br.com.hubcomercial.entities.Cliente;
import br.com.hubcomercial.repositories.*;
import br.com.hubcomercial.services.AnaliseService;
import jakarta.validation.Valid;
import org.springframework.data.domain.PageRequest;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.validation.BindingResult;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;

/** CRUD de clientes e a ficha do cliente (ciclo, produtos que costuma comprar, contatos). */
@Controller
@RequestMapping("/clientes")
public class ClienteController {

    private final ClienteRepository clientes;
    private final RepresentanteRepository representantes;
    private final PedidoRepository pedidos;
    private final AcaoContatoRepository contatos;
    private final AnaliseService analise;

    public ClienteController(ClienteRepository clientes, RepresentanteRepository representantes,
                             PedidoRepository pedidos, AcaoContatoRepository contatos, AnaliseService analise) {
        this.clientes = clientes;
        this.representantes = representantes;
        this.pedidos = pedidos;
        this.contatos = contatos;
        this.analise = analise;
    }

    @GetMapping
    public String listar(@AuthenticationPrincipal UsuarioLogado eu,
                         @RequestParam(required = false) Integer rep,
                         @RequestParam(defaultValue = "") String busca, Model model) {
        Integer escopo = eu.escopo(rep);
        model.addAttribute("clientes", clientes.buscar(escopo == null ? 0 : escopo, busca.trim()));
        model.addAttribute("representantes", representantes.findAllByOrderByNome());
        model.addAttribute("rep", escopo);
        model.addAttribute("busca", busca);
        return "clientes/lista";
    }

    @GetMapping("/novo")
    public String novo(@AuthenticationPrincipal UsuarioLogado eu, Model model) {
        Cliente c = new Cliente();
        c.setUf("SP");
        return form(c, eu.getRepresentanteId(), model);
    }

    @GetMapping("/{id}/editar")
    public String editar(@PathVariable Integer id, @AuthenticationPrincipal UsuarioLogado eu, Model model) {
        Cliente c = carregar(id, eu);
        return form(c, c.getRepresentante().getId(), model);
    }

    @PostMapping("/salvar")
    public String salvar(@Valid @ModelAttribute("cliente") Cliente form, BindingResult erros,
                         @RequestParam(required = false) Integer representanteId,
                         @RequestParam(defaultValue = "false") boolean ativoMarcado,
                         @AuthenticationPrincipal UsuarioLogado eu, Model model, RedirectAttributes flash) {
        // o RCA só cadastra na própria carteira
        Integer repId = eu.isGestor() ? representanteId : eu.getRepresentanteId();
        if (repId == null) erros.reject("representante", "Escolha o representante");
        clientes.findByCnpj(form.getCnpj() == null ? "" : form.getCnpj()).ifPresent(outro -> {
            if (!outro.getId().equals(form.getId())) erros.rejectValue("cnpj", "cnpj", "Esse CNPJ já está cadastrado");
        });
        if (erros.hasErrors()) return form(form, repId, model);

        Cliente c = form.getId() == null ? new Cliente() : carregar(form.getId(), eu);
        c.setRazaoSocial(form.getRazaoSocial().trim());
        c.setFantasia(form.getFantasia());
        c.setCnpj(form.getCnpj());
        c.setCidade(form.getCidade().trim());
        c.setUf(form.getUf());
        c.setTelefone(form.getTelefone());
        c.setEmail(form.getEmail());
        c.setAtivo(form.getId() == null || ativoMarcado);
        c.setRepresentante(representantes.getReferenceById(repId));
        try {
            clientes.save(c);     // a trigger trg_cliente_auditoria registra a alteração
        } catch (Exception e) {
            model.addAttribute("erro", Erros.mensagem(e));
            return form(form, repId, model);
        }
        flash.addFlashAttribute("ok", "Cliente salvo.");
        return "redirect:/clientes";
    }

    @PostMapping("/{id}/excluir")
    public String excluir(@PathVariable Integer id, @AuthenticationPrincipal UsuarioLogado eu, RedirectAttributes flash) {
        if (!eu.isGestor()) throw new AccessDeniedException("Só o gestor exclui clientes");
        try {
            clientes.deleteById(id);
            flash.addFlashAttribute("ok", "Cliente excluído.");
        } catch (Exception e) {
            flash.addFlashAttribute("erro", Erros.mensagem(e));
        }
        return "redirect:/clientes";
    }

    /** Ficha do cliente: situação no ciclo, pedidos, produtos que costuma comprar e contatos feitos. */
    @GetMapping("/{id}")
    public String ficha(@PathVariable Integer id, @AuthenticationPrincipal UsuarioLogado eu, Model model) {
        Cliente c = carregar(id, eu);
        model.addAttribute("cliente", c);
        model.addAttribute("ciclo", analise.cicloDoCliente(id));
        model.addAttribute("pares", analise.previsibilidade(null, null, null, id));
        model.addAttribute("pedidos", pedidos.buscar(0, "", id, PageRequest.of(0, 30)));
        model.addAttribute("contatos", contatos.doCliente(id));
        return "clientes/ficha";
    }

    private Cliente carregar(Integer id, UsuarioLogado eu) {
        Cliente c = clientes.findById(id).orElseThrow();
        if (!eu.podeVer(c.getRepresentante().getId()))
            throw new AccessDeniedException("Cliente da carteira de outro representante");
        return c;
    }

    private String form(Cliente c, Integer repId, Model model) {
        model.addAttribute("cliente", c);
        model.addAttribute("repId", repId);
        model.addAttribute("representantes", representantes.findByAtivoTrueOrderByNome());
        return "clientes/form";
    }
}
