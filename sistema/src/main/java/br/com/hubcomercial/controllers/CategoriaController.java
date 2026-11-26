package br.com.hubcomercial.controllers;

import br.com.hubcomercial.config.Erros;
import br.com.hubcomercial.entities.Categoria;
import br.com.hubcomercial.repositories.CategoriaRepository;
import jakarta.validation.Valid;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.validation.BindingResult;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;

/** CRUD de categorias (só gestor: ver SecurityConfig). */
@Controller
@RequestMapping("/categorias")
public class CategoriaController {

    private final CategoriaRepository categorias;

    public CategoriaController(CategoriaRepository categorias) {
        this.categorias = categorias;
    }

    @GetMapping
    public String listar(Model model) {
        model.addAttribute("categorias", categorias.findAllByOrderByNome());
        if (!model.containsAttribute("categoria")) model.addAttribute("categoria", new Categoria());
        return "categorias";
    }

    @GetMapping("/{id}/editar")
    public String editar(@PathVariable Integer id, Model model) {
        model.addAttribute("categoria", categorias.findById(id).orElseThrow());
        return listar(model);
    }

    @PostMapping("/salvar")
    public String salvar(@Valid @ModelAttribute("categoria") Categoria form, BindingResult erros,
                         Model model, RedirectAttributes flash) {
        if (erros.hasErrors()) return listar(model);
        try {
            Categoria c = form.getId() == null ? new Categoria() : categorias.findById(form.getId()).orElseThrow();
            c.setNome(form.getNome().trim());
            categorias.save(c);
            flash.addFlashAttribute("ok", "Categoria salva.");
        } catch (Exception e) {
            flash.addFlashAttribute("erro", Erros.mensagem(e));
        }
        return "redirect:/categorias";
    }

    @PostMapping("/{id}/excluir")
    public String excluir(@PathVariable Integer id, RedirectAttributes flash) {
        try {
            categorias.deleteById(id);
            flash.addFlashAttribute("ok", "Categoria excluída.");
        } catch (Exception e) {
            flash.addFlashAttribute("erro", Erros.mensagem(e));
        }
        return "redirect:/categorias";
    }
}
