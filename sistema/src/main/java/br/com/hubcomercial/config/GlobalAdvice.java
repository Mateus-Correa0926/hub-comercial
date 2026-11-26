package br.com.hubcomercial.config;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.ControllerAdvice;
import org.springframework.web.bind.annotation.ModelAttribute;

/** Coloca em todas as telas o nome da empresa e o usuário da sessão. */
@ControllerAdvice
public class GlobalAdvice {

    @Value("${app.empresa}")
    private String empresa;

    @ModelAttribute("empresa")
    public String empresa() {
        return empresa;
    }

    @ModelAttribute("eu")
    public UsuarioLogado eu(Authentication auth) {
        return auth != null && auth.getPrincipal() instanceof UsuarioLogado u ? u : null;
    }
}
