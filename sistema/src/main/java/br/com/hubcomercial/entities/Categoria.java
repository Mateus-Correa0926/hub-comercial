package br.com.hubcomercial.entities;

import jakarta.persistence.*;
import jakarta.validation.constraints.*;

/** Categoria de produto (frascos, potes, tampas...). */
@Entity
@Table(name = "categoria")
public class Categoria {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Integer id;

    @NotBlank(message = "Informe o nome")
    @Size(max = 80)
    @Column(nullable = false, unique = true, length = 80)
    private String nome;

    public Integer getId() { return id; }
    public void setId(Integer id) { this.id = id; }
    public String getNome() { return nome; }
    public void setNome(String nome) { this.nome = nome; }
}
