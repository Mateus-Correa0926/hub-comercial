package br.com.hubcomercial.controllers;

import br.com.hubcomercial.config.Erros;
import br.com.hubcomercial.config.UsuarioLogado;
import br.com.hubcomercial.entities.Usuario;
import br.com.hubcomercial.repositories.RepresentanteRepository;
import br.com.hubcomercial.repositories.UsuarioRepository;
import jakarta.validation.Valid;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.validation.BindingResult;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;

/** CRUD de usuários (só gestor): libera cadastros, define perfil e liga o RCA a um representante. */
@Controller
@RequestMapping("/usuarios")
public class UsuarioController {

    private final UsuarioRepository usuarios;
    private final RepresentanteRepository representantes;
    private final PasswordEncoder encoder;

    public UsuarioController(UsuarioRepository usuarios, RepresentanteRepository representantes, PasswordEncoder encoder) {
        this.usuarios = usuarios;
        this.representantes = representantes;
        this.encoder = encoder;
    }

    @GetMapping
    public String listar(Model model) {
        model.addAttribute("usuarios", usuarios.findAllByOrderByNome());
        return "usuarios/lista";
    }

    @GetMapping("/novo")
    public String novo(Model model) {
        return form(new Usuario(), null, model);
    }

    @GetMapping("/{id}/editar")
    public String editar(@PathVariable Integer id, Model model) {
        Usuario u = usuarios.findById(id).orElseThrow();
        return form(u, u.getRepresentante() == null ? null : u.getRepresentante().getId(), model);
    }

    @PostMapping("/salvar")
    public String salvar(@Valid @ModelAttribute("usuario") Usuario form, BindingResult erros,
                         @RequestParam(required = false) Integer representanteId,
                         @RequestParam(defaultValue = "false") boolean ativoMarcado,
                         @RequestParam(required = false) String senha,
                         @AuthenticationPrincipal UsuarioLogado eu, Model model, RedirectAttributes flash) {
        boolean novo = form.getId() == null;
        form.setLogin(form.getLogin() == null ? "" : form.getLogin().trim().toLowerCase());
        boolean temSenha = senha != null && !senha.isBlank();
        if (novo && !temSenha) erros.reject("senha", "Defina uma senha para o novo usuário");
        if (temSenha && senha.length() < 6) erros.reject("senha", "A senha deve ter pelo menos 6 caracteres");
        if (Usuario.RCA.equals(form.getPerfil()) && representanteId == null)
            erros.reject("representante", "Usuário de perfil RCA precisa estar ligado a um representante");
        usuarios.findByLogin(form.getLogin()).ifPresent(o -> {
            if (!o.getId().equals(form.getId())) erros.rejectValue("login", "login", "Esse login já existe");
        });
        if (form.getEmail() != null) usuarios.findByEmailIgnoreCase(form.getEmail()).ifPresent(o -> {
            if (!o.getId().equals(form.getId())) erros.rejectValue("email", "email", "Esse e-mail já está cadastrado");
        });
        if (!novo && form.getId().equals(eu.getId()) && (!ativoMarcado || !Usuario.GESTOR.equals(form.getPerfil())))
            erros.reject("perfil", "Você não pode inativar nem rebaixar o próprio usuário");
        if (erros.hasErrors()) return form(form, representanteId, model);

        Usuario u = novo ? new Usuario() : usuarios.findById(form.getId()).orElseThrow();
        u.setNome(form.getNome().trim());
        u.setEmail(form.getEmail().trim().toLowerCase());
        u.setLogin(form.getLogin());
        u.setLembreteSenha(form.getLembreteSenha());
        u.setPerfil(Usuario.GESTOR.equals(form.getPerfil()) ? Usuario.GESTOR : Usuario.RCA);
        u.setRepresentante(u.isGestor() || representanteId == null ? null : representantes.getReferenceById(representanteId));
        u.setAtivo(ativoMarcado);
        if (temSenha) u.setSenhaHash(encoder.encode(senha));
        try {
            usuarios.save(u);
        } catch (Exception e) {
            model.addAttribute("erro", Erros.mensagem(e));
            return form(form, representanteId, model);
        }
        flash.addFlashAttribute("ok", "Usuário salvo.");
        return "redirect:/usuarios";
    }

    @PostMapping("/{id}/excluir")
    public String excluir(@PathVariable Integer id, @AuthenticationPrincipal UsuarioLogado eu, RedirectAttributes flash) {
        if (id.equals(eu.getId())) {
            flash.addFlashAttribute("erro", "Você não pode excluir o próprio usuário.");
            return "redirect:/usuarios";
        }
        try {
            usuarios.deleteById(id);
            flash.addFlashAttribute("ok", "Usuário excluído.");
        } catch (Exception e) {
            flash.addFlashAttribute("erro", Erros.mensagem(e));
        }
        return "redirect:/usuarios";
    }

    private String form(Usuario u, Integer repId, Model model) {
        model.addAttribute("usuario", u);
        model.addAttribute("repId", repId);
        model.addAttribute("representantes", representantes.findByAtivoTrueOrderByNome());
        return "usuarios/form";
    }
}
