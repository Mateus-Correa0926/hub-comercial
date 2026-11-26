package br.com.hubcomercial.entities;

import jakarta.persistence.*;
import jakarta.validation.constraints.*;

/** Quem vende (RCA). Cada cliente pertence à carteira de um representante. */
@Entity
@Table(name = "representante")
public class Representante {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Integer id;

    @NotBlank(message = "Informe o nome")
    @Size(max = 120)
    @Column(nullable = false, unique = true, length = 120)
    private String nome;

    @Email(message = "E-mail inválido")
    @Size(max = 160)
    private String email;

    @Size(max = 20)
    private String telefone;

    @Column(nullable = false)
    private boolean ativo = true;

    public Integer getId() { return id; }
    public void setId(Integer id) { this.id = id; }
    public String getNome() { return nome; }
    public void setNome(String nome) { this.nome = nome; }
    public String getEmail() { return email; }
    public void setEmail(String email) { this.email = email; }
    public String getTelefone() { return telefone; }
    public void setTelefone(String telefone) { this.telefone = telefone; }
    public boolean isAtivo() { return ativo; }
    public void setAtivo(boolean ativo) { this.ativo = ativo; }
}
