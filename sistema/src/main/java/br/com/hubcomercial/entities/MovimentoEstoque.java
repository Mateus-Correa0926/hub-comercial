package br.com.hubcomercial.entities;

import jakarta.persistence.*;
import java.time.LocalDateTime;

/** Entrada ou saída de estoque. Gravado pela trigger trg_pedido_estoque; o Java só lê. */
@Entity
@Table(name = "movimento_estoque")
public class MovimentoEstoque {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Integer id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "produto_id", nullable = false)
    private Produto produto;

    @Column(name = "pedido_id")
    private Integer pedidoId;

    @Column(nullable = false, length = 10)
    private String tipo;

    @Column(nullable = false)
    private Integer quantidade;

    @Column(name = "saldo_apos", nullable = false)
    private Integer saldoApos;

    @Column(name = "data_hora", insertable = false, updatable = false)
    private LocalDateTime dataHora;

    public Integer getId() { return id; }
    public Produto getProduto() { return produto; }
    public Integer getPedidoId() { return pedidoId; }
    public String getTipo() { return tipo; }
    public Integer getQuantidade() { return quantidade; }
    public Integer getSaldoApos() { return saldoApos; }
    public LocalDateTime getDataHora() { return dataHora; }
}
