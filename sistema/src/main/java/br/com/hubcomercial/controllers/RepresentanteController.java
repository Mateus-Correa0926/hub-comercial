package br.com.hubcomercial.controllers;

import br.com.hubcomercial.config.Erros;
import br.com.hubcomercial.entities.Representante;
import br.com.hubcomercial.repositories.RepresentanteRepository;
import jakarta.validation.Valid;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.validation.BindingResult;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;

/** CRUD de representantes (só gestor). */
@Controller
@RequestMapping("/representantes")
public class RepresentanteController {

    private final RepresentanteRepository representantes;

    public RepresentanteController(RepresentanteRepository representantes) {
        this.representantes = representantes;
    }

    @GetMapping
    public String listar(Model model) {
        model.addAttribute("representantes", representantes.findAllByOrderByNome());
        if (!model.containsAttribute("representante")) model.addAttribute("representante", new Representante());
        return "representantes";
    }

    @GetMapping("/{id}/editar")
    public String editar(@PathVariable Integer id, Model model) {
        model.addAttribute("representante", representantes.findById(id).orElseThrow());
        return listar(model);
    }

    @PostMapping("/salvar")
    public String salvar(@Valid @ModelAttribute("representante") Representante form, BindingResult erros,
                         @RequestParam(defaultValue = "false") boolean ativoMarcado,
                         Model model, RedirectAttributes flash) {
        if (erros.hasErrors()) return listar(model);
        try {
            Representante r = form.getId() == null ? new Representante()
                    : representantes.findById(form.getId()).orElseThrow();
            r.setNome(form.getNome().trim());
            r.setEmail(form.getEmail());
            r.setTelefone(form.getTelefone());
            r.setAtivo(form.getId() == null || ativoMarcado);
            representantes.save(r);
            flash.addFlashAttribute("ok", "Representante salvo.");
        } catch (Exception e) {
            flash.addFlashAttribute("erro", Erros.mensagem(e));
        }
        return "redirect:/representantes";
    }

    @PostMapping("/{id}/excluir")
    public String excluir(@PathVariable Integer id, RedirectAttributes flash) {
        try {
            representantes.deleteById(id);
            flash.addFlashAttribute("ok", "Representante excluído.");
        } catch (Exception e) {
            flash.addFlashAttribute("erro", Erros.mensagem(e));
        }
        return "redirect:/representantes";
    }
}
