package br.com.hubcomercial.entities;

import jakarta.persistence.*;
import jakarta.validation.constraints.*;
import java.time.LocalDateTime;

/** Cliente da empresa. O representante é o dono da carteira. */
@Entity
@Table(name = "cliente")
public class Cliente {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Integer id;

    @NotBlank(message = "Informe a razão social")
    @Size(max = 160)
    @Column(name = "razao_social", nullable = false, length = 160)
    private String razaoSocial;

    @Size(max = 120)
    private String fantasia;

    @NotBlank(message = "Informe o CNPJ")
    @Pattern(regexp = "\\d{14}", message = "O CNPJ deve ter 14 números, sem pontos")
    @Column(nullable = false, unique = true, length = 14, columnDefinition = "char(14)")
    private String cnpj;

    @NotBlank(message = "Informe a cidade")
    @Size(max = 80)
    @Column(nullable = false, length = 80)
    private String cidade;

    @NotBlank(message = "Informe a UF")
    @Pattern(regexp = "[A-Z]{2}", message = "UF com 2 letras maiúsculas")
    @Column(nullable = false, length = 2, columnDefinition = "char(2)")
    private String uf;

    @Size(max = 20)
    private String telefone;

    @Email(message = "E-mail inválido")
    @Size(max = 160)
    private String email;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "representante_id", nullable = false)
    private Representante representante;

    @Column(nullable = false)
    private boolean ativo = true;

    @Column(name = "criado_em", insertable = false, updatable = false)
    private LocalDateTime criadoEm;

    public Integer getId() { return id; }
    public void setId(Integer id) { this.id = id; }
    public String getRazaoSocial() { return razaoSocial; }
    public void setRazaoSocial(String razaoSocial) { this.razaoSocial = razaoSocial; }
    public String getFantasia() { return fantasia; }
    public void setFantasia(String fantasia) { this.fantasia = fantasia; }
    public String getCnpj() { return cnpj; }
    public void setCnpj(String cnpj) { this.cnpj = cnpj; }
    public String getCidade() { return cidade; }
    public void setCidade(String cidade) { this.cidade = cidade; }
    public String getUf() { return uf; }
    public void setUf(String uf) { this.uf = uf; }
    public String getTelefone() { return telefone; }
    public void setTelefone(String telefone) { this.telefone = telefone; }
    public String getEmail() { return email; }
    public void setEmail(String email) { this.email = email; }
    public Representante getRepresentante() { return representante; }
    public void setRepresentante(Representante representante) { this.representante = representante; }
    public boolean isAtivo() { return ativo; }
    public void setAtivo(boolean ativo) { this.ativo = ativo; }
    public LocalDateTime getCriadoEm() { return criadoEm; }
}
