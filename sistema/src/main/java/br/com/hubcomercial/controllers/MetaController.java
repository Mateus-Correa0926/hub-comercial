package br.com.hubcomercial.controllers;

import br.com.hubcomercial.config.Erros;
import br.com.hubcomercial.entities.Meta;
import br.com.hubcomercial.repositories.MetaRepository;
import br.com.hubcomercial.repositories.RepresentanteRepository;
import jakarta.validation.Valid;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.validation.BindingResult;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;
import java.time.LocalDate;

/** CRUD das metas mensais (só gestor). */
@Controller
@RequestMapping("/metas")
public class MetaController {

    private final MetaRepository metas;
    private final RepresentanteRepository representantes;

    public MetaController(MetaRepository metas, RepresentanteRepository representantes) {
        this.metas = metas;
        this.representantes = representantes;
    }

    @GetMapping
    public String listar(@RequestParam(required = false) Integer ano, Model model) {
        int a = ano == null ? LocalDate.now().getYear() : ano;
        if (!model.containsAttribute("meta")) {
            Meta m = new Meta();
            m.setAno(a);
            m.setMes(LocalDate.now().getMonthValue());
            model.addAttribute("meta", m);
        }
        model.addAttribute("ano", a);
        model.addAttribute("metas", metas.doAno(a));
        model.addAttribute("representantes", representantes.findByAtivoTrueOrderByNome());
        return "metas";
    }

    @GetMapping("/{id}/editar")
    public String editar(@PathVariable Integer id, Model model) {
        Meta m = metas.findById(id).orElseThrow();
        model.addAttribute("meta", m);
        model.addAttribute("repId", m.getRepresentante().getId());
        return listar(m.getAno(), model);
    }

    @PostMapping("/salvar")
    public String salvar(@Valid @ModelAttribute("meta") Meta form, BindingResult erros,
                         @RequestParam(required = false) Integer representanteId,
                         Model model, RedirectAttributes flash) {
        if (representanteId == null) erros.reject("representante", "Escolha o representante");
        if (erros.hasErrors()) {
            model.addAttribute("repId", representanteId);
            return listar(form.getAno(), model);
        }
        try {
            // mesma pessoa, mesmo mês: atualiza a meta que já existe em vez de duplicar
            Meta m = form.getId() != null ? metas.findById(form.getId()).orElseThrow()
                    : metas.findByRepresentanteIdAndAnoAndMes(representanteId, form.getAno(), form.getMes()).orElseGet(Meta::new);
            m.setRepresentante(representantes.getReferenceById(representanteId));
            m.setAno(form.getAno());
            m.setMes(form.getMes());
            m.setValor(form.getValor());
            metas.save(m);
            flash.addFlashAttribute("ok", "Meta salva.");
        } catch (Exception e) {
            flash.addFlashAttribute("erro", Erros.mensagem(e));
        }
        return "redirect:/metas?ano=" + form.getAno();
    }

    @PostMapping("/{id}/excluir")
    public String excluir(@PathVariable Integer id, RedirectAttributes flash) {
        Integer ano = metas.findById(id).map(Meta::getAno).orElse(LocalDate.now().getYear());
        try {
            metas.deleteById(id);
            flash.addFlashAttribute("ok", "Meta excluída.");
        } catch (Exception e) {
            flash.addFlashAttribute("erro", Erros.mensagem(e));
        }
        return "redirect:/metas?ano=" + ano;
    }
}
