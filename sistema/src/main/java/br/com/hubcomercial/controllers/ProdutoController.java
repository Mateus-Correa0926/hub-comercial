package br.com.hubcomercial.controllers;

import br.com.hubcomercial.config.Erros;
import br.com.hubcomercial.config.UsuarioLogado;
import br.com.hubcomercial.entities.Produto;
import br.com.hubcomercial.repositories.CategoriaRepository;
import br.com.hubcomercial.repositories.ProdutoRepository;
import jakarta.validation.Valid;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.validation.BindingResult;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;

/** CRUD de produtos. O RCA consulta; só o gestor altera. */
@Controller
@RequestMapping("/produtos")
public class ProdutoController {

    private final ProdutoRepository produtos;
    private final CategoriaRepository categorias;

    public ProdutoController(ProdutoRepository produtos, CategoriaRepository categorias) {
        this.produtos = produtos;
        this.categorias = categorias;
    }

    @GetMapping
    public String listar(@RequestParam(defaultValue = "") String busca, Model model) {
        model.addAttribute("produtos", produtos.buscar(busca.trim()));
        model.addAttribute("busca", busca);
        return "produtos/lista";
    }

    @GetMapping("/novo")
    public String novo(@AuthenticationPrincipal UsuarioLogado eu, Model model) {
        soGestor(eu);
        return form(new Produto(), null, model);
    }

    @GetMapping("/{id}/editar")
    public String editar(@PathVariable Integer id, @AuthenticationPrincipal UsuarioLogado eu, Model model) {
        soGestor(eu);
        Produto p = produtos.findById(id).orElseThrow();
        return form(p, p.getCategoria().getId(), model);
    }

    @PostMapping("/salvar")
    public String salvar(@Valid @ModelAttribute("produto") Produto form, BindingResult erros,
                         @RequestParam(required = false) Integer categoriaId,
                         @RequestParam(defaultValue = "false") boolean ativoMarcado,
                         @AuthenticationPrincipal UsuarioLogado eu, Model model, RedirectAttributes flash) {
        soGestor(eu);
        if (categoriaId == null) erros.reject("categoria", "Escolha a categoria");
        if (erros.hasErrors()) return form(form, categoriaId, model);

        Produto p = form.getId() == null ? new Produto() : produtos.findById(form.getId()).orElseThrow();
        p.setSku(form.getSku().trim().toUpperCase());
        p.setDescricao(form.getDescricao().trim());
        p.setPreco(form.getPreco());
        p.setEstoque(form.getEstoque());
        p.setEstoqueMinimo(form.getEstoqueMinimo());
        p.setAtivo(form.getId() == null || ativoMarcado);
        p.setCategoria(categorias.getReferenceById(categoriaId));
        try {
            produtos.save(p);
        } catch (Exception e) {
            model.addAttribute("erro", Erros.mensagem(e));
            return form(form, categoriaId, model);
        }
        flash.addFlashAttribute("ok", "Produto salvo.");
        return "redirect:/produtos";
    }

    @PostMapping("/{id}/excluir")
    public String excluir(@PathVariable Integer id, @AuthenticationPrincipal UsuarioLogado eu, RedirectAttributes flash) {
        soGestor(eu);
        try {
            produtos.deleteById(id);
            flash.addFlashAttribute("ok", "Produto excluído.");
        } catch (Exception e) {
            flash.addFlashAttribute("erro", Erros.mensagem(e));
        }
        return "redirect:/produtos";
    }

    private void soGestor(UsuarioLogado eu) {
        if (!eu.isGestor()) throw new AccessDeniedException("Só o gestor altera produtos");
    }

    private String form(Produto p, Integer categoriaId, Model model) {
        model.addAttribute("produto", p);
        model.addAttribute("categoriaId", categoriaId);
        model.addAttribute("categorias", categorias.findAllByOrderByNome());
        return "produtos/form";
    }
}
