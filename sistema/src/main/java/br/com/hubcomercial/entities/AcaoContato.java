package br.com.hubcomercial.entities;

import jakarta.persistence.*;
import java.time.LocalDate;

/**
 * Contato ativo feito pela equipe (tela Ação). É gravado pela procedure
 * sp_registrar_contato, que preenche sozinha o motivo; o Java só lê e exclui.
 */
@Entity
@Table(name = "acao_contato")
public class AcaoContato {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Integer id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "cliente_id", nullable = false)
    private Cliente cliente;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "usuario_id", nullable = false)
    private Usuario usuario;

    @Column(nullable = false, length = 10)
    private String lista;

    @Column(nullable = false, length = 300)
    private String motivo;

    @Column(nullable = false, length = 15)
    private String resultado;

    @Column(length = 300)
    private String observacao;

    @Column(name = "data_contato", nullable = false)
    private LocalDate dataContato;

    public Integer getId() { return id; }
    public Cliente getCliente() { return cliente; }
    public Usuario getUsuario() { return usuario; }
    public String getLista() { return lista; }
    public String getMotivo() { return motivo; }
    public String getResultado() { return resultado; }
    public String getObservacao() { return observacao; }
    public LocalDate getDataContato() { return dataContato; }
}
