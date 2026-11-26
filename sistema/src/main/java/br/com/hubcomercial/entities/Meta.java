package br.com.hubcomercial.entities;

import jakarta.persistence.*;
import jakarta.validation.constraints.*;
import java.math.BigDecimal;

/** Meta mensal de venda de um representante. */
@Entity
@Table(name = "meta",
       uniqueConstraints = @UniqueConstraint(name = "uq_meta", columnNames = {"representante_id", "ano", "mes"}))
public class Meta {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Integer id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "representante_id", nullable = false)
    private Representante representante;

    @NotNull(message = "Informe o ano")
    @Min(value = 2020, message = "Ano inválido") @Max(value = 2100, message = "Ano inválido")
    @Column(nullable = false, columnDefinition = "smallint")
    private Integer ano;

    @NotNull(message = "Informe o mês")
    @Min(value = 1, message = "Mês de 1 a 12") @Max(value = 12, message = "Mês de 1 a 12")
    @Column(nullable = false, columnDefinition = "tinyint")
    private Integer mes;

    @NotNull(message = "Informe o valor")
    @DecimalMin(value = "0.00", message = "A meta não pode ser negativa")
    @Column(nullable = false, precision = 14, scale = 2)
    private BigDecimal valor;

    public Integer getId() { return id; }
    public void setId(Integer id) { this.id = id; }
    public Representante getRepresentante() { return representante; }
    public void setRepresentante(Representante representante) { this.representante = representante; }
    public Integer getAno() { return ano; }
    public void setAno(Integer ano) { this.ano = ano; }
    public Integer getMes() { return mes; }
    public void setMes(Integer mes) { this.mes = mes; }
    public BigDecimal getValor() { return valor; }
    public void setValor(BigDecimal valor) { this.valor = valor; }
}
