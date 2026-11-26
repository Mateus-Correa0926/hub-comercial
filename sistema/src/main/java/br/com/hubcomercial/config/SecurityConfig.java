package br.com.hubcomercial.config;

import br.com.hubcomercial.repositories.UsuarioRepository;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.web.SecurityFilterChain;

/**
 * Login, logout e níveis de acesso.
 * GESTOR: tudo. RCA: só a própria carteira e sem as telas de administração.
 */
@Configuration
public class SecurityConfig {

    @Bean
    SecurityFilterChain filtros(HttpSecurity http) throws Exception {
        http.authorizeHttpRequests(a -> a
                .requestMatchers("/css/**", "/js/**", "/login", "/cadastro", "/esqueci-senha", "/error").permitAll()
                .requestMatchers("/representantes/**", "/usuarios/**", "/categorias/**", "/metas/**",
                                 "/auditoria/**", "/carteira/**").hasRole("GESTOR")
                .anyRequest().authenticated())
            .formLogin(f -> f.loginPage("/login").defaultSuccessUrl("/", true).failureUrl("/login?erro").permitAll())
            .httpBasic(Customizer.withDefaults())          // para testar a API pelo Postman
            .logout(l -> l.logoutUrl("/logout").logoutSuccessUrl("/login?saiu").permitAll())
            .csrf(c -> c.ignoringRequestMatchers("/api/**"));
        return http.build();
    }

    @Bean
    PasswordEncoder passwordEncoder() {
        return new BCryptPasswordEncoder();
    }

    @Bean
    UserDetailsService userDetailsService(UsuarioRepository usuarios) {
        return login -> usuarios.findByLogin(login == null ? "" : login.trim().toLowerCase())
                .map(UsuarioLogado::new)
                .orElseThrow(() -> new UsernameNotFoundException("Usuário não encontrado"));
    }
}
