package br.com.hubcomercial.controllers;

import br.com.hubcomercial.config.UsuarioLogado;
import br.com.hubcomercial.entities.Usuario;
import br.com.hubcomercial.repositories.UsuarioRepository;
import jakarta.validation.Valid;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.validation.BindingResult;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;

/** Login, cadastre-se, lembrete de senha e alteração do próprio perfil. */
@Controller
public class AuthController {

    private final UsuarioRepository usuarios;
    private final PasswordEncoder encoder;

    public AuthController(UsuarioRepository usuarios, PasswordEncoder encoder) {
        this.usuarios = usuarios;
        this.encoder = encoder;
    }

    @GetMapping("/login")
    public String login() {
        return "login";
    }

    // ---------------- cadastre-se ----------------

    @GetMapping("/cadastro")
    public String cadastro(Model model) {
        model.addAttribute("usuario", new Usuario());
        return "cadastro";
    }

    @PostMapping("/cadastro")
    public String cadastrar(@Valid @ModelAttribute("usuario") Usuario form, BindingResult erros,
                            @RequestParam String senha, @RequestParam String confirmacao,
                            Model model, RedirectAttributes flash) {
        form.setLogin(form.getLogin() == null ? "" : form.getLogin().trim().toLowerCase());
        if (senha.length() < 6) erros.reject("senha", "A senha deve ter pelo menos 6 caracteres");
        if (!senha.equals(confirmacao)) erros.reject("senha", "A confirmação é diferente da senha");
        if (usuarios.findByLogin(form.getLogin()).isPresent()) erros.rejectValue("login", "login", "Esse login já existe");
        if (form.getEmail() != null && usuarios.findByEmailIgnoreCase(form.getEmail()).isPresent())
            erros.rejectValue("email", "email", "Esse e-mail já está cadastrado");
        if (erros.hasErrors()) return "cadastro";

        Usuario novo = new Usuario();
        novo.setNome(form.getNome().trim());
        novo.setEmail(form.getEmail().trim().toLowerCase());
        novo.setLogin(form.getLogin());
        novo.setLembreteSenha(form.getLembreteSenha());
        novo.setSenhaHash(encoder.encode(senha));
        novo.setPerfil(Usuario.RCA);
        novo.setAtivo(false);              // o gestor libera e liga a um representante
        usuarios.save(novo);
        flash.addFlashAttribute("ok", "Cadastro recebido. O gestor precisa liberar o seu acesso antes do primeiro login.");
        return "redirect:/login";
    }

    // ---------------- lembrete de senha ----------------

    @GetMapping("/esqueci-senha")
    public String esqueci() {
        return "esqueci-senha";
    }

    @PostMapping("/esqueci-senha")
    public String lembrete(@RequestParam String login, @RequestParam String email, Model model) {
        var u = usuarios.findByLoginAndEmailIgnoreCase(login.trim().toLowerCase(), email.trim());
        if (u.isEmpty()) {
            model.addAttribute("erro", "Login e e-mail não conferem.");
        } else if (u.get().getLembreteSenha() == null || u.get().getLembreteSenha().isBlank()) {
            model.addAttribute("erro", "Você não cadastrou um lembrete. Peça ao gestor para definir uma senha nova.");
        } else {
            model.addAttribute("lembrete", u.get().getLembreteSenha());
        }
        return "esqueci-senha";
    }

    // ---------------- meu perfil ----------------

    @GetMapping("/perfil")
    public String perfil(@AuthenticationPrincipal UsuarioLogado eu, Model model) {
        model.addAttribute("usuario", usuarios.findById(eu.getId()).orElseThrow());
        return "perfil";
    }

    @PostMapping("/perfil")
    public String salvarPerfil(@AuthenticationPrincipal UsuarioLogado eu,
                               @RequestParam String nome, @RequestParam String email,
                               @RequestParam(required = false) String lembreteSenha,
                               @RequestParam(required = false) String senhaAtual,
                               @RequestParam(required = false) String novaSenha,
                               RedirectAttributes flash) {
        Usuario u = usuarios.findById(eu.getId()).orElseThrow();
        if (nome.isBlank() || email.isBlank()) {
            flash.addFlashAttribute("erro", "Nome e e-mail são obrigatórios.");
            return "redirect:/perfil";
        }
        var outro = usuarios.findByEmailIgnoreCase(email.trim());
        if (outro.isPresent() && !outro.get().getId().equals(u.getId())) {
            flash.addFlashAttribute("erro", "Esse e-mail já é de outro usuário.");
            return "redirect:/perfil";
        }
        if (novaSenha != null && !novaSenha.isBlank()) {
            if (senhaAtual == null || !encoder.matches(senhaAtual, u.getSenhaHash())) {
                flash.addFlashAttribute("erro", "A senha atual não confere.");
                return "redirect:/perfil";
            }
            if (novaSenha.length() < 6) {
                flash.addFlashAttribute("erro", "A nova senha deve ter pelo menos 6 caracteres.");
                return "redirect:/perfil";
            }
            u.setSenhaHash(encoder.encode(novaSenha));
        }
        u.setNome(nome.trim());
        u.setEmail(email.trim().toLowerCase());
        u.setLembreteSenha(lembreteSenha);
        usuarios.save(u);
        eu.setNome(u.getNome());
        flash.addFlashAttribute("ok", "Perfil atualizado.");
        return "redirect:/perfil";
    }
}
