package br.com.hubcomercial.entities;

import jakarta.persistence.*;
import java.time.LocalDateTime;

/** Registro de auditoria. Gravado pela trigger trg_cliente_auditoria e pelas procedures; o Java só lê. */
@Entity
@Table(name = "log_auditoria")
public class LogAuditoria {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Integer id;

    @Column(nullable = false, length = 40)
    private String tabela;

    @Column(nullable = false, length = 10)
    private String operacao;

    @Column(name = "registro_id")
    private Integer registroId;

    @Column(length = 500)
    private String detalhe;

    @Column(name = "usuario_bd", insertable = false, updatable = false)
    private String usuarioBd;

    @Column(name = "data_hora", insertable = false, updatable = false)
    private LocalDateTime dataHora;

    public Integer getId() { return id; }
    public String getTabela() { return tabela; }
    public String getOperacao() { return operacao; }
    public Integer getRegistroId() { return registroId; }
    public String getDetalhe() { return detalhe; }
    public String getUsuarioBd() { return usuarioBd; }
    public LocalDateTime getDataHora() { return dataHora; }
}
