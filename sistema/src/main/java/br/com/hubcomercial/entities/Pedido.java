package br.com.hubcomercial.entities;

import jakarta.persistence.*;
import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

/**
 * Pedido: nasce como ORCAMENTO e vira venda (FATURADO) pela procedure sp_faturar_pedido.
 * Os campos de status, datas de fechamento e valor total são mantidos pelo banco
 * (procedures e triggers), por isso o Java só lê.
 */
@Entity
@Table(name = "pedido")
public class Pedido {

    public static final String ORCAMENTO = "ORCAMENTO";
    public static final String FATURADO = "FATURADO";
    public static final String CANCELADO = "CANCELADO";

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Integer id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "cliente_id", nullable = false)
    private Cliente cliente;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "representante_id", nullable = false)
    private Representante representante;

    @Column(name = "data_orcamento", nullable = false)
    private LocalDate dataOrcamento = LocalDate.now();

    @Column(insertable = false, updatable = false, length = 10)
    private String status = ORCAMENTO;

    @Column(name = "data_faturamento", insertable = false, updatable = false)
    private LocalDate dataFaturamento;

    @Column(name = "data_cancelamento", insertable = false, updatable = false)
    private LocalDate dataCancelamento;

    @Column(name = "motivo_cancelamento", insertable = false, updatable = false, length = 200)
    private String motivoCancelamento;

    @Column(name = "valor_total", insertable = false, updatable = false, precision = 14, scale = 2)
    private BigDecimal valorTotal = BigDecimal.ZERO;

    @Column(length = 300)
    private String observacao;

    /** Lado "um" do N x N entre pedido e produto: os itens são a tabela de ligação. */
    @OneToMany(mappedBy = "pedido")
    @OrderBy("id")
    private List<ItemPedido> itens = new ArrayList<>();

    public boolean isOrcamento() { return ORCAMENTO.equals(status); }
    public boolean isFaturado() { return FATURADO.equals(status); }
    public boolean isCancelado() { return CANCELADO.equals(status); }

    public Integer getId() { return id; }
    public void setId(Integer id) { this.id = id; }
    public Cliente getCliente() { return cliente; }
    public void setCliente(Cliente cliente) { this.cliente = cliente; }
    public Representante getRepresentante() { return representante; }
    public void setRepresentante(Representante representante) { this.representante = representante; }
    public LocalDate getDataOrcamento() { return dataOrcamento; }
    public void setDataOrcamento(LocalDate dataOrcamento) { this.dataOrcamento = dataOrcamento; }
    public String getStatus() { return status; }
    public LocalDate getDataFaturamento() { return dataFaturamento; }
    public LocalDate getDataCancelamento() { return dataCancelamento; }
    public String getMotivoCancelamento() { return motivoCancelamento; }
    public BigDecimal getValorTotal() { return valorTotal; }
    public String getObservacao() { return observacao; }
    public void setObservacao(String observacao) { this.observacao = observacao; }
    public List<ItemPedido> getItens() { return itens; }
}
