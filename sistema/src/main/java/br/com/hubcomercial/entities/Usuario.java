package br.com.hubcomercial.entities;

import jakarta.persistence.*;
import jakarta.validation.constraints.*;
import java.time.LocalDateTime;

/** Quem entra no sistema. Perfil GESTOR vê tudo; perfil RCA vê só a própria carteira. */
@Entity
@Table(name = "usuario")
public class Usuario {

    public static final String GESTOR = "GESTOR";
    public static final String RCA = "RCA";

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Integer id;

    @NotBlank(message = "Informe o nome")
    @Size(max = 120)
    @Column(nullable = false, length = 120)
    private String nome;

    @NotBlank(message = "Informe o e-mail")
    @Email(message = "E-mail inválido")
    @Size(max = 160)
    @Column(nullable = false, unique = true, length = 160)
    private String email;

    @NotBlank(message = "Informe o login")
    @Pattern(regexp = "[a-z0-9._-]{3,40}", message = "Use de 3 a 40 letras minúsculas, números, ponto ou traço")
    @Column(nullable = false, unique = true, length = 40)
    private String login;

    /** Senha embaralhada com BCrypt. A senha pura nunca é gravada. */
    @Column(name = "senha_hash", nullable = false, length = 100)
    private String senhaHash;

    @Size(max = 160)
    @Column(name = "lembrete_senha", length = 160)
    private String lembreteSenha;

    @Column(nullable = false, length = 10)
    private String perfil = RCA;

    @ManyToOne(fetch = FetchType.EAGER)
    @JoinColumn(name = "representante_id")
    private Representante representante;

    @Column(nullable = false)
    private boolean ativo = true;

    @Column(name = "criado_em", insertable = false, updatable = false)
    private LocalDateTime criadoEm;

    public boolean isGestor() { return GESTOR.equals(perfil); }

    public Integer getId() { return id; }
    public void setId(Integer id) { this.id = id; }
    public String getNome() { return nome; }
    public void setNome(String nome) { this.nome = nome; }
    public String getEmail() { return email; }
    public void setEmail(String email) { this.email = email; }
    public String getLogin() { return login; }
    public void setLogin(String login) { this.login = login; }
    public String getSenhaHash() { return senhaHash; }
    public void setSenhaHash(String senhaHash) { this.senhaHash = senhaHash; }
    public String getLembreteSenha() { return lembreteSenha; }
    public void setLembreteSenha(String lembreteSenha) { this.lembreteSenha = lembreteSenha; }
    public String getPerfil() { return perfil; }
    public void setPerfil(String perfil) { this.perfil = perfil; }
    public Representante getRepresentante() { return representante; }
    public void setRepresentante(Representante representante) { this.representante = representante; }
    public boolean isAtivo() { return ativo; }
    public void setAtivo(boolean ativo) { this.ativo = ativo; }
    public LocalDateTime getCriadoEm() { return criadoEm; }
}
